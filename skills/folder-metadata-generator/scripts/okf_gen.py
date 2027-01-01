#!/usr/bin/env python3
"""okf_gen.py — Generate per-folder .okf metadata files.

Adapted from ai-agent-boot-dev's get_files_info / get_file_content / write_file.
Scans a directory tree bottom-up and writes one `.okf` per directory listing its
immediate children with size + sha256 hash + one-line content descriptor.
Only rewrites a directory's `.okf` when its children changed (mtime/hash based).

The `.okf` file is markdown and doubles as an AGENTS.md-style context file
(flat one level — child directories carry their own `.okf`).

Usage:
    python3 okf_gen.py <root_dir> [--ignore .git,__pycache__,.env] [--ext .okf]
"""

import argparse
import hashlib
import os
import sys
from datetime import datetime, timezone

DEFAULT_IGNORES = {
    ".git", "__pycache__", ".env", ".venv", "node_modules",
    ".pytest_cache", "build", "dist", ".mypy_cache", ".DS_Store",
    "*.pyc", "*.pyo", ".idea", ".vscode",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def first_line(path, max_chars=90):
    """First non-empty line of a file, comment markers stripped — content descriptor."""
    try:
        with open(path, "r", errors="replace") as f:
            for raw in f:
                line = raw.strip()
                if not line:
                    continue
                for mark in ("# ", "//", "/*", "--", "* "):
                    if line.startswith(mark):
                        line = line[len(mark):].strip()
                return line[:max_chars]
    except Exception:
        return ""
    return ""


def should_ignore(name, ignores):
    for pat in ignores:
        if pat.startswith("*") and name.endswith(pat[1:]):
            return True
        if name == pat:
            return True
        if name.startswith(pat + "/") or name.startswith(pat + os.sep):
            return True
    return False


def list_children(working_directory, directory, ignores):
    """Like get_files_info but returns structured child records."""
    target = os.path.normpath(os.path.join(working_directory, directory))
    if not os.path.isdir(target):
        return None
    children = []
    for name in sorted(os.listdir(target)):
        if should_ignore(name, ignores):
            continue
        child_path = os.path.join(target, name)
        rel = name if directory == "." else os.path.normpath(os.path.join(directory, name))
        if os.path.isdir(child_path):
            children.append({"name": name + "/", "type": "dir", "size": "-",
                             "hash": "-", "about": name, "rel": rel})
        else:
            size = os.path.getsize(child_path)
            digest = sha256_file(child_path)
            about = first_line(child_path)
            children.append({"name": name, "type": "file", "size": f"{size} B",
                             "hash": digest[:12], "about": about, "rel": rel})
    return children


def dir_hash(children):
    h = hashlib.sha256()
    for c in children:
        h.update(f"{c['name']}|{c['type']}|{c['size']}|{c['hash']}".encode())
    return h.hexdigest()[:16]


def purpose_for(directory, target):
    readme = os.path.join(target, "README.md")
    if os.path.isfile(readme):
        line = first_line(readme, max_chars=120)
        if line:
            return line
    return directory if directory != "." else "root"


def render_okf(dir_name, parent_rel, children, dir_hash_val, purpose, updated):
    lines = []
    lines.append(f"# .okf — {dir_name}")
    lines.append("")
    lines.append(f"**Parent:** {parent_rel}")
    lines.append(f"**Hash:** {dir_hash_val}")
    lines.append(f"**Updated:** {updated}")
    lines.append("")
    lines.append("## Purpose")
    lines.append("")
    lines.append(purpose)
    lines.append("")
    lines.append("## Children")
    lines.append("")
    lines.append("| Name | Type | Size | Hash | About |")
    lines.append("|------|------|------|------|-------|")
    for c in children:
        lines.append(f"| {c['name']} | {c['type']} | {c['size']} | {c['hash']} | {c['about']} |")
    lines.append("")
    lines.append("> Regenerate when any child's mtime or hash changes. Flat one level only —")
    lines.append("> child directories carry their own `.okf`.")
    return "\n".join(lines) + "\n"


def parse_ignores(extra):
    ignores = set(DEFAULT_IGNORES)
    if extra:
        for pat in extra.split(","):
            pat = pat.strip()
            if pat:
                ignores.add(pat)
    return ignores


def generate(working_directory, directory, ignores, ext=".okf"):
    """Bottom-up post-order scan. Returns (dir_hash, changed, summary).

    The metadata file itself is excluded from the scan so rewriting it
    (timestamp change) cannot invalidate its own hash.
    """
    okf_name = ".okf" if not ext else (".okf" if ext == ".okf" else ext)
    scan_ignores = set(ignores)
    scan_ignores.add(okf_name)

    target = os.path.normpath(os.path.join(working_directory, directory))
    children = list_children(working_directory, directory, scan_ignores)
    if children is None:
        return None, False, {"created": 0, "updated": 0, "skipped": 0, "dirs": 0}

    summary = {"created": 0, "updated": 0, "skipped": 0, "dirs": 1}
    for c in children:
        if c["type"] == "dir":
            _, _, child_summary = generate(working_directory, c["rel"], ignores, ext)
            for k in ("created", "updated", "skipped", "dirs"):
                summary[k] += child_summary[k]

    h = dir_hash(children)
    okf_path = os.path.join(target, okf_name)

    existing_hash = None
    if os.path.isfile(okf_path):
        try:
            with open(okf_path, "r", errors="replace") as f:
                for raw in f:
                    stripped = raw.strip()
                    if stripped.startswith("**Hash:**"):
                        existing_hash = stripped.removeprefix("**Hash:**").strip()
                        break
        except Exception:
            pass

    if directory == ".":
        parent_rel = "root"
    else:
        parent_dir = os.path.dirname(directory)
        parent_rel = (parent_dir + "/" if parent_dir else "") + okf_name

    display_name = directory if directory != "." else os.path.basename(working_directory) or "/"
    purpose = purpose_for(directory, target)
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    content = render_okf(
        dir_name=display_name,
        parent_rel=parent_rel,
        children=children,
        dir_hash_val=h,
        purpose=purpose,
        updated=updated,
    )

    if existing_hash == h:
        summary["skipped"] += 1
        action = "skipped"
    else:
        try:
            with open(okf_path, "w") as f:
                f.write(content)
            summary["created" if existing_hash is None else "updated"] += 1
            action = "created" if existing_hash is None else "updated"
        except Exception as e:
            print(f"Error writing {okf_path}: {e}", file=sys.stderr)
            summary["skipped"] += 1
            action = "error"

    print(f"[{action}] {directory or '.'}/.okf  ({len(children)} children, hash {h})")
    return h, (action != "skipped"), summary


def main():
    parser = argparse.ArgumentParser(description="Generate per-folder .okf metadata files.")
    parser.add_argument("root", nargs="?", default=".", help="Root directory to scan (default: cwd)")
    parser.add_argument("--ignore", default=",".join(sorted(DEFAULT_IGNORES)),
                        help="Comma-separated ignore patterns")
    parser.add_argument("--ext", default=".okf", help="Metadata file extension (default: .okf)")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"Error: {root} is not a directory", file=sys.stderr)
        sys.exit(1)

    ignores = parse_ignores(args.ignore)
    _, _, summary = generate(root, ".", ignores, args.ext)

    print("\nDone.")
    print(f"  Directories scanned: {summary['dirs']}")
    print(f"  .okf created:   {summary['created']}")
    print(f"  .okf updated:   {summary['updated']}")
    print(f"  .okf skipped:   {summary['skipped']} (unchanged)")


if __name__ == "__main__":
    main()
