#!/usr/bin/env python3
"""Calibrate the frozen network, and measure it once on the test sets.

usage: evaluate.py <corpus pickle> <model pt> calibrate <out json>
       evaluate.py <corpus pickle> <model pt> test <calibration json> <out json>
"""
import json, sys
import numpy as np, torch
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import auc, load, pair_counts, usable, wilson
from encode_ids import N_SPECIAL, N_TAGS, sequence
from model import Reader
from train import score

corpus = load(sys.argv[1]); saved = torch.load(sys.argv[2], weights_only=True); torch.set_num_threads(3)
cfg, D, R = saved["config"], corpus["docs"], corpus["rows"]
ranked = {t: i for i, t in enumerate(saved["ranked"])}
model = Reader(N_SPECIAL + cfg["vocabulary"], N_TAGS + 1, dim=cfg["dim"], filters=cfg["filters"], kernels=tuple(int(k) for k in cfg["kernels"].split(",")))
model.load_state_dict(saved["state"])


def logits(docs):
    items = [sequence(D[d], cfg["vocabulary"], ranked, True, bool(cfg["structure"]), bool(cfg["drop_cells"]), 20000) for d in docs]
    blank = [len(i[0]) == 0 for i in items]
    out = score(model, [i if len(i[0]) else tuple(np.ones(1, np.int64) for _ in range(4)) for i in items])[0]
    return np.where(blank, -99.0, out)


pick = lambda **want: [d for d, r in R.items() if all(r.get(k) == v for k, v in want.items())]
if sys.argv[3] == "calibrate":
    docs = [d for d in pick(set="newcontrol", role="calibration") if usable(corpus, d)]
    z = logits(docs); high, elevated = np.quantile(z, 0.985), np.quantile(z, 0.90)
    slope = (np.log(0.695 / 0.305) - np.log(0.395 / 0.605)) / (high - elevated)
    json.dump({"pages": len(docs), "slope": float(slope), "bias": float(np.log(0.695 / 0.305) - slope * high)}, open(sys.argv[4], "w"))
    print(open(sys.argv[4]).read()); sys.exit()

cal = json.load(open(sys.argv[4])); rows = {}
reading = lambda docs: np.floor(100 / (1 + np.exp(-(cal["bias"] + cal["slope"] * logits(docs)))) + 0.5).astype(int)
shipped = lambda docs: np.asarray([D[d]["index"] for d in docs])
result, rng = {}, np.random.default_rng(17)


def keep(docs, w):
    for d, v in zip(docs, w):
        rows[d] = {"wording": int(v), "marks": D[d]["marks"], "rhythm": D[d]["rhythm"], "index": D[d]["index"], "words": D[d]["words"]}


def matched(name, groups):
    """Responses against their own sources: AUC of each score, wins, and a bootstrap over sources of the AUC difference."""
    a, b = [p[0] for p in groups], [p[1] for p in groups]
    wa, wb, ia, ib = reading(a), reading(b), shipped(a), shipped(b); keep(a, wa); keep(b, wb)
    source = np.asarray([R[x]["task"] for x in b]); names = sorted(set(source)); diff = []
    at = {n: np.flatnonzero(source == n) for n in names}
    for _ in range(2000):
        idx = np.concatenate([at[names[i]] for i in rng.integers(0, len(names), len(names))])
        diff.append(auc(wa[idx], wb[idx]) - auc(ia[idx], ib[idx]))
    result[name] = {"n": len(a), "sources": len(names), "wording_auc": auc(wa, wb), "index_auc": auc(ia, ib), "wording_wins": float((wa > wb).mean()),
                    "index_wins": float((ia > ib).mean()), "difference_95": [float(x) for x in np.quantile(diff, [0.025, 0.975])]}


def pairs_of(setname, **want):
    src = {r["task"]: d for d, r in R.items() if r["set"] == setname and r["kind"] == "source"}
    return [(d, src[R[d]["task"]]) for d in pick(set=setname, kind="response", role="test", **want)
            if D[d]["words"] >= 150 and D[src[R[d]["task"]]]["words"] >= 150]


for v in ("plain", "guided"):
    matched(f"blog/{v}", pairs_of("mirror", variant=v))
for f in ("haiku", "luna", "qwen"):
    for o in ("generate", "polish"):
        matched(f"documents/{f}/{o}", pairs_of("longprose", family=f, operation=o))
sides = {}
for d in pick(set="deslop", heldout=True):
    sides.setdefault(R[d]["pair"], {})[R[d]["side"]] = d
sides = [s for s in sides.values() if len(s) == 2]
b, a = [s["before"] for s in sides], [s["after"] for s in sides]
wb, wa = reading(b), reading(a); keep(b, wb); keep(a, wa)
readme = pick(set="readme"); wr = reading(readme); keep(readme, wr)
for name, x, y, r in (("wording", wb, wa, wr), ("index", shipped(b), shipped(a), shipped(readme)),
                      ("combined", np.maximum(wb, shipped(b)), np.maximum(wa, shipped(a)), np.maximum(wr, shipped(readme)))):
    lo, hi, same = pair_counts(x, y)
    result[f"cleanup/{name}"] = {"pairs": len(sides), "auc": auc(x, r), "lower": lo, "higher": hi, "same": same, "share": lo / max(1, lo + hi), "share_95": list(wilson(lo, lo + hi))}
for name, docs in (("readme", readme), ("documents", pick(set="newcontrol", role="test")), ("blog", pick(set="blog", role="test")), ("style-guide", pick(set="styleguide"))):
    docs = [d for d in docs if D[d]["words"] >= 150]; w = reading(docs); keep(docs, w); c = np.maximum(w, shipped(docs))
    result[f"human/{name}"] = {"pages": len(docs), "index_high": int((shipped(docs) >= 70).sum()), "wording_high": int((w >= 70).sum()), "combined_high": int((c >= 70).sum()),
                               "combined_share": float((c >= 70).mean()), "wording_elevated": int((w >= 40).sum())}
for name in ("blog/plain", "blog/guided"):
    docs = [p[0] for p in pairs_of("mirror", variant=name.split("/")[1])]; w = np.asarray([rows[d]["wording"] for d in docs]); i = shipped(docs)
    result[f"levels/{name}"] = {"pages": len(docs), "index_high": int((i >= 70).sum()), "combined_high": int((np.maximum(w, i) >= 70).sum()), "combined_above_low": int((np.maximum(w, i) >= 40).sum())}
json.dump({"result": result, "calibration": cal, "rows": rows}, open(sys.argv[5], "w"))
for k, v in result.items():
    print(k, json.dumps({x: (round(y, 3) if isinstance(y, float) else [round(q, 3) for q in y] if isinstance(y, list) else y) for x, y in v.items()}))
