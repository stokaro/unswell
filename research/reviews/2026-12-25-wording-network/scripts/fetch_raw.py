#!/usr/bin/env python3
"""Fetch public files from raw.githubusercontent.com into a content cache.

usage: fetch_raw.py <jobs jsonl> <cache dir> [--workers N]

A job is {"repository": "owner/name", "ref": "<sha>" or "<sha>~1", "path": "..."}.
The file is stored as <cache>/<key>.txt where key = sha256(repository|ref|path)[:24];
a 404 or an oversized file is recorded in <cache>/missing.jsonl. Nothing is executed.
"""
import argparse, concurrent.futures, hashlib, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

MAX_BYTES = 400_000


def key(job):
    return hashlib.sha256(f"{job['repository']}|{job['ref']}|{job['path']}".encode()).hexdigest()[:24]


def fetch(job):
    url = f"https://raw.githubusercontent.com/{job['repository']}/{urllib.parse.quote(job['ref'], safe='~')}/{urllib.parse.quote(job['path'])}"
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read(MAX_BYTES + 1)
            return ("too_large", None) if len(data) > MAX_BYTES else ("ok", data)
        except urllib.error.HTTPError as error:
            if error.code in (404, 400, 451):
                return (f"http_{error.code}", None)
            time.sleep(3 * (attempt + 1))
        except Exception:  # noqa: BLE001
            time.sleep(3 * (attempt + 1))
    return ("failed", None)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("jobs")
    parser.add_argument("cache")
    parser.add_argument("--workers", type=int, default=8)
    options = parser.parse_args()
    cache = Path(options.cache)
    cache.mkdir(parents=True, exist_ok=True)
    missing_path = cache / "missing.jsonl"
    missing = {json.loads(line)["key"] for line in missing_path.read_text().splitlines()} if missing_path.exists() else set()
    jobs, seen = [], set()
    for line in open(options.jobs):
        job = json.loads(line)
        k = key(job)
        if k in seen or k in missing or (cache / f"{k}.txt").exists():
            seen.add(k)
            continue
        seen.add(k)
        jobs.append((k, job))
    print(f"{len(jobs)} to fetch, {len(seen) - len(jobs)} already settled", flush=True)
    ok = 0
    with missing_path.open("a") as miss, concurrent.futures.ThreadPoolExecutor(options.workers) as pool:
        for number, ((k, job), (status, data)) in enumerate(zip(jobs, pool.map(lambda item: fetch(item[1]), jobs)), 1):
            if status == "ok":
                (cache / f"{k}.txt").write_bytes(data)
                ok += 1
            elif status != "failed":
                miss.write(json.dumps({"key": k, "status": status, **job}) + "\n")
                miss.flush()
            if number % 500 == 0:
                print(f"{number} of {len(jobs)}, {ok} stored", flush=True)
    print(f"done: {ok} stored of {len(jobs)}")


if __name__ == "__main__":
    main()
