#!/usr/bin/env python3
"""Fit the wording network with topic-controlled pairs and measure it on held-back repositories.

usage: fit.py <corpus pickle> <out json> [--key value ...]

Losses, each with its own weight: `klass`, page before a cleanup against old
human page (topic and age differ, so it can be won without style); `pair`,
page before a cleanup against the same page after it; `mirror`, a page that a
model wrote or polished against the human page with the same facts.
"""
import json, sys, time
import numpy as np, torch
from torch import nn
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import auc, fold_of, load, pair_counts, training_sets
from encode_ids import N_SPECIAL, N_TAGS, sequence
from model import Reader
from train import localization, pad, score, window

DEFAULTS = dict(vocabulary=2000, klass=1.0, pair=1.0, mirror=1.0, short=1.0, dim=32, filters=48, kernels="1,3,5", dropout=0.25,
                steps=700, lr=3e-3, decay=1e-3, crop=384, batch=12, folds=5, only_folds="0", seed=1, threads=2, holdout_model="",
                structure=0, drop_cells=1, save="", pair_crop=384)


def mirror_pairs(corpus):
    """(response, source) of every group whose source is a human text; page-size and short groups apart."""
    out = {"mirror": [], "short": []}
    source = {(r["set"], r["task"]): d for d, r in corpus["rows"].items() if r["set"] in out and r["kind"] == "source"}
    for doc, row in corpus["rows"].items():
        if row["set"] in out and row["kind"] == "response" and row["role"] == "train" and (row["set"], row["task"]) in source:
            out[row["set"]].append((doc, source[(row["set"], row["task"])]))
    return out


def main():
    config = dict(DEFAULTS)
    for name, value in zip(sys.argv[3::2], sys.argv[4::2]):
        config[name.lstrip("-")] = type(DEFAULTS[name.lstrip("-")])(value)
    torch.set_num_threads(config["threads"])
    corpus = load(sys.argv[1])
    ranked = {token: index for index, token in enumerate(corpus["ranked"])}
    positives, humans, pairs = training_sets(corpus)
    mirrors = mirror_pairs(corpus)
    started, cache = time.time(), {}

    def seq(doc):
        if doc not in cache:
            cache[doc] = sequence(corpus["docs"][doc], config["vocabulary"], ranked, True, bool(config["structure"]), bool(config["drop_cells"]), 3000)
        return cache[doc]

    ok = lambda doc, least=50: len(seq(doc)[0]) >= least
    positives, humans = [d for d in positives if ok(d)], [d for d in humans if ok(d)]
    pairs = [(s["before"], s["after"]) for s in pairs.values() if ok(s["before"]) and ok(s["after"])]
    mirrors = {k: [(a, b) for a, b in v if ok(a, 15) and ok(b, 15)] for k, v in mirrors.items()}
    fold = lambda doc: fold_of(corpus["rows"][doc]["repository"], config["folds"])
    report = {"config": config, "folds": []}
    for held in ([int(f) for f in config["only_folds"].split(",")] if config["only_folds"] else [-1]):
        torch.manual_seed(config["seed"]); rng = np.random.default_rng(config["seed"])
        inside = lambda doc: fold(doc) != held
        tr = {"pos": [d for d in positives if inside(d)], "neg": [d for d in humans if inside(d)], "pair": [p for p in pairs if inside(p[0])]}
        for k, v in mirrors.items():
            tr[k] = [p for p in v if inside(p[1]) and corpus["rows"][p[0]].get("model") != config["holdout_model"]]
        model = Reader(N_SPECIAL + config["vocabulary"], N_TAGS + 1, dim=config["dim"], filters=config["filters"],
                       kernels=tuple(int(k) for k in config["kernels"].split(",")), dropout=config["dropout"])
        opt = torch.optim.AdamW(model.parameters(), lr=config["lr"], weight_decay=config["decay"])
        plan = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=config["lr"], total_steps=config["steps"], pct_start=0.15)
        bce, model_steps = nn.BCEWithLogitsLoss(), config["steps"]
        take = lambda items, n: [items[i] for i in rng.integers(0, len(items), n)]
        for step in range(model_steps):
            model.train(); loss = torch.zeros(())
            if config["klass"]:
                items = [seq(d) for d in take(tr["pos"], config["batch"]) + take(tr["neg"], config["batch"])]
                _, page = model(*pad(items, config["crop"], rng))
                loss = loss + config["klass"] * bce(page, torch.cat([torch.ones(config["batch"]), torch.zeros(config["batch"])]))
            for name in ("pair", "mirror", "short"):
                if config[name] and tr[name]:
                    chosen, at = take(tr[name], config["batch"]), rng.random(config["batch"])
                    size = config["pair_crop"] if name == "pair" else config["crop"]
                    _, high = model(*pad([window(seq(a), f, size) for (a, _), f in zip(chosen, at)]))
                    _, low = model(*pad([window(seq(b), f, size) for (_, b), f in zip(chosen, at)]))
                    loss = loss + config[name] * nn.functional.softplus(-(high - low)).mean()
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 2.0); opt.step(); plan.step()
        if held < 0:
            break
        s = lambda docs: score(model, [seq(d) for d in docs])[0]
        te_pos, te_neg = [d for d in positives if not inside(d)], [d for d in humans if not inside(d)]
        te_pair = [p for p in pairs if not inside(p[0])]
        before, evidence = score(model, [seq(a) for a, _ in te_pair]); after = s([b for _, b in te_pair])
        lower, higher, same = pair_counts(before, after)
        row = {"fold": held, "class_auc": auc(s(te_pos), s(te_neg)), "pair_lower": lower, "pair_higher": higher, "pair": lower / max(1, lower + higher)}
        row["localization"], row["localized"] = localization(evidence, [seq(a) for a, _ in te_pair], [a for a, _ in te_pair], corpus)
        for name in ("mirror", "short"):
            held_out = [p for p in mirrors[name] if not inside(p[1])]
            if held_out:
                a, b = s([p[0] for p in held_out]), s([p[1] for p in held_out])
                kinds = np.asarray([corpus["rows"][p[0]].get("variant") or corpus["rows"][p[0]].get("operation") for p in held_out])
                row[name] = {k: {"n": int((kinds == k).sum()), "wins": float((a > b)[kinds == k].mean()), "auc": auc(a[kinds == k], b[kinds == k])} for k in sorted(set(kinds))}
        report["folds"].append(row)
        print(f"fold {held} class {row['class_auc']:.3f} pair {row['pair']:.3f} ({lower}/{lower + higher}) loc {row['localization']:.3f} "
              + " ".join(f"{n}:{k} {v['auc']:.3f}/{v['wins']:.2f}(n{v['n']})" for n in ("mirror", "short") for k, v in row.get(n, {}).items())
              + f" {time.time() - started:.0f}s", flush=True)
    if config["save"]:
        torch.save({"state": model.state_dict(), "config": config, "ranked": corpus["ranked"][:config["vocabulary"]], "tags": corpus["tags"]}, config["save"])
    json.dump(report, open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__":
    main()
