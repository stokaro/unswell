"""Turn a private GitHub cache into a text-free record using the stock CLI."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from collect import AGENT, disclosure_windows, windows

GROUPS = ("2021", "2026", "agent")


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def actor(account):
    if not account:
        return "missing"
    login = account["login"].lower()
    if account["__typename"] == "Bot" and login == AGENT:
        return "agent"
    if account["__typename"] != "User" or re.search(
        r"bot$|^bot-|[-_]bot[-_]|automation|^csigs$|^dotnet-maestro", login
    ):
        return "other"
    return "user"


def group(row):
    if row["author"] not in ("user", "agent"):
        return "other_author"
    if row["edited"] or row["editor"] != "missing":
        if row["editor"] != row["author"]:
            return "other_editor"
    if row["created"] < "2022":
        if row["merged"] >= "2022" or (row["edited"] or "") >= "2022":
            return "late"
        return "2021" if row["author"] == "user" else "other_author"
    return "agent" if row["author"] == "agent" else "2026"


def sources(directory):
    unique = {}
    for key, term, pages in [*windows(), *disclosure_windows()]:
        data = json.loads((directory / (key + ".json")).read_text())
        if data["query"] != term or len(data["nodes"]) > 100 * pages:
            raise ValueError(key)
        for node in data["nodes"]:
            repo = node["repository"]["nameWithOwner"]
            number = node["number"]
            body = node["body"]
            row = dict(repo=repo, number=number, created=node["createdAt"], merged=node["mergedAt"],
                       edited=node["lastEditedAt"], author=actor(node["author"]),
                       editor=actor(node["editor"]), body_sha256=digest(body))
            if not term.startswith(f"repo:{repo} ") or not row["merged"]:
                raise ValueError((key, number))
            identity = (repo, number)
            if identity in unique:
                previous, _ = unique[identity]
                if previous != {**row, "samples": previous["samples"]}:
                    raise ValueError(f"PR changed during collection: {identity}")
                previous["samples"].append(key)
            else:
                unique[identity] = ({**row, "samples": [key]}, body)
    return list(unique.values())


# Truncate before the prompt, tips, task suffix or generated release notes.
FOOTER = re.compile(
    r"<!--\s*(?:START COPILOT (?:ORIGINAL PROMPT|CODING AGENT)|"
    r"(?:start of )?auto-generated comment: release notes by coderabbit\.ai)|"
    r"^#{1,6}\s+Summary by CodeRabbit\s*$|<summary>Original prompt</summary>",
    re.I | re.M,
)
CHECKBOX = re.compile(r"^\s*[-+*]\s+\[[ xX]\]")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


DISCLOSURE = re.compile(
    r"\s*>?\s*This (?:(?:PR|pull request) )?description was (?:AI-)?generated "
    r"(?P<mode>by|with) (?:(?:the (?:assistance|help) of|assistance from) )?"
    r"(?:AI assistance \()?(?:GitHub |AI/)?Copilot(?: CLI)?\)?(?: assistance)?\.?\s*",
    re.I,
)


def lines(body):
    """Yield (line, eligible for template removal), retaining fenced blocks."""
    fence, hidden = None, False
    for line in body.splitlines():
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
            yield line, False
            continue
        if hidden:
            _, end, line = line.partition("-->")
            if not end:
                continue
            hidden = False
        opening = FENCE.match(line)
        if opening:
            fence = opening[1]
            yield line, False
            continue
        if FOOTER.search(line):
            break
        line = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in line:
            line = line.partition("<!--")[0]
            hidden = True
        if not CHECKBOX.match(line):
            yield line, bool(re.search("[a-zA-Z]", line))


def primary(row):
    return any(not key.endswith("-disclosure") for key in row["samples"])


def prepare(records):
    """Compute line frequencies once per eligible PR in the primary sample."""
    counts = defaultdict(Counter)
    texts = {}
    for row, body in records:
        if group(row) in GROUPS and primary(row):
            counts[row["repo"]].update({s.strip() for s, eligible in lines(body) if eligible})
    for row, body in records:
        if group(row) not in GROUPS:
            continue
        freq = counts[row["repo"]]
        clean, disclosures = [], set()
        for line, eligible in lines(body):
            match = eligible and DISCLOSURE.fullmatch(line)
            if match:
                disclosures.add(match["mode"].lower())
            elif not eligible or freq[line.strip()] < 10:
                clean.append(line)
            else:
                clean.append("")
        if len(disclosures) > 1:
            raise ValueError(f"Conflicting disclosures in {row['repo']}#{row['number']}")
        row["disclosure"] = next(iter(disclosures), None)
        text = "\n".join(clean).strip("\n")
        row["clean_sha256"] = digest(text)
        texts[row["body_sha256"]] = body
        texts[row["clean_sha256"]] = text
    return texts


def score(binary, texts):
    results = {}
    keys = sorted(texts)
    for start in range(0, len(keys), 100):
        batch = keys[start:start + 100]
        with tempfile.TemporaryDirectory() as work:
            for key in batch:
                (Path(work) / (key + ".md")).write_bytes(texts[key].encode())
            args = [binary, "check", "--project-root", ".", "--no-gate", "--allow-empty",
                    "--timeout", "2m", "--report", "json:-", "."]
            report = json.loads(subprocess.check_output(args, cwd=work))
        docs = report["documents"]
        if report["status"] != "complete" or sorted(d["source_hash"] for d in docs) != batch:
            raise ValueError(f"Incomplete measurement at batch {start}")
        findings = Counter(f["primary"]["path"] for f in report["findings"] if not f["suppressed"])
        for doc in docs:
            ai = doc["ai_sounding"]
            result = dict(words=ai["prose_words"], findings=findings[doc["name"]])
            if ai["status"] == "available":
                result.update(index=ai["index"], **ai["readings"])
            elif ai["status"] != "too_short":
                raise ValueError(ai["status"])
            results[doc["source_hash"]] = result
    return results


def measure(directory, binary, output):
    records = sources(directory)
    scores = score(binary.resolve(), prepare(records))
    with gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0) as writer:
        for row, _ in records:
            if "clean_sha256" in row:
                row["raw"] = scores[row["body_sha256"]]
                row["clean"] = scores[row["clean_sha256"]]
            writer.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())


if __name__ == "__main__":
    measure(Path(sys.argv[1]), Path(sys.argv[2]), sys.stdout.buffer)
