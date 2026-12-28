"""Research screens over original byte ranges from Unswell. Never edit the input."""

import re
from collections import Counter

LINK = re.compile(
    rb"\b(?:because|therefore|hence|consequently|in other words|that is why|which means|this means|so that)\b|,\s+so\b",
    re.IGNORECASE,
)
STOP = set(
    b"""about after again against also always another anyone around available back before being between both called cannot could does each either even every file files first from have into instead itself just later more must need only other over rather same should some such than that their them then there these they this those through under used users using very what when where which while will with without would your""".split()
)


def content(t):
    return set(re.findall(rb"\b[a-z]{4,}\b", t.lower())) - STOP


def classify(raw, ss, excluded, groups):
    clean = bytearray(raw)
    for a, b in excluded:
        clean[a:b] = b"@" * (b - a)
    marks = []
    for n, events in groups:
        for i, m in enumerate(events):
            start, end, idx = m["start"], m["end"], m["sentence"]
            before = clean[m["lo"] : start]
            rhs = re.split(rb"[,;:.!?]|\xe2\x80\x94", clean[end : m["hi"]], 1)[0]
            prev = ss.get(idx - 1)
            context = b""
            if prev:
                gap = clean[prev["end"] : m["lo"]]
                if not gap.strip() and gap.count(b"\n") < 2 and len(gap) < 12:
                    context = clean[prev["start"] : prev["end"]]
            near = any(
                x["block"] == m["block"]
                and idx - x["sentence"] in (0, 1)
                and x["end"] <= start
                for x in events[:i]
            )
            link = bool(LINK.search(before))
            # The two sides of one comparison often share nouns.
            # Only take overlap from a preceding sentence.
            overlap = len(content(context) & content(rhs))
            guarded = bool(
                re.search(
                    rb"[@0-9]|\b(?:if|unless|except|until|when|only|must|never|cannot|should|required|failed|fails|error|errors)\b",
                    rhs,
                    re.IGNORECASE,
                )
            )
            focus = (overlap >= 2 or (near and link)) and not guarded
            marks.append(
                dict(
                    line=raw.count(b"\n", 0, start) + 1,
                    **m,
                    normal=n > 1,
                    near=near,
                    link=link,
                    overlap=overlap,
                    guarded=guarded,
                    focus=focus,
                )
            )
    return marks


def selected(m):
    return {
        "all": True,
        "normal": m["normal"],
        "near": m["near"],
        "link": m["link"],
        "echo": m["overlap"] >= 2,
        "focus": m["focus"],
    }


def counts(page):
    return Counter(k for m in page["marks"] for k, v in selected(m).items() if v)
