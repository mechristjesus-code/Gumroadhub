#!/usr/bin/env python3
"""Local ebook production workspace. Metadata-only; never edits source ebooks."""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,79}$")
STATUSES = ("DRAFT", "IN_PROGRESS", "READY_FOR_REVIEW", "ON_HOLD", "ARCHIVED")

class WorkspaceError(ValueError):
    pass

def now():
    return datetime.now(timezone.utc).isoformat()

def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def safe_slug(value):
    if not isinstance(value, str) or not SLUG_RE.fullmatch(value):
        raise WorkspaceError("Project ID must be 1-80 lowercase letters, digits, dots, underscores, or hyphens.")
    return value

def workspace_path(args):
    root = Path(args.workspace).expanduser()
    if not root.is_absolute():
        root = Path.cwd() / root
    return root.resolve()

def project_dir(args, slug):
    return workspace_path(args) / "projects" / safe_slug(slug)

def read_manifest(folder):
    path = folder / "project.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise WorkspaceError("Project manifest is missing or invalid.") from exc
    if not isinstance(data, dict) or data.get("schema_version") != "1.0":
        raise WorkspaceError("Unsupported project manifest schema.")
    return data

def write_new(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(str(path), flags, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())

def append_event(folder, event, details):
    record = {"at_utc": now(), "event": event, "details": details}
    path = folder / "events.jsonl"
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(str(path), flags, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())

def init_project(args):
    slug = safe_slug(args.project)
    title = args.title.strip()
    if not title or len(title) > 200:
        raise WorkspaceError("Title must contain 1-200 characters.")
    folder = project_dir(args, slug)
    folder.mkdir(parents=True, exist_ok=False)
    manifest = {
        "schema_version": "1.0", "project_id": slug, "title": title,
        "created_at_utc": now(), "updated_at_utc": now(),
        "status": "DRAFT", "notes": args.notes or "",
        "artifacts": [], "milestones": []
    }
    try:
        write_new(folder / "project.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
        append_event(folder, "PROJECT_CREATED", {"title": title, "status": "DRAFT"})
    except Exception:
        # Never delete or replace partially created owner data automatically.
        raise
    print("Created local project: " + str(folder))
    return 0

def list_projects(args):
    base = workspace_path(args) / "projects"
    if not base.exists():
        print("No projects yet.")
        return 0
    for folder in sorted(base.iterdir()):
        if folder.is_dir() and not folder.is_symlink():
            try:
                item = read_manifest(folder)
                print(json.dumps({k: item.get(k) for k in ("project_id", "title", "status", "updated_at_utc")}, ensure_ascii=False))
            except WorkspaceError:
                print(json.dumps({"project_id": folder.name, "status": "INVALID_MANIFEST"}))
    return 0

def update_manifest(folder, manifest):
    manifest["updated_at_utc"] = now()
    path = folder / "project.json"
    # Atomic replacement of workspace metadata only; original ebook files are never targeted.
    temp = folder / ".project.json.tmp"
    write_new(temp, json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    os.replace(temp, path)

def set_status(args):
    folder = project_dir(args, args.project)
    manifest = read_manifest(folder)
    if args.status not in STATUSES:
        raise WorkspaceError("Unknown status.")
    previous = manifest["status"]
    manifest["status"] = args.status
    update_manifest(folder, manifest)
    append_event(folder, "STATUS_CHANGED", {"from": previous, "to": args.status})
    print(args.status)
    return 0

def resolve_artifact(root, value):
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    # Resolve parent and reject symlink targets to avoid escaping the chosen local root.
    if candidate.is_symlink():
        raise WorkspaceError("Symlink artifacts are not accepted.")
    resolved = candidate.resolve(strict=True)
    try:
        relative = resolved.relative_to(root)
    except ValueError as exc:
        raise WorkspaceError("Artifact must be inside the current working directory.") from exc
    if not resolved.is_file():
        raise WorkspaceError("Artifact must be a regular file.")
    return resolved, relative.as_posix()

def add_artifact(args):
    folder = project_dir(args, args.project)
    manifest = read_manifest(folder)
    root = Path.cwd().resolve()
    file_path, relative = resolve_artifact(root, args.path)
    record = {"path": relative, "label": (args.label or Path(relative).name)[:120],
              "sha256": digest(file_path), "recorded_at_utc": now()}
    if any(x.get("path") == relative for x in manifest["artifacts"]):
        raise WorkspaceError("Artifact path already recorded; create a new versioned filename instead.")
    manifest["artifacts"].append(record)
    update_manifest(folder, manifest)
    append_event(folder, "ARTIFACT_REGISTERED", {"path": relative, "sha256": record["sha256"]})
    print(json.dumps(record, indent=2))
    return 0

def snapshot(args):
    folder = project_dir(args, args.project)
    manifest = read_manifest(folder)
    root = Path.cwd().resolve()
    verified = []
    for item in manifest["artifacts"]:
        file_path, relative = resolve_artifact(root, item["path"])
        actual = digest(file_path)
        verified.append({"path": relative, "label": item["label"], "sha256": actual,
                         "matches_registered": actual == item["sha256"]})
    snapshot_record = {
        "schema_version": "1.0", "project_id": manifest["project_id"],
        "created_at_utc": now(), "status": manifest["status"],
        "artifacts": verified,
        "all_artifacts_match": all(x["matches_registered"] for x in verified),
        "snapshot_scope": "METADATA_AND_SHA256_ONLY",
        "source_files_modified": False, "publishing_performed": False
    }
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target = folder / "snapshots" / (stamp + ".json")
    write_new(target, json.dumps(snapshot_record, indent=2, ensure_ascii=False) + "\n")
    append_event(folder, "SNAPSHOT_CREATED", {"file": target.name, "all_artifacts_match": snapshot_record["all_artifacts_match"]})
    print(json.dumps(snapshot_record, indent=2))
    return 0 if snapshot_record["all_artifacts_match"] else 2

def show_project(args):
    manifest = read_manifest(project_dir(args, args.project))
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0

def build_parser():
    parser = argparse.ArgumentParser(description="Local ebook production workspace; metadata and fingerprints only.")
    parser.add_argument("--workspace", default="data/production_workspace", help="Local workspace directory (default: data/production_workspace)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init", help="Create a new project without touching source files")
    p.add_argument("--project", required=True); p.add_argument("--title", required=True); p.add_argument("--notes", default="")
    p.set_defaults(func=init_project)
    p = sub.add_parser("list", help="List local projects"); p.set_defaults(func=list_projects)
    p = sub.add_parser("show", help="Show a project manifest")
    p.add_argument("--project", required=True); p.set_defaults(func=show_project)
    p = sub.add_parser("status", help="Change project workflow status")
    p.add_argument("--project", required=True); p.add_argument("--status", required=True, choices=STATUSES); p.set_defaults(func=set_status)
    p = sub.add_parser("add-artifact", help="Register an existing local file by SHA-256; does not copy or modify it")
    p.add_argument("--project", required=True); p.add_argument("--path", required=True); p.add_argument("--label", default="")
    p.set_defaults(func=add_artifact)
    p = sub.add_parser("snapshot", help="Write an immutable metadata/fingerprint snapshot")
    p.add_argument("--project", required=True); p.set_defaults(func=snapshot)
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (WorkspaceError, OSError, json.JSONDecodeError) as exc:
        print("BLOCKED: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
