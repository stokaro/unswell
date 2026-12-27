#!/usr/bin/env python3
"""Replay the frozen comparison and contextual source measurements with Unswell."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ENGINE_COMMIT = "c35f2999b05127854bfaa797e70a478ce6016ff0"
PROFILES = ("technical", "strict")


def location(value):
    return {"start": value["span"]["start"], "end": value["span"]["end"],
            "first_line": value["start"]["line"], "last_line": value["end"]["line"]}


def measure(cli, directory, source, profile):
    path = directory / (source["id"] + ".md")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != source["sha256"]:
        raise ValueError(f"{path}: source hash differs")
    process = subprocess.run(
        [str(cli), "check", "--project-root", str(directory), "--stdin", "--filename", source["path"],
         "--profile", profile, "--allow-empty", "--no-gate", "--report", "json:-"],
        input=raw, capture_output=True, check=False, timeout=45,
    )
    if process.returncode not in (0, 2):
        raise ValueError(f"{path}: unexpected exit {process.returncode}: {process.stderr.decode(errors='replace')}")
    report = json.loads(process.stdout)
    manifest = report["manifest"]
    if manifest["tool_commit"] != ENGINE_COMMIT:
        raise ValueError(f"{path}: CLI commit differs from the frozen build")
    findings = []
    for finding in report["findings"] or []:
        rule = finding["rule_id"]
        if finding.get("suppressed") or (source["pool"] == "contextual" and rule not in source["rules"]):
            continue
        primary = location(finding["primary"])
        related = [location(item) for item in finding.get("related") or []]
        identifier = f"{source['id']}:{rule}:{primary['start']}:{primary['end']}"
        findings.append({"key": identifier, "rule": rule, "version": finding["rule_version"],
                         "scope": finding["scope"], "severity": finding["severity"], "gate": finding["gate"],
                         "primary": primary, "related": related})
    return {"id": source["id"], "profile": profile, "complete": manifest["complete"], "findings": findings}


def replay(cli, directory, sources):
    jobs = [(source, profile) for source in sources for profile in PROFILES]
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(lambda job: measure(cli, directory, *job), jobs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--sources", type=Path, required=True,
                        help="directory of pinned <id>.md source files without project configuration")
    args = parser.parse_args()
    sources = json.loads((HERE / "sources.json").read_bytes())
    measurements = replay(args.cli.resolve(), args.sources.resolve(), sources)
    if measurements != json.loads((HERE / "findings.json").read_bytes()):
        raise ValueError("gates, findings, source locations, or completion differ from the frozen record")
    print(f"Verified {len(measurements)} profile measurements on {len(sources)} frozen source versions")


if __name__ == "__main__":
    main()
