"""Install and verify task archives from the dataset pinned by this release."""

import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile
import urllib.request

from workspaces import CATALOG, ROOT, fingerprint


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(directory, record):
    for name, expected in record["task_files"].items():
        if digest(directory / name) != expected:
            raise ValueError(f"Task file differs: {directory / name}")
    expected_source = json.loads((directory / "source.json").read_text())
    if fingerprint(directory / "environment/workspace") != expected_source:
        raise ValueError(f"Workspace differs: {directory}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        help="Local dataset snapshot containing release.json",
    )
    parser.add_argument("--domain", choices=[task["domain"] for task in CATALOG])
    args = parser.parse_args()
    pin = json.loads((ROOT / "dataset-requirement.json").read_text())
    local = args.dataset_dir
    if local is None:
        sibling = ROOT.parent / "Hugging-Face-Datasets/task-index"
        if sibling.is_dir():
            local = sibling
        elif not pin["hf_repository"] or not pin["hf_revision"]:
            parser.error(
                "Supply --dataset-dir pointing to the matching HF dataset draft"
            )
    with tempfile.TemporaryDirectory() as temp:

        def fetch(name):
            if local is not None:
                return local / name
            path = Path(temp) / Path(name).name
            url = f"https://huggingface.co/datasets/{pin['hf_repository']}/resolve/{pin['hf_revision']}/{name}"
            urllib.request.urlretrieve(url, path)
            return path

        manifest = fetch("release.json")
        if digest(manifest) != pin["release_sha256"]:
            raise ValueError("Dataset release digest differs from the code release")
        release = json.loads(manifest.read_text())
        tasks = release["tasks"]
        if (
            set(tasks) != {t["id"] for t in CATALOG}
            or release["dataset_version"] != pin["dataset_version"]
            or len(tasks) != pin["task_count"]
        ):
            raise ValueError("Incompatible task catalog or version")
        for task in CATALOG:
            if args.domain and task["domain"] != args.domain:
                continue
            record = tasks[task["id"]]
            dest = ROOT / task["path"]
            if dest.exists():
                verify(dest, record)
            else:
                archive = fetch(record["archive"])
                if digest(archive) != record["sha256"]:
                    raise ValueError(f"Archive checksum mismatch: {task['id']}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                    unpacked = Path(tmp) / "task"
                    with tarfile.open(archive) as stream:
                        stream.extractall(unpacked, filter="data")
                    verify(unpacked, record)
                    unpacked.rename(dest)
            print(task["id"], "verified", flush=True)


if __name__ == "__main__":
    main()
