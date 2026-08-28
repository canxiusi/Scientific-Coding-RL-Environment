"""Check the packaged task metadata, scoring evidence and shared runner copies."""

import hashlib
import json
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "results/validated"


def read(path):
    return json.loads(path.read_text())


def require(ok, label):
    if not ok:
        raise ValueError(f"Release check failed for {label}")


def validate():
    catalog = read(ROOT / "catalog.json")
    docker = read(RECORDS / "docker-controls.json")
    harbor = read(RECORDS / "harbor-controls.json")
    historical = read(ROOT / "results/historical/model-runs.json")
    require(
        {r["task"] for r in historical} == {t["id"] for t in catalog}
        and len(historical) == len(catalog),
        "historical task coverage",
    )
    attempts = {r["task"]: r for r in historical}

    require(
        len(catalog) == len(docker) == len({t["domain"] for t in catalog}) == 7,
        "domains",
    )
    require(len(harbor) == 2 * len(catalog), "Harbor trial count")
    rows = {(r["task"], r["agent"]): r["reward"] for r in harbor}
    for task in catalog:
        slug = task["id"]
        folder = ROOT / task["path"]
        total = task["checks"]
        (record,) = [r for r in docker if r["task"] == slug]
        require(record["checks"] == total and record["base"] == task["base"], slug)
        if folder.exists():
            spec = tomllib.loads((folder / "task.toml").read_text())
            require(spec["metadata"]["revision"] == task["base"], slug)
            require(spec["metadata"]["domain"] == task["domain"], slug)
            provenance = read(folder / "provenance.json")
            require(all(provenance[k] == v for k, v in task.items()), slug)
            contract = read(folder / "tests/contract.json")
            require(
                contract
                == dict(id=slug, src=task["src"], domain=task["domain"], count=total),
                slug,
            )
            copies = ["solution/apply_fix.py", "tests/grade.py"]
            if task["domain"] != "mathematics":
                copies.append("tests/runner.py")
            for name in copies:
                path = folder / name
                require(
                    path.read_bytes() == (ROOT / "harness" / path.name).read_bytes(),
                    path,
                )
            source = read(folder / "source.json")
            require(all(record[k] == source[k] for k in ("files", "bytes")), slug)
        keys = None
        scores = record["scores"]
        for variant in ("original", "partial", "reference"):
            dest = RECORDS / slug / variant
            details = read(dest / "details.json")
            episode = read(dest / "episode.json")
            checks = details["checks"]
            if keys is None:
                keys = checks.keys()
            require(checks.keys() == keys and len(checks) == total, dest)
            require(all(type(value) is bool for value in checks.values()), dest)
            require(
                sum(checks.values()) == details["passed"] == episode["passed"], dest
            )
            require(details["task"] == episode["id"] == slug, dest)
            require(details["total"] == episode["total"] == total, dest)
            require(
                not (
                    episode["env_error"]
                    or episode["error"]
                    or details["candidate_error"]
                ),
                dest,
            )
            reward = read(dest / "reward.json")["functional"]
            require(
                reward
                == scores[variant]
                == episode["reward"]
                == details["passed"] / total,
                dest,
            )
        require(scores["original"] < scores["partial"] < scores["reference"] == 1, slug)
        require(
            rows[slug, "oracle"] == scores["reference"]
            and rows[slug, "nop"] == scores["original"],
            slug,
        )
        historical_task = attempts[slug]
        require(historical_task["origin"] == task["origin"], slug)
        replay = historical_task.get("archived_patch_replay")
        if replay:
            require(replay["total"] == total and replay["checks"].keys() == keys, slug)
            require(all(type(x) is bool for x in replay["checks"].values()), slug)
            require(sum(replay["checks"].values()) == replay["passed"], slug)
            require(replay["functional"] == replay["passed"] / total, slug)
        print(slug, total, "checks verified")


def verify_manifest():
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        path = ROOT / name
        require(path.resolve().is_relative_to(ROOT), name)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, name)


if __name__ == "__main__":
    validate()
    verify_manifest()
    print("Release checks passed")
