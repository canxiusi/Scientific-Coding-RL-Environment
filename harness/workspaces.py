"""Materialize the full pinned Git exports without depending on the author's Mac."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "catalog.json").read_text())


def fingerprint(directory):
    rows = []
    total = 0
    for file in sorted(directory.rglob("*")):
        if file.is_symlink():
            content = os.fsencode(os.readlink(file))
            digest = hashlib.sha256(content).hexdigest()
            mode = "link"
        elif file.is_file():
            total += file.stat().st_size
            with file.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            mode = "exec" if file.stat().st_mode & 0o111 else "file"
        else:
            continue
        rows.append([file.relative_to(directory).as_posix(), mode, digest])
    data = json.dumps(rows, separators=(",", ":")).encode()
    return dict(files=len(rows), bytes=total, sha256=hashlib.sha256(data).hexdigest())


def materialize(t, upstream=None):
    path = ROOT / t["path"]
    dest = path / "environment/workspace"
    expected = json.loads((path / "source.json").read_text())
    if dest.exists():
        if fingerprint(dest) != expected:
            raise RuntimeError(
                f"Existing workspace differs from the release. Preserve changes before moving {dest} aside."
            )
        return
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        tmp = Path(tmp)
        exported = tmp / "sources"
        exported.mkdir()
        repo = upstream / t["repo"] if upstream else tmp / "upstream"
        git = ["git", "-C", str(repo)]
        if upstream is None:
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(
                git + ["fetch", "--no-tags", "--depth=1", t["remote"], t["base"]],
                check=True,
            )
        with subprocess.Popen(
            git + ["archive", "--format=tar", t["base"]], stdout=subprocess.PIPE
        ) as proc:
            subprocess.run(
                ["tar", "-xf", "-", "-C", str(exported)], stdin=proc.stdout, check=True
            )
            if proc.wait():
                raise RuntimeError(f"git archive failed for {t['repo']}")
        if fingerprint(exported) != expected:
            raise RuntimeError(f"Snapshot mismatch for {t['repo']}")
        exported.rename(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--upstream", type=Path, help="Parent directory of local Git repositories"
    )
    parser.add_argument("--domain", choices=[t["domain"] for t in CATALOG])
    args = parser.parse_args()
    for task in CATALOG:
        if args.domain is None or args.domain == task["domain"]:
            materialize(task, args.upstream)
            print(task["repo"], task["base"], "verified", flush=True)
