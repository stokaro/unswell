#!/usr/bin/env python3
"""Sample README texts of PyPI projects whose last release is before November 2022.

usage: fetch_pypi.py <simple index json> <out dir> [--target N] [--limit N]

The simple index gives each project's last serial; serials below CUTOFF were
issued before late October 2022, so such a project has had no release since.
The upload time of the latest file is checked again from the project's JSON.
Kept: a Markdown description of 150 words or more with a share of English
function words of at least 0.10 (the rule of scripts/deslop/english.py).
The text goes to <out dir>/<sha256[:24]>.txt and one manifest line per kept
project to <out dir>/manifest.jsonl. Nothing of a project is executed.
"""
import argparse, concurrent.futures, hashlib, json, random, re, time, urllib.error, urllib.request
from pathlib import Path

LOW, CUTOFF = 4_000_000, 15_400_000
FUNCTION = set("the of and to a in is that it for on with as are be this by an or from at not can you will if "
               "your which have has was we when all use used".split())
WORD = re.compile(r"[A-Za-z']+")
REPO = re.compile(r"github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)")


def english(text):
    words = [w.lower() for w in WORD.findall(text)]
    return len(words) >= 150 and sum(w in FUNCTION for w in words) / len(words) >= 0.10


def fetch(name):
    request = urllib.request.Request(f"https://pypi.org/pypi/{name}/json", headers={"User-Agent": "research-client"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            time.sleep(4 * (attempt + 1))
        except Exception:  # noqa: BLE001
            time.sleep(4 * (attempt + 1))
    return None


def work(project):
    data = fetch(project["name"])
    if not data:
        return None
    info = data["info"]
    text = info.get("description") or ""
    if info.get("description_content_type", "") is None or "markdown" not in (info.get("description_content_type") or ""):
        return None
    times = sorted(f["upload_time"] for files in data["releases"].values() for f in files)
    if not times or times[-1] >= "2022-11-01" or not english(text):
        return None
    urls = " ".join([info.get("home_page") or ""] + list((info.get("project_urls") or {}).values()))
    repo = REPO.search(urls)
    return {"name": info["name"], "version": info["version"], "first_upload": times[0], "last_upload": times[-1],
            "serial": project["_last-serial"], "words": len(text.split()),
            "repository": repo.group(1).removesuffix(".git") if repo else None,
            "sha256": hashlib.sha256(text.encode()).hexdigest(), "text": text}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("index")
    parser.add_argument("out")
    parser.add_argument("--target", type=int, default=6000)
    parser.add_argument("--limit", type=int, default=90000)
    parser.add_argument("--skip", type=int, default=0)
    options = parser.parse_args()
    out = Path(options.out)
    out.mkdir(parents=True, exist_ok=True)
    projects = [p for p in json.load(open(options.index))["projects"] if LOW <= p["_last-serial"] < CUTOFF]
    random.Random(20261224).shuffle(projects)
    projects = projects[options.skip:options.skip + options.limit]
    print(f"{len(projects)} candidates", flush=True)
    kept = 0
    with (out / "manifest.jsonl").open("a") as manifest, concurrent.futures.ThreadPoolExecutor(8) as pool:
        for number, row in enumerate(pool.map(work, projects), 1):
            if row:
                text = row.pop("text")
                (out / f"{row['sha256'][:24]}.txt").write_text(text)
                manifest.write(json.dumps(row) + "\n")
                manifest.flush()
                kept += 1
            if number % 2000 == 0:
                print(f"{number} read, {kept} kept", flush=True)
            if kept >= options.target:
                break
    print(f"done: {kept} kept")


if __name__ == "__main__":
    main()
