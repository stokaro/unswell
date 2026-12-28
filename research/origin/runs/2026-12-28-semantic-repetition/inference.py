"""Reproduce the two local ONNX passes without network access."""

import argparse
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from corpus import (
    HERE,
    extract,
    inventory,
    nearby,
    overlap,
    prose,
    rows,
    sha,
    shortlist,
    source,
    text,
    tokens,
)


class Model:
    def __init__(self, root, kind):
        files = root / kind
        for line in (HERE / "models.sha256").read_text().splitlines():
            digest, name = line.split()
            if (
                name.startswith(kind + "/")
                and sha((root / name).read_bytes()) != digest
            ):
                raise ValueError(f"{name} changed")
        self.tok = Tokenizer.from_file(str(files / "tokenizer.json"))
        self.tok.no_padding()
        self.tok.no_truncation()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 3
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(files / "model_quantized.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )
        self.kind = kind
        if (
            kind == "nli"
            and json.loads((files / "config.json").read_bytes())["id2label"]["1"]
            != "entailment"
        ):
            raise ValueError("unexpected label order")

    def raw(self, batch):
        size = max(len(e.ids) for e in batch)
        if size > 512:
            raise ValueError("input would be truncated")

        def pad(v):
            return v + [0] * (size - len(v))

        arrays = {
            "input_ids": np.array([pad(e.ids) for e in batch], dtype=np.int64),
            "attention_mask": np.array(
                [pad(e.attention_mask) for e in batch], dtype=np.int64
            ),
            "token_type_ids": np.array(
                [pad(e.type_ids) for e in batch], dtype=np.int64
            ),
        }
        args = {i.name: arrays[i.name] for i in self.session.get_inputs()}
        result = self.session.run(None, args)[0].astype(np.float64)
        if not np.isfinite(result).all():
            raise ValueError("nonfinite model output")
        if self.kind == "embed":
            pooled = (result * arrays["attention_mask"][:, :, None]).sum(axis=1)
            return pooled / np.linalg.norm(pooled, axis=1, keepdims=True)
        weights = np.exp(result - result.max(axis=1, keepdims=True))
        return weights[:, 1] / weights.sum(axis=1)

    def predict(self, samples):
        if not samples:
            return []
        enc = self.tok.encode_batch(samples)
        # Dynamic quantization can depend on batch composition.
        indices = sorted(range(len(enc)), key=lambda i: len(enc[i].ids))
        out = [None] * len(samples)
        for start in range(0, len(indices), 16):
            ids = indices[start : start + 16]
            for i, r in zip(ids, self.raw([enc[i] for i in ids]), strict=True):
                out[i] = r
        return out


def entail(model, pairs, inputs):
    result = model.predict([q for a, b in inputs for q in [(a, b), (b, a)]])
    if len(result) != 2 * len(pairs):
        raise ValueError("incomplete scores")
    for p, f, b in zip(pairs, result[::2], result[1::2], strict=True):
        p.update(forward=round(float(f), 7), reverse=round(float(b), 7))
        p["both"] = min(p["forward"], p["reverse"])


def rank(page, raw, embed, nli):
    if page["status"] != "ok":
        return page
    strings = {}
    ids = []
    for s in page["sentences"]:
        t = prose(raw, s)
        if t and tokens(t):
            strings[s["id"]] = t
            ids.append(s["id"])
    usable = {}
    for i, a, b in zip(
        ids,
        embed.tok.encode_batch(list(strings.values())),
        nli.tok.encode_batch(list(strings.values())),
        strict=True,
    ):
        if len(a.ids) <= 256 and len(b.ids) <= 256:
            usable[i] = tokens(strings[i])
    candidates = list(nearby(raw, page["sentences"], usable))
    needed = sorted({i for a, b, _ in candidates for i in (a, b)})
    vecs = dict(zip(needed, embed.predict([strings[i] for i in needed]), strict=True))
    pairs = [
        {
            "id": page["id"],
            "a": a,
            "b": b,
            "words": round(score, 7),
            "vector": round(float(vecs[a] @ vecs[b]), 7),
        }
        for a, b, score in candidates
    ]
    pool = shortlist(pairs)
    entail(nli, pool, [(strings[p["a"]], strings[p["b"]]) for p in pool])
    return {
        **page,
        "length_excluded": len(ids) - len(usable),
        "eligible": len(usable),
        "pairs": len(pairs),
        "weak": sum(p["words"] <= 0.3 for p in pairs),
        "pool": pool,
    }


def controls(pages, root, embed, nli):
    out = []
    for c in rows("controls.tsv"):
        page = pages[int(c["page"])]
        (s,) = [s for s in page["sentences"] if s["id"] == int(c["sentence"])]
        p = text(source(root, page), s)
        opts = [c["restatement"], c["changed"]]
        a, b, d = embed.predict([p, *opts])
        pairs = [
            {
                "words": round(overlap(tokens(p), tokens(t)), 7),
                "vector": round(float(a @ v), 7),
            }
            for t, v in zip(opts, [b, d], strict=True)
        ]
        entail(nli, pairs, [(p, t) for t in opts])
        out.append(
            {
                "id": page["id"],
                "sentence": s["id"],
                "same": pairs[0],
                "changed": pairs[1],
            }
        )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--models", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    embed = Model(args.models, "embed")
    nli = Model(args.models, "nli")
    pages = []
    for r in inventory():
        p = extract(args.binary, args.root, r)
        pages.append(rank(p, source(args.root, p), embed, nli))
        print(r["id"], file=sys.stderr, flush=True)
    save(args.output, pages, controls(pages, args.root, embed, nli))


def save(directory, pages, probes):
    data = b"".join(
        (json.dumps(p, sort_keys=True, separators=(",", ":")) + "\n").encode()
        for p in pages
    )
    (directory / "pages.jsonl.gz").write_bytes(gzip.compress(data, mtime=0))
    (directory / "probes.json").write_text(
        json.dumps(probes, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
