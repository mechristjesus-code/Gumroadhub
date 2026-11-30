#!/usr/bin/env python3
"""Analyze an existing read-only ebook audit manifest; never opens source ebooks."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

SUPPORTED = {".pdf", ".epub", ".mobi", ".azw", ".azw3", ".doc", ".docx", ".html", ".htm"}
PLACEHOLDERS = {"book", "ebook", "final", "untitled", "document", "new document", "copy"}

def analyze(manifest):
    if not isinstance(manifest, dict) or manifest.get("schema") != 1 or not isinstance(manifest.get("files"), list):
        raise ValueError("Expected a schema-1 ebook audit manifest with a files array")
    files = manifest["files"]
    by_hash, by_name = defaultdict(list), defaultdict(list)
    items = []
    for row in files:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            continue
        path = row["path"]
        name = row.get("name") or Path(path).name
        ext = (row.get("extension") or Path(name).suffix).lower()
        flags = []
        if row.get("audit_status") == "ERROR": flags.append("AUDIT_ERROR")
        if row.get("audit_status") == "SKIPPED_SIZE_LIMIT": flags.append("HASH_SKIPPED_SIZE_LIMIT")
        if row.get("size_bytes") == 0: flags.append("EMPTY_FILE")
        if ext not in SUPPORTED: flags.append("UNSUPPORTED_OR_UNKNOWN_FORMAT")
        stem = Path(name).stem.strip().lower()
        normalized = " ".join(stem.replace("_", " ").replace("-", " ").split())
        if not normalized or normalized in PLACEHOLDERS: flags.append("WEAK_FILENAME_METADATA")
        if row.get("sha256"): by_hash[row["sha256"]].append(path)
        by_name[name.casefold()].append(path)
        items.append({"path": path, "format": ext or "(none)", "size_bytes": row.get("size_bytes"), "flags": flags})
    duplicates = [{"sha256": h, "paths": paths} for h, paths in by_hash.items() if len(paths) > 1]
    name_collisions = [{"normalized_name": n, "paths": paths} for n, paths in by_name.items() if len(paths) > 1]
    summary = {"files": len(items), "flagged_files": sum(bool(x["flags"]) for x in items),
               "duplicate_content_groups": len(duplicates), "filename_collision_groups": len(name_collisions),
               "format_counts": {ext: sum(x["format"] == ext for x in items) for ext in sorted({x["format"] for x in items})}}
    return {"schema": 1, "source_manifest": manifest.get("created_utc"), "mode": "ANALYSIS_ONLY_NO_SOURCE_ACCESS",
            "notice": "Flags are review suggestions, not proof of bad content. Duplicate files are not deleted or modified.",
            "summary": summary, "items": items, "duplicate_content_groups": duplicates, "filename_collision_groups": name_collisions}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--output", type=Path, help="New report path; refuses to overwrite")
    args = ap.parse_args()
    data = json.loads(args.manifest.expanduser().read_text(encoding="utf-8"))
    report = json.dumps(analyze(data), indent=2) + "\n"
    if args.output:
        out = args.output.expanduser()
        if out.exists(): ap.error("output exists; refusing to overwrite")
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("x", encoding="utf-8") as f: f.write(report)
        print("Report:", out)
    else: print(report, end="")
if __name__ == "__main__": main()
