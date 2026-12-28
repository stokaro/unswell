"""Find candidate cue spans in original UTF-8 bytes. No automatic edits."""

import re
from bisect import bisect_left

FAMILIES = ("emphasis", "image", "contrast", "summary")


def pattern(source):
    return re.compile(source, re.IGNORECASE | re.VERBOSE)


CUES = {
    "emphasis": pattern(
        rb"""
        \b(?:
            worth\s+(?:knowing|noting|remembering|repeating|mentioning|stating|calling\s+out|keeping\s+in\s+mind|highlighting) |
            (?:important|essential|crucial|useful|helpful|easy)\s+to\s+
                (?:note|remember|understand|know|see|miss|forget|keep\s+in\s+mind) |
            keep\s+in\s+mind | bear\s+in\s+mind | remember\s+that |
            (?:this|that|it|which)\s+matters | (?:that|which)\s+matter |
            the\s+(?:key|important|critical|interesting|hard|subtle|surprising|tricky|nice|useful|essential|main)\s+
                (?:point|part|detail|difference|distinction|rule|question|fact|thing|bit|takeaway|lesson|consequence)
        )\b
        """
    ),
    "image": pattern(
        rb"""
        \b(?:
            (?:broken\s+)?promise[s]? | with\s+teeth | tripwire | safety\s+net |
            (?:sharp|rough)\s+edges? | guardrails? | foot-?gun | escape\s+hatch |
            under\s+the\s+hood | heavy\s+lifting | silver\s+bullet |
            (?:black|magic)\s+box | magic | price\s+you\s+pay | pays?\s+for |
            buys?\s+you | earns?\s+its | punch\s*line | the\s+trick |
            (?:workhorse|backbone|heart|lifeblood|glue)\s+of |
            (?:double-edged\s+sword|two\s+sides\s+of|tip\s+of\s+the\s+iceberg) |
            (?:draws?|crosses?)\s+the\s+line | (?:a|the)\s+trade-?off
        )\b
        """
    ),
    "contrast": pattern(
        rb"(?:,\s+not\s+|\brather\s+than\b|\binstead\s+of\b|\bnot\s+only\b|\bbut\s+also\b|\bnot\s+just\b)"
    ),
    "summary": pattern(
        rb"""
        ^(?:
            in\s+(?:short|sum|other\s+words|essence|practice|the\s+end) |
            (?:put|more)\s+(?:simply|plainly|concretely|precisely) |
            (?:that|this)\s+(?:is|means|makes|leaves|gives|tells|explains|sounds|works) |
            (?:that|it)(?:'|\xe2\x80\x99)s\s+(?:it|all|why|the|what) |
            the\s+(?:point|difference|distinction|lesson|takeaway|idea|bottom\s+line|upshot|result|rule|catch|principle)\s+(?:is|here) |
            (?:what|all\s+that)\s+(?:matters|this\s+means|that\s+means) |
            (?:as|it)\s+(?:simple|straightforward)\s+as | so\s+(?:the|that|this) |
            (?:no|nothing)\s+\w+[,\s]+no
        )\b
        """
    ),
}

FRAME = pattern(
    rb"^(?:in\s+(?:short|sum|other\s+words|essence|the\s+end)|put\s+(?:simply|plainly))\s*,"
)
GUARD = pattern(
    rb"""
    [0-9/\x00`=\[\]<>_]|\b(?:
        if|unless|when|until|except|because|only|may|might|must|shall|should|
        could|would|cannot|never|always|without|requires?|fails?|returns?|exits?
    )\b
    """
)
LINK = pattern(rb"\b(?:is|are|was|were|means|makes|becomes|seems)\b")


def focused(t, family, end):
    if family == "emphasis":
        return True
    if family == "summary" and FRAME.search(t):
        return True
    if GUARD.search(t) or len(t.split()) > 12:
        return False
    if family == "contrast":
        return b", " in t and bool(LINK.search(t[:end]))
    return True


def locate(raw, a, b, excluded):
    # A NUL is neither a word nor whitespace. It cannot bridge a two-word cue.
    t = bytearray(raw[a:b])
    i = max(0, bisect_left(excluded, [a]) - 1)
    while i < len(excluded) and excluded[i][0] < b:
        x, y = excluded[i]
        lo, hi = max(0, x - a), min(b - a, y - a)
        if hi > lo:
            t[lo:hi] = b"\0" * (hi - lo)
        i += 1
    if not t.rstrip().endswith((b".", b"!", b"?")):
        return None
    hits = []
    for order, family in enumerate(FAMILIES):
        if m := CUES[family].search(t):
            hits.append((not focused(t, family, m.end()), order, m.start(), m.end()))
    if hits:
        other, order, start, end = min(hits)
        return {
            "family": FAMILIES[order],
            "focus": not other,
            "lo": a + start,
            "hi": a + end,
        }
