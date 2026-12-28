"""Conservative English prose approximation for the historical documentation comparison."""

import re


def sentences(s):
    s = s.lstrip("\ufeff").replace("\r\n", "\n")
    s = re.sub(r"\A---[ \t]*\n.*?\n---[ \t]*(?:\n|$)", "\n", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    fence = None
    lines = []
    for line in s.splitlines():
        stripped = line.strip()
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence:
            if m and m[1].startswith(fence):
                fence = None
            continue
        if m:
            fence = m[1]
            lines.append("")
            continue
        if (
            not stripped
            or re.match(
                r"^(?:#{1,6}\s|[>|]|:::+|(?:import|export) |<(?:/|[A-Za-z])[^>]*>$|\[\w+\]:|!?\[!|---)",
                stripped,
            )
            or stripped.count("|") >= 2
            or line.startswith(("    ", "\t"))
        ):
            lines.append("")
            continue
        if re.match(r"^(?:[-+*]|\d+[.)])\s", stripped):
            lines.append("")
            stripped = re.sub(r"^(?:[-+*]|\d+[.)])\s+", "", stripped)
        lines.append(stripped)
    for block in re.split(r"\n{2,}", "\n".join(lines)):
        t = re.sub(r"(`+)[^`]*\1", " @ ", block)
        t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
        t = re.sub(r"\[([^\]]+)\](?:\([^)]*\)|\[[^\]]*\])", r"\1", t)
        t = re.sub(r"https?://\S+|<[^>]*>|{[^}]*}", " @ ", t)
        t = re.sub(
            r"\s+", " ", t.replace("*", "").replace("_", " ").replace("’", "'")
        ).strip()
        for sentence in re.split(r"(?<=[.!?])\s+", t):
            if re.search(r"[a-zA-Z]", sentence):
                yield sentence.lower()


def words(s):
    return re.findall(r"[a-z]+(?:'[a-z]+)?", s)


def length(ss):
    return sum(len(words(s)) for s in ss)
