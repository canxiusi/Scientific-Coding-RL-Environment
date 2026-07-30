"""Score a submitted source tree in a separate Docker container."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import shutil
import sys
from apply_fix import apply

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "catalog.json").read_text())


def build(t):
    base = ROOT / t["path"]
    image = "scirl-" + t["domain"] + ":verify"
    if t["domain"] == "mathematics":
        subprocess.run(
            [
                "docker",
                "build",
                "-q",
                "-t",
                "scirl-cbmc:base",
                "-f",
                str(base / "environment/Base.Dockerfile"),
                str(base / "environment"),
            ],
            check=True,
            stdout=sys.stderr,
        )
    subprocess.run(
        ["docker", "build", "-q", "-t", image, str(base / "tests")],
        check=True,
        stdout=sys.stderr,
    )
    return image


def score(t, workspace, output, image):
    output.mkdir(exist_ok=False, parents=True)
    result = dict(id=t["id"], reward=None, env_error=True)
    try:
        command = [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--pids-limit",
            "256",
            "--memory",
            "4g",
            "--cpus",
            "4",
            "--security-opt",
            "no-new-privileges",
            "-v",
            f"{workspace.resolve()}:/submission:ro",
            "-v",
            f"{output.resolve()}:/logs/verifier",
            image,
            "/bin/sh",
            "/tests/test.sh",
        ]
        with (output / "container.log").open("w") as log:
            subprocess.run(
                command, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1200
            )
        reward = json.loads((output / "reward.json").read_text())["functional"]
        details = json.loads((output / "details.json").read_text())
        if not 0 <= reward <= 1 or reward != details["passed"] / t["checks"]:
            raise ValueError("Inconsistent reward")
        result.update(
            reward=reward,
            env_error=False,
            passed=details["passed"],
            total=t["checks"],
            error=details["candidate_error"],
        )
    except (subprocess.SubprocessError, OSError, ValueError, KeyError) as exc:
        result["error"] = str(exc)
    (output / "episode.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def controls(t, output):
    b = ROOT / t["path"]
    a = b / "environment/workspace"
    image = build(t)
    scores = []
    for variant, patch in [
        ("original", None),
        ("partial", b / "validation/partial.patch"),
        ("reference", b / "solution/fix.patch"),
    ]:
        with tempfile.TemporaryDirectory() as directory:
            w = Path(directory)
            shutil.copytree(a / t["src"], w / t["src"], symlinks=True)
            if patch:
                for line in patch.read_text().splitlines():
                    if line.startswith("+++ b/"):
                        name = line[6:]
                        if (a / name).is_file() and not (w / name).exists():
                            (w / name).parent.mkdir(parents=True, exist_ok=True)
                            shutil.copyfile(a / name, w / name)
                apply(w, patch)
            row = score(t, w, output / t["id"] / variant, image)
            print(json.dumps(dict(variant=variant, **row)), flush=True)
            if row["env_error"] or row.get("error"):
                raise RuntimeError(row)
            scores.append(row["reward"])
    if not scores[0] < scores[1] < scores[2] == 1:
        raise RuntimeError(f"{t['id']} has unexpected scores {scores}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=[t["domain"] for t in CATALOG])
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--workspace", type=Path)
    args = ap.parse_args()
    if args.workspace and not args.task:
        ap.error("--workspace requires --task")
    for task in CATALOG:
        if args.task and task["domain"] != args.task:
            continue
        if args.workspace:
            row = score(task, args.workspace, args.output, build(task))
            print(json.dumps(row))
            sys.exit(int(row["env_error"]))
        controls(task, args.output)
