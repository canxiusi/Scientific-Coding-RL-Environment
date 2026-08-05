"""Replay both controls and compare Harbor with the offline verifier."""

import argparse
import datetime
import json
import subprocess
from evaluate import ROOT, CATALOG, build


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("domains", nargs="*")
    parser.add_argument(
        "--reuse-cbmc",
        action="store_true",
        help="Use the local scirl-cbmc:base already built from this task",
    )
    args = parser.parse_args()
    tasks = [t for t in CATALOG if not args.domains or t["domain"] in args.domains]
    if not tasks or set(args.domains) - {t["domain"] for t in tasks}:
        parser.error("unknown domain")
    output = (
        ROOT
        / "results/local/harbor"
        / datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    )
    output.mkdir(parents=True)
    rows = []
    for task in tasks:
        if task["domain"] == "mathematics" and not args.reuse_cbmc:
            build(task)
        for agent in ["oracle", "nop"]:
            name = task["id"] + "-" + agent
            with (output / (name + ".log")).open("w") as log:
                subprocess.run(
                    [
                        "harbor",
                        "run",
                        "-p",
                        str(ROOT / task["path"]),
                        "-a",
                        agent,
                        "-o",
                        str(output),
                        "--job-name",
                        name,
                    ],
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=True,
                    timeout=3600,
                )
            (trial,) = (output / name).glob("*/result.json")
            result = json.loads(trial.read_text())
            if result.get("exception_info"):
                raise RuntimeError(result["exception_info"]["exception_message"])
            reward = result["verifier_result"]["rewards"]["functional"]
            variant = "reference" if agent == "oracle" else "original"
            expected = json.loads(
                (
                    ROOT / "results/validated" / task["id"] / variant / "reward.json"
                ).read_text()
            )["functional"]
            if abs(reward - expected) > 1e-10:
                raise RuntimeError(f"{name} score {reward} differs from {expected}")
            row = dict(task=task["id"], agent=agent, reward=reward)
            rows.append(row)
            print(json.dumps(row), flush=True)
            (output / "summary.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
