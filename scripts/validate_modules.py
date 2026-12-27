"""Run active fuzzing or collect statement coverage across the Go module inventory."""

import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FUZZ_SECONDS = 10
WORKERS = 2


def test_modules():
    for line in (ROOT / ".gomodules").read_text().splitlines():
        directory, role = line.split()
        if role in {"runtime", "consumer"}:
            yield directory
        elif role not in {"tools", "records"}:
            raise ValueError(f"unknown role for {directory}: {role}")


def environment():
    info = json.loads(subprocess.check_output(["go", "env", "-json", "GOVERSION", "GOOS", "GOARCH"]))
    info["commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    return info


def fuzz_targets(modules):
    targets = set()
    for module in modules:
        listing = subprocess.check_output(
            ["go", "test", "-count=1", "-json", "-list", "^Fuzz", "./..."], cwd=ROOT / module, text=True
        )
        for line in listing.splitlines():
            event = json.loads(line)
            name = event.get("Output", "").strip()
            if event["Action"] == "output" and re.fullmatch(r"Fuzz\w*", name):
                targets.add((module, event["Package"], name))
    if not targets:
        raise ValueError("no active fuzz targets found")
    return sorted(targets)


def run_fuzz(module, package, name):
    command = [
        "go", "test", "-count=1", "-run=^$", f"-fuzz=^{name}$",
        f"-fuzztime={FUZZ_SECONDS}s", f"-parallel={WORKERS}", package,
    ]
    print(module, *command, flush=True)
    result = subprocess.run(command, cwd=ROOT / module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(result.stdout, flush=True)
    result.check_returncode()
    executions = re.findall(r"execs: (\d+)", result.stdout)
    if "now fuzzing with" not in result.stdout or not executions or int(executions[-1]) == 0:
        raise ValueError(f"{package}.{name}: no active fuzzing recorded")
    return dict(module=module, package=package, name=name, executions=int(executions[-1]))


def fuzz(modules, output):
    targets = fuzz_targets(modules)
    report = dict(environment=environment(), modules=modules, seconds=FUZZ_SECONDS, workers=WORKERS,
                  target_count=len(targets), passed=[])
    for target in targets:
        report["passed"].append(run_fuzz(*target))
        output.write_text(json.dumps(report, indent=2) + "\n")


MODULE = "github.com/stokaro/unswell"
AREAS = {
    "engine-and-scoring": [MODULE],
    "rules": [f"{MODULE}/rule", f"{MODULE}/ruleset", f"{MODULE}/builtin"],
    "configuration": [f"{MODULE}/config", f"{MODULE}/internal/appconfig"],
    "source-mapping": [f"{MODULE}/extract", f"{MODULE}/document", f"{MODULE}/internal/mapping"],
}


def read_profile(lines, inventory):
    """Count each source block once across the packages exercising it."""
    if next(lines, "").strip() != "mode: set":
        raise ValueError("expected a set coverage profile")
    blocks = {}
    for line in lines:
        location, size, hit = line.split()
        package = location.rsplit("/", 1)[0]
        if package not in inventory or not re.fullmatch(r".+\.go:\d+\.\d+,\d+\.\d+", location):
            raise ValueError(f"unexpected coverage location: {location}")
        if not size.isdecimal() or hit not in {"0", "1"}:
            raise ValueError(f"invalid coverage counters: {line}")
        counts = blocks.setdefault(package, {})
        statements, seen = counts.get(location, (int(size), False))
        if statements != int(size):
            raise ValueError(f"conflicting block sizes: {location}")
        counts[location] = statements, seen or hit == "1"
    missing = {name for name, has_source in inventory.items() if has_source and name not in blocks}
    if missing:
        raise ValueError(f"missing coverage for {sorted(missing)}")
    return {name: measure(blocks.get(name, {}).values()) for name in inventory}


def measure(rows):
    statements = covered = 0
    for size, hit in rows:
        statements += size
        if hit:
            covered += size
    return counts(statements, covered)


def counts(statements, covered):
    percent = round(100 * covered / statements, 3) if statements else None
    return dict(statements=statements, covered=covered, percent=percent)


def coverage_report(packages):
    areas = {}
    failures = []
    for area, members in [*AREAS.items(), ("overall", sorted(packages))]:
        statements = sum(packages[name]["statements"] for name in members)
        covered = sum(packages[name]["covered"] for name in members)
        target = 85 if area == "overall" else 90
        areas[area] = dict(**counts(statements, covered), target=target, packages=members)
        if not statements or covered * 100 < statements * target:
            failures.append(area)
    return dict(packages=packages, overall=areas.pop("overall"), areas=areas, failures=failures)


def cover(modules, output):
    packages = {}
    inventory = {}
    for module in modules:
        listing = subprocess.check_output(
            ["go", "list", "-f", "{{.ImportPath}} {{len .GoFiles}} {{len .CgoFiles}}", "./..."],
            cwd=ROOT / module, text=True,
        )
        sources = {}
        for line in listing.splitlines():
            package, go, cgo = line.split()
            sources[package] = int(go) + int(cgo) > 0
        if not sources or packages.keys() & sources.keys():
            raise ValueError(f"empty or overlapping module: {module}")
        inventory[module] = sorted(sources)
        profile = output.parent / (module.replace("/", "-") if module != "." else "root")
        command = ["go", "test", "-count=1", "-timeout=25m", "-covermode=set",
                   f"-coverprofile={profile}.out", "-coverpkg=./...", "./..."]
        print(module, *command, flush=True)
        subprocess.run(command, cwd=ROOT / module, check=True)
        with Path(f"{profile}.out").open() as lines:
            packages.update(read_profile(lines, sources))
    report = coverage_report(packages)
    report.update(environment=environment(), modules=inventory)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    for area, stats in [*report["areas"].items(), ("overall", report["overall"])]:
        print(f"{area}: {stats['covered']}/{stats['statements']} ({stats['percent']}%), target {stats['target']}%")
    if report["failures"]:
        raise SystemExit("coverage below target: " + ", ".join(report["failures"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=["fuzz", "list", "cover"])
    args = parser.parse_args()
    modules = list(test_modules())
    if args.suite == "list":
        for target in fuzz_targets(modules):
            print(*target)
        return
    directory = ROOT / "artifacts" / args.suite
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / "summary.json"
    output.unlink(missing_ok=True)
    if args.suite == "fuzz":
        fuzz(modules, output)
    else:
        cover(modules, output)


if __name__ == "__main__":
    main()
