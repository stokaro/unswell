#!/usr/bin/env python3
"""Fit the wording reading on the training side and measure it on held-back folds of repositories.

usage: train.py <corpus pickle> <out json> [--key value ...]

The loss is the one of the shipped index (scripts/index/index_fit.py): the
logistic loss of the class, page before a cleanup commit or generated page
against human page, plus `pair` times the logistic loss of a pair, in which
the page before a commit should read higher than the page after it.
"""
import json, sys, time
import numpy as np
import torch
from torch import nn

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import auc, fold_of, load, pair_counts, training_sets
from encode_ids import N_SPECIAL, N_TAGS, sequence
from model import Reader

DEFAULTS = dict(vocabulary=8000, neutral=1, structure=1, drop_cells=0, dim=64, filters=96, kernels="1,2,3,5", hidden=0,
                dropout=0.25, pool="mean", pair=3.0, epochs=14, lr=2e-3, decay=1e-4, crop=512, max_tokens=3000, batch=16,
                pairs_per_step=8, pair_crop=700, folds=5, only_folds="", seed=1, threads=3, sentence=0.0, extra="", every=2)


def options():
    config = dict(DEFAULTS)
    arguments = sys.argv[3:]
    for name, value in zip(arguments[::2], arguments[1::2]):
        name = name.lstrip("-")
        config[name] = type(DEFAULTS[name])(value) if not isinstance(DEFAULTS[name], str) else value
    return config


def pad(sequences, crop=None, rng=None):
    """Stack id sequences into padded tensors, with a random window of `crop` tokens when asked."""
    cut = []
    for words, tags, caps, owner in sequences:
        if crop and len(words) > crop:
            start = int(rng.integers(0, len(words) - crop + 1))
            words, tags, caps, owner = words[start:start + crop], tags[start:start + crop], caps[start:start + crop], owner[start:start + crop]
        cut.append((words, tags, caps, owner))
    length = max(len(item[0]) for item in cut)
    out = [np.zeros((len(cut), length), np.int64) for _ in range(3)]
    for row, item in enumerate(cut):
        for channel in range(3):
            out[channel][row, :len(item[channel])] = item[channel]
    return [torch.from_numpy(array) for array in out]


def window(item, fraction, size):
    """The window of `size` tokens that starts at `fraction` of the page."""
    length = len(item[0])
    if length <= size:
        return item
    start = int(fraction * (length - size))
    return tuple(channel[start:start + size] for channel in item)


def score(model, sequences, batch=24):
    """Page logits, and per page the per-position evidence."""
    model.eval()
    logits, evidence = [], []
    order = np.argsort([len(item[0]) for item in sequences])
    with torch.no_grad():
        for start in range(0, len(order), batch):
            chunk = [sequences[i] for i in order[start:start + batch]]
            z, page = model(*pad(chunk))
            for row, item in enumerate(chunk):
                logits.append(float(page[row]))
                evidence.append(z[row, :len(item[0])].numpy().copy())
    back = np.argsort(order)
    return np.asarray(logits)[back], [evidence[i] for i in back]


def localization(evidence, sequences, docs, corpus):
    """Per page before a commit: does the evidence of a sentence that the commit changed exceed that of a kept one?"""
    values = []
    for z, item, doc in zip(evidence, sequences, docs):
        kept = corpus["docs"][doc].get("s_kept")
        if kept is None:
            continue
        owner = item[3]
        sums, counts = np.zeros(len(kept)), np.zeros(len(kept))
        inside = owner >= 0
        np.add.at(sums, owner[inside], z[inside])
        np.add.at(counts, owner[inside], 1)
        seen = counts >= 4
        mean = sums[seen] / counts[seen]
        changed, same = mean[~kept[seen]], mean[kept[seen]]
        if len(changed) >= 2 and len(same) >= 2:
            values.append(auc(changed, same))
    return float(np.mean(values)) if values else float("nan"), len(values)


def main():
    config = options()
    torch.set_num_threads(config["threads"])
    torch.manual_seed(config["seed"])
    rng = np.random.default_rng(config["seed"])
    corpus = load(sys.argv[1])
    positives, humans, pairs = training_sets(corpus)
    extra = [name for name in config["extra"].split(",") if name]
    ranked_index = {token: index for index, token in enumerate(corpus["ranked"])}
    kernels = tuple(int(k) for k in config["kernels"].split(","))

    def seq(doc):
        return sequence(corpus["docs"][doc], config["vocabulary"], ranked_index, bool(config["neutral"]), bool(config["structure"]),
                        bool(config["drop_cells"]), config["max_tokens"])

    started = time.time()
    needed = set(positives) | set(humans) | {doc for sides in pairs.values() for doc in sides.values()}
    cache = {doc: seq(doc) for doc in needed}
    cache = {doc: item for doc, item in cache.items() if len(item[0]) >= 50}
    positives = [d for d in positives if d in cache]
    humans = [d for d in humans if d in cache]
    pairs = {p: s for p, s in pairs.items() if s["before"] in cache and s["after"] in cache}
    print(f"sequences of {len(cache)} pages in {time.time() - started:.0f}s; {len(positives)} positives, {len(humans)} human pages, "
          f"{len(pairs)} pairs", flush=True)
    fold = {doc: fold_of(corpus["rows"][doc]["repository"], config["folds"]) for doc in cache}
    chosen = [int(f) for f in config["only_folds"].split(",") if f != ""] or list(range(config["folds"]))
    results = {"config": config, "folds": []}
    for held in chosen:
        train_pos = [d for d in positives if fold[d] != held]
        train_neg = [d for d in humans if fold[d] != held]
        train_pairs = [s for s in pairs.values() if fold[s["before"]] != held]
        test_pos = [d for d in positives if fold[d] == held]
        test_neg = [d for d in humans if fold[d] == held]
        test_pairs = [s for s in pairs.values() if fold[s["before"]] == held]
        model = Reader(N_SPECIAL + config["vocabulary"], N_TAGS + 1, dim=config["dim"], filters=config["filters"], kernels=kernels,
                       hidden=config["hidden"], dropout=config["dropout"], pool=config["pool"])
        optimizer = torch.optim.AdamW(model.parameters(), lr=config["lr"], weight_decay=config["decay"])
        steps = (len(train_pos) + len(train_neg)) // (2 * config["batch"])
        schedule = torch.optim.lr_scheduler.OneCycleLR(optimizer, max_lr=config["lr"], total_steps=steps * config["epochs"], pct_start=0.15)
        bce = nn.BCEWithLogitsLoss()
        history = []
        for epoch in range(config["epochs"]):
            model.train()
            total = 0.0
            for _ in range(steps):
                batch_pos = [cache[train_pos[i]] for i in rng.integers(0, len(train_pos), config["batch"])]
                batch_neg = [cache[train_neg[i]] for i in rng.integers(0, len(train_neg), config["batch"])]
                _, page = model(*pad(batch_pos + batch_neg, config["crop"], rng))
                target = torch.cat([torch.ones(len(batch_pos)), torch.zeros(len(batch_neg))])
                loss = bce(page, target)
                if config["pair"] > 0 and train_pairs:
                    picked = [train_pairs[i] for i in rng.integers(0, len(train_pairs), config["pairs_per_step"])]
                    fractions = rng.random(len(picked))
                    _, before = model(*pad([window(cache[s["before"]], f, config["pair_crop"]) for s, f in zip(picked, fractions)]))
                    _, after = model(*pad([window(cache[s["after"]], f, config["pair_crop"]) for s, f in zip(picked, fractions)]))
                    loss = loss + config["pair"] * nn.functional.softplus(-(before - after)).mean()
                optimizer.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 2.0)
                optimizer.step()
                schedule.step()
                total += loss.item()
            if epoch % config["every"] == config["every"] - 1 or epoch == config["epochs"] - 1:
                pos_logit, _ = score(model, [cache[d] for d in test_pos])
                neg_logit, _ = score(model, [cache[d] for d in test_neg])
                before, evidence = score(model, [cache[s["before"]] for s in test_pairs])
                after, _ = score(model, [cache[s["after"]] for s in test_pairs])
                lower, higher, same = pair_counts(before, after)
                local, pages = localization(evidence, [cache[s["before"]] for s in test_pairs], [s["before"] for s in test_pairs], corpus)
                deslop = np.asarray([corpus["rows"][d]["set"] == "deslop" for d in test_pos])
                row = {"epoch": epoch + 1, "loss": total / steps, "auc": auc(pos_logit, neg_logit),
                       "auc_deslop": auc(pos_logit[deslop], neg_logit), "pair": lower / max(1, lower + higher),
                       "pair_all": lower / max(1, len(test_pairs)), "pairs": len(test_pairs), "localization": local,
                       "localized_pages": pages}
                history.append(row)
                print(f"fold {held} epoch {epoch + 1:2d} loss {row['loss']:.3f} auc {row['auc']:.3f}/{row['auc_deslop']:.3f} pair {row['pair']:.3f} "
                      f"({lower}/{len(test_pairs)}) loc {local:.3f} ({pages}) {time.time() - started:.0f}s", flush=True)
        results["folds"].append({"fold": held, "history": history, "positives": len(test_pos), "humans": len(test_neg)})
    final = [f["history"][-1] for f in results["folds"]]
    results["summary"] = {k: float(np.mean([row[k] for row in final])) for k in ("auc", "auc_deslop", "pair", "pair_all", "localization")}
    print("summary", json.dumps(results["summary"]), flush=True)
    with open(sys.argv[2], "w") as handle:
        json.dump(results, handle, indent=1)


if __name__ == "__main__":
    main()
