"""Fixed constructions and paired tests for English documentation."""

import re
from math import comb

from prose import length

PATTERNS = {
    "so": r", so\b",
    "rather": r"\brather than\b",
    "instead": r"\binstead of\b",
    "not": r", not\b",
    "longer": r"\bno longer\b",
    "what": r"\bwhich is what\b",
}
NAMES = [*PATTERNS, "template", "nearby"]


def matches(ss):
    loc = {
        key: [i for i, s in enumerate(ss) if re.search(pattern, s)]
        for key, pattern in PATTERNS.items()
    }
    old = [i for i, s in enumerate(ss) if s.startswith("previously,")]
    new = [i for i, s in enumerate(ss) if re.search(r"^starting in\b", s)]
    loc["template"] = sorted(old + new) if old and new else []
    alt = [(i, k) for k in ("rather", "instead", "not") for i in loc[k]]
    loc["nearby"] = sorted(
        {i for i, k in alt for j, h in alt if h != k and 1 <= abs(i - j) <= 2}
    )
    return loc


def measure(ss):
    loc = matches(ss)
    return dict(
        words=length(ss),
        **{k: len(v) if k in PATTERNS else int(bool(v)) for k, v in loc.items()},
    )


def rate(r, k):
    return int(r[k]) * (1000 / int(r["words"]) if k in PATTERNS else 1)


def sign_test(diffs):
    wins = sum(d > 1e-10 for d in diffs)
    losses = sum(d < -1e-10 for d in diffs)
    n = wins + losses
    p = sum(comb(n, k) for k in range(wins, n + 1)) / 2**n
    return wins, len(diffs) - n, losses, p


def holm(values):
    out = {}
    bound = 0.0
    for i, k in enumerate(sorted(values, key=values.get)):
        bound = max(bound, min(1.0, values[k] * (len(values) - i)))
        out[k] = bound
    return out
