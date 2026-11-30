#!/usr/bin/env python3
"""Read-only structural checks for PDF and EPUB ebook files."""
import argparse
import hashlib
import json
import os
import posixpath
import sys
import urllib.parse
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

MAX_XML_BYTES = 8 * 1024 * 1024
SUPPORTED = {".pdf", ".epub"}

def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def issue(code, severity, message):
    return {"code": code, "severity": severity, "message": message}

def inspect_epub(path):
    issues, metadata = [], {}
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            name_set = set(names)
            if "mimetype" not in name_set:
                issues.append(issue("EPUB_MIMETYPE_MISSING", "error", "Required mimetype entry is missing."))
            else:
                info = archive.getinfo("mimetype")
                if info.compress_type != zipfile.ZIP_STORED or archive.read("mimetype") != b"application/epub+zip":
                    issues.append(issue("EPUB_MIMETYPE_INVALID", "error", "mimetype must contain application/epub+zip and be stored without compression."))
            if "META-INF/container.xml" not in name_set:
                issues.append(issue("EPUB_CONTAINER_MISSING", "error", "META-INF/container.xml is missing."))
                return metadata, issues
            raw = archive.read("META-INF/container.xml")
            if len(raw) > MAX_XML_BYTES:
                issues.append(issue("EPUB_CONTAINER_TOO_LARGE", "error", "Container XML exceeds the safe inspection limit."))
                return metadata, issues
            root = ET.fromstring(raw)
            rootfile = next((e.attrib.get("full-path") for e in root.iter() if e.tag.endswith("rootfile")), None)
            if not rootfile:
                issues.append(issue("EPUB_PACKAGE_PATH_MISSING", "error", "Container does not declare a package document."))
                return metadata, issues
            opf_path = posixpath.normpath(rootfile)
            if opf_path.startswith("../") or opf_path not in name_set:
                issues.append(issue("EPUB_PACKAGE_MISSING", "error", "Declared package document is missing or escapes the archive."))
                return metadata, issues
            opf_raw = archive.read(opf_path)
            if len(opf_raw) > MAX_XML_BYTES:
                issues.append(issue("EPUB_PACKAGE_TOO_LARGE", "error", "Package XML exceeds the safe inspection limit."))
                return metadata, issues
            package = ET.fromstring(opf_raw)
            def local(tag):
                return tag.rsplit("}", 1)[-1].lower()
            for element in package.iter():
                key = local(element.tag)
                if key in ("title", "creator", "language", "identifier") and key not in metadata:
                    metadata[key] = (element.text or "").strip()
            if not metadata.get("title"):
                issues.append(issue("EPUB_TITLE_MISSING", "warning", "Package title metadata is missing."))
            if not metadata.get("creator"):
                issues.append(issue("EPUB_CREATOR_MISSING", "warning", "Package creator/author metadata is missing."))
            if not metadata.get("language"):
                issues.append(issue("EPUB_LANGUAGE_MISSING", "warning", "Package language metadata is missing."))
            manifest = {}
            for element in package.iter():
                if local(element.tag) == "item":
                    item_id, href = element.attrib.get("id"), element.attrib.get("href")
                    if item_id and href:
                        manifest[item_id] = href
                        if urllib.parse.urlsplit(href).scheme or href.startswith("//"):
                            continue
                        target = urllib.parse.unquote(urllib.parse.urlsplit(href).path)
                        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(opf_path), target))
                        if resolved.startswith("../") or resolved not in name_set:
                            issues.append(issue("EPUB_MANIFEST_TARGET_MISSING", "error", "Manifest resource is missing: " + href))
            spine_count = sum(1 for e in package.iter() if local(e.tag) == "itemref")
            if spine_count == 0:
                issues.append(issue("EPUB_SPINE_EMPTY", "error", "Package spine contains no reading-order items."))
            for element in package.iter():
                if local(element.tag) == "itemref" and element.attrib.get("idref") not in manifest:
                    issues.append(issue("EPUB_SPINE_REFERENCE_MISSING", "error", "Spine references an item absent from the manifest."))
            try:
                bad_member = archive.testzip()
                if bad_member:
                    issues.append(issue("EPUB_CRC_FAILURE", "error", "Archive CRC check failed for: " + bad_member))
            except (OSError, RuntimeError, zipfile.BadZipFile):
                issues.append(issue("EPUB_ARCHIVE_CHECK_FAILED", "error", "Archive integrity check could not complete."))
    except (zipfile.BadZipFile, OSError, ET.ParseError, KeyError, ValueError) as exc:
        issues.append(issue("EPUB_UNREADABLE", "error", "EPUB structure could not be read: " + type(exc).__name__))
    return metadata, issues

def inspect_pdf(path):
    issues, metadata = [], {}
    try:
        from pypdf import PdfReader
    except ImportError:
        return metadata, [issue("PDF_PARSER_UNAVAILABLE", "info", "Optional pypdf is not installed; only file signature and SHA-256 were checked.")]
    try:
        reader = PdfReader(str(path), strict=True)
        if reader.is_encrypted:
            issues.append(issue("PDF_ENCRYPTED", "warning", "PDF is encrypted; page structure and metadata may be inaccessible."))
        try:
            metadata = {str(k).lstrip("/").lower(): str(v) for k, v in (reader.metadata or {}).items() if v is not None}
        except Exception:
            issues.append(issue("PDF_METADATA_UNREADABLE", "warning", "PDF metadata could not be read."))
        if not metadata.get("title"):
            issues.append(issue("PDF_TITLE_MISSING", "warning", "PDF title metadata is missing."))
        if not metadata.get("author"):
            issues.append(issue("PDF_AUTHOR_MISSING", "warning", "PDF author metadata is missing."))
        try:
            pages = len(reader.pages)
            metadata["page_count"] = pages
            if pages == 0:
                issues.append(issue("PDF_NO_PAGES", "error", "PDF contains no pages."))
        except Exception:
            issues.append(issue("PDF_PAGE_TREE_INVALID", "error", "PDF page tree could not be read."))
    except Exception as exc:
        issues.append(issue("PDF_UNREADABLE", "error", "PDF structure could not be read: " + type(exc).__name__))
    return metadata, issues

def inspect_file(value):
    path = Path(value)
    result = {"path": str(path), "format": path.suffix.lower().lstrip(".") or "unknown", "metadata": {}, "issues": [], "sha256": None, "size_bytes": None, "score": 0}
    if not path.is_file():
        result["issues"].append(issue("FILE_NOT_FOUND", "error", "Input is not a readable regular file."))
        return result
    try:
        result["size_bytes"] = path.stat().st_size
        if result["size_bytes"] == 0:
            result["issues"].append(issue("FILE_EMPTY", "error", "File is empty."))
        result["sha256"] = sha256_file(path)
        if path.suffix.lower() == ".epub":
            result["metadata"], found = inspect_epub(path)
            result["issues"].extend(found)
        elif path.suffix.lower() == ".pdf":
            with path.open("rb") as stream:
                if stream.read(5) != b"%PDF-":
                    result["issues"].append(issue("PDF_SIGNATURE_INVALID", "error", "File does not begin with a PDF signature."))
                else:
                    result["metadata"], found = inspect_pdf(path)
                    result["issues"].extend(found)
        else:
            result["issues"].append(issue("FORMAT_UNSUPPORTED", "error", "Only PDF and EPUB are inspected."))
    except OSError as exc:
        result["issues"].append(issue("FILE_READ_ERROR", "error", "File could not be read: " + type(exc).__name__))
    errors = sum(x["severity"] == "error" for x in result["issues"])
    warnings = sum(x["severity"] == "warning" for x in result["issues"])
    result["score"] = max(0, 100 - errors * 25 - warnings * 8)
    infos = sum(x["severity"] == "info" for x in result["issues"])
    result["status"] = "REVIEW_REQUIRED" if errors or warnings else ("LIMITED_CHECK" if infos else "STRUCTURE_CHECKED")
    return result

def write_report(report, destination):
    target = Path(destination)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(str(target), flags, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")

def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only PDF/EPUB structural quality inspection.")
    parser.add_argument("files", nargs="+", help="PDF or EPUB file paths")
    parser.add_argument("--json-out", help="Create a new JSON report; refuses to overwrite an existing file")
    args = parser.parse_args(argv)
    results = [inspect_file(item) for item in args.files]
    report = {"schema_version": "1.0", "mode": "READ_ONLY_STRUCTURAL_INSPECTION", "files_inspected": len(results), "results": results,
              "limitations": ["No manuscript text is extracted or evaluated.", "No files are modified, repaired, renamed, moved, or deleted.",
                              "PDF structural checks require optional pypdf; without it only signature and hash are checked.",
                              "A passing score is not editorial, legal, accessibility, or publishing approval."]}
    if args.json_out:
        try:
            write_report(report, args.json_out)
        except FileExistsError:
            print("ERROR: report already exists; choose a new path.", file=sys.stderr)
            return 2
        except OSError as exc:
            print("ERROR: cannot write report: " + str(exc), file=sys.stderr)
            return 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if any(any(x["severity"] == "error" for x in r["issues"]) for r in results) else 0

if __name__ == "__main__":
    raise SystemExit(main())
