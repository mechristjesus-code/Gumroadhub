#!/usr/bin/env python3
"""Local, owner-operated release approval ledger. Never publishes or uploads."""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

GATES = (
    "manuscript", "metadata", "cover", "format",
    "links", "rights", "pricing",
)
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,79}$")

class ApprovalError(ValueError):
    pass

def load_json(path):
    try:
        with Path(path).open("r", encoding="utf-8") as stream:
            return json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        raise ApprovalError("Cannot read valid JSON input: " + type(exc).__name__) from exc

def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def validate_quality(report):
    if not isinstance(report, dict) or report.get("mode") != "READ_ONLY_STRUCTURAL_INSPECTION":
        raise ApprovalError("Quality report is not a recognized read-only inspector report.")
    results = report.get("results")
    if not isinstance(results, list) or not results:
        raise ApprovalError("Quality report contains no inspected files.")
    errors, warnings, limited = [], [], []
    for item in results:
        if not isinstance(item, dict):
            raise ApprovalError("Quality report contains a malformed file result.")
        if not item.get("sha256") or not re.fullmatch(r"[0-9a-f]{64}", str(item["sha256"])):
            raise ApprovalError("Every inspected file must have a SHA-256 fingerprint.")
        status = item.get("status")
        if status == "REVIEW_REQUIRED":
            errors.append(str(item.get("path", "unknown file")))
        elif status == "LIMITED_CHECK":
            limited.append(str(item.get("path", "unknown file")))
        for issue in item.get("issues", []):
            if issue.get("severity") == "error":
                errors.append(str(item.get("path", "unknown file")))
            elif issue.get("severity") == "warning":
                warnings.append(str(item.get("path", "unknown file")))
    if errors:
        raise ApprovalError("Approval blocked: quality report contains errors or REVIEW_REQUIRED results.")
    return sorted(set(warnings)), sorted(set(limited))

def validate_checklist(checklist):
    if not isinstance(checklist, dict):
        raise ApprovalError("Checklist must be a JSON object.")
    missing = [key for key in GATES if checklist.get(key) is not True]
    if missing:
        raise ApprovalError("Approval blocked; incomplete owner checks: " + ", ".join(missing))
    return {key: True for key in GATES}

def append_record(path, record):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
    fd = os.open(str(target), flags, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())

def approve(args):
    if not SLUG_RE.fullmatch(args.product):
        raise ApprovalError("Product slug must be 1-80 lowercase letters, digits, dots, underscores, or hyphens.")
    expected = "APPROVE " + args.product
    if args.confirm != expected:
        raise ApprovalError("Exact owner confirmation required: " + expected)
    quality_path, checklist_path = Path(args.quality_report), Path(args.checklist)
    quality = load_json(quality_path)
    checklist = load_json(checklist_path)
    warnings, limited = validate_quality(quality)
    if warnings and not args.acknowledge_warnings:
        raise ApprovalError("Warnings require --acknowledge-warnings after owner review.")
    if limited and not args.accept_limited_check:
        raise ApprovalError("Limited structural checks require --accept-limited-check after manual verification.")
    gates = validate_checklist(checklist)
    record = {
        "schema_version": "1.0",
        "event": "OWNER_APPROVED_FOR_RELEASE_LOCAL_ONLY",
        "product": args.product,
        "approved_at_utc": datetime.now(timezone.utc).isoformat(),
        "quality_report_sha256": sha256_file(quality_path),
        "quality_files": len(quality["results"]),
        "quality_warnings_acknowledged": bool(warnings),
        "limited_checks_accepted": bool(limited),
        "owner_checklist": gates,
        "approval_scope": "LOCAL_RELEASE_RECORD_ONLY",
        "publishing_performed": False,
        "external_actions_performed": False,
    }
    append_record(args.ledger, record)
    print(json.dumps(record, indent=2, ensure_ascii=False))
    return 0

def history(args):
    path = Path(args.ledger)
    if not path.exists():
        print("No local approval records.")
        return 0
    count = 0
    with path.open("r", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                print(json.dumps(json.loads(line), ensure_ascii=False))
                count += 1
    print("records=" + str(count))
    return 0

def build_parser():
    parser = argparse.ArgumentParser(description="Owner-controlled local publishing approval ledger; never publishes.")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("approve", help="Record an explicit local owner approval")
    add.add_argument("--product", required=True, help="Stable product slug")
    add.add_argument("--quality-report", required=True, help="JSON report from ebook_quality_inspector.py")
    add.add_argument("--checklist", required=True, help="JSON object with all seven owner checks set to true")
    add.add_argument("--confirm", required=True, help='Type exactly: APPROVE <product-slug>')
    add.add_argument("--acknowledge-warnings", action="store_true", help="Confirm all quality warnings were manually reviewed")
    add.add_argument("--accept-limited-check", action="store_true", help="Confirm limited parser checks were manually supplemented")
    add.add_argument("--ledger", default="data/release_approvals.jsonl")
    add.set_defaults(func=approve)
    show = sub.add_parser("history", help="Read local approval history")
    show.add_argument("--ledger", default="data/release_approvals.jsonl")
    show.set_defaults(func=history)
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ApprovalError as exc:
        print("BLOCKED: " + str(exc), file=sys.stderr)
        return 2
    except FileExistsError:
        print("BLOCKED: approval ledger path conflict.", file=sys.stderr)
        return 2
    except OSError as exc:
        print("ERROR: local ledger operation failed: " + type(exc).__name__, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
