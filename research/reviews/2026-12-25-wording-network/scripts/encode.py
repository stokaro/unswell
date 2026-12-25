#!/usr/bin/env python3
"""Encode prepared pages into arrays for training and evaluation.

usage: encode.py <manifest jsonl> <out pickle> <prep jsonl>...

Pass 1 ranks lower-cased tokens by the number of human training pages (PyPI
README files and historical technical documents, all dated before November
2022) that hold them. Pass 2 writes, for every page of the manifest, its
tokens as ranks in that list, with part-of-speech tags, capitalization, the
sentence and block of each token, and the readings of the shipped index.
A pair of pages before and after a commit also gets, per sentence, whether
the commit kept it. No text is written.
"""
import collections, difflib, json, pickle, re, sys
import numpy as np

MANIFEST, OUT, PREPS = sys.argv[1], sys.argv[2], sys.argv[3:]
NUMBER = re.compile(r"^[+\-~≈<>=]*\$?\d[\d.,:/x×%kKmMbBsS+\-]*$")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D\u2190-\u21FF\u2300-\u23FF\u25A0-\u25FF]")
TAGS = ["NN", "NNP", "DT", "JJ", "IN", "NNS", ",", ".", "VBZ", "CC", "RB", "VB", "CD", ":", "VBN", "PRP", "VBP", ")", "(", "VBG",
        "TO", "VBD", "PRP$", "MD", "WRB", "POS", "WDT", "FW", "WP", "JJR", "RP", "JJS", "$", "-", "EX", "RBR", "UH", "NNPS",
        "-NONE-", "SYM", "WP$", "PDT", "''", "RBS", "#", "LS", "``"]
TAG_ID = {tag: index + 1 for index, tag in enumerate(TAGS)}  # 0 is an unknown tag.
KINDS = {"paragraph": 0, "heading": 1, "list-item": 2, "table-cell": 3}
FUNCTION = set("the of and to a in is that it for on with as are be this by an or from at not can you will if "
               "your which have has was we when all use used".split())
CODE, NUM, PICT, UNSEEN = -1, -2, -3, -4
MARK_DASH, MARK_ARROW, MARK_PICT = 1, 2, 3


def lower(text):
    return text.lower()


def special(text, protected):
    if protected:
        return CODE
    if NUMBER.match(text):
        return NUM
    if EMOJI.search(text):
        return PICT
    return None


def cap_of(text):
    if not text[:1].isalpha():
        return 0
    if text.islower():
        return 0
    if len(text) > 1 and text.isupper():
        return 2
    if text[0].isupper() and text[1:].islower():
        return 1
    return 3


def mark_of(text):
    if "—" in text:
        return MARK_DASH
    if "→" in text or "⇒" in text:
        return MARK_ARROW
    if EMOJI.search(text):
        return MARK_PICT
    return 0


def stream():
    for path in PREPS:
        with open(path) as handle:
            for line in handle:
                yield json.loads(line)


manifest = [json.loads(line) for line in open(MANIFEST)]
by_key = collections.defaultdict(list)
for row in manifest:
    by_key[row["key"]].append(row)
human_train = {row["key"] for row in manifest if row["role"] == "train" and row["set"] in ("pypi", "hist")}

# Pass 1: document frequency over human training pages.
frequency, pages = collections.Counter(), 0
for page in stream():
    if page["key"] not in human_train or page.get("error"):
        continue
    pages += 1
    seen = set()
    for block in page.get("blocks", []):
        for sentence in block.get("s", []):
            for text, _, _, protected in sentence["k"]:
                if special(text, protected == "1") is None:
                    seen.add(lower(text))
    frequency.update(seen)
ranked = [token for token, count in frequency.most_common() if count >= 3]
rank = {token: index for index, token in enumerate(ranked)}
print(f"{pages} human training pages, {len(frequency)} token types, {len(ranked)} in at least three pages", flush=True)


def encode(page):
    tok, pos, cap, mark, sent, blk = [], [], [], [], [], []
    s_block, s_words, s_span, s_text = [], [], [], []
    b_kind, b_gap, b_depth = [], [], []
    gap, function, words, para_lengths, plain = 0, 0, 0, [], 0
    for block in page.get("blocks", []):
        if block.get("x") or not block.get("s"):
            gap += 1 if block.get("x") else 0
            continue
        index = len(b_kind)
        b_kind.append(KINDS.get(block["kind"], 0))
        b_gap.append(min(gap, 1))
        b_depth.append(block.get("ld", 0))
        gap = 0
        for sentence in block["s"]:
            number = len(s_block)
            s_block.append(index)
            s_words.append(sentence["w"])
            s_span.append((sentence["a"], sentence["b"]))
            s_text.append(" ".join(lower(t[0]) for t in sentence["k"] if t[3] != "1"))
            if block["kind"] == "paragraph" and sentence["w"] > 0:
                para_lengths.append(sentence["w"])
                plain += 5 <= sentence["w"] <= 20 and not any(c in sentence["t"] for c in "?!();:—")
            for text, tag, word, protected in sentence["k"]:
                code = special(text, protected == "1")
                if code is None:
                    code = rank.get(lower(text), UNSEEN)
                    if word == "1":
                        words += 1
                        function += lower(text) in FUNCTION
                tok.append(code)
                pos.append(TAG_ID.get(tag, 0))
                cap.append(cap_of(text))
                mark.append(0 if protected == "1" else mark_of(text))
                sent.append(number)
                blk.append(index)
    return {
        "tok": np.asarray(tok, np.int32), "pos": np.asarray(pos, np.uint8), "cap": np.asarray(cap, np.uint8),
        "mark": np.asarray(mark, np.uint8), "sent": np.asarray(sent, np.int32), "blk": np.asarray(blk, np.int32),
        "s_block": np.asarray(s_block, np.int32), "s_words": np.asarray(s_words, np.int32),
        "s_span": np.asarray(s_span, np.int32).reshape(-1, 2), "b_kind": np.asarray(b_kind, np.uint8),
        "b_gap": np.asarray(b_gap, np.uint8), "b_depth": np.asarray(b_depth, np.uint8),
        "words": page["words"], "bytes": page["bytes"], "status": page.get("status", ""), "index": page.get("index", 0),
        "marks": page.get("marks", 0), "rhythm": page.get("rhythm", 0), "signals": page.get("signals", {}),
        "run_sentences": page.get("run_sentences", {}), "function_share": function / max(1, words),
        "mean_sentence": float(np.mean(para_lengths)) if para_lengths else 0.0,
        "plain_share": plain / max(1, len(para_lengths)), "paragraph_sentences": len(para_lengths),
    }, s_text


docs, texts = {}, {}
for page in stream():
    if page["key"] not in by_key or page.get("error", "").startswith(("parse", "read", "nlp")):
        continue
    arrays, s_text = encode(page)
    for row in by_key[page["key"]]:
        docs[row["doc"]] = arrays
    texts[page["key"]] = s_text

# Sentences that a commit kept, on both sides of a pair.
pairs = collections.defaultdict(dict)
for row in manifest:
    if row["set"] == "deslop" and row["doc"] in docs:
        pairs[row["pair"]][row["side"]] = row
aligned = 0
for pair, sides in pairs.items():
    if len(sides) != 2:
        continue
    before, after = texts[sides["before"]["key"]], texts[sides["after"]["key"]]
    kept_before, kept_after = np.zeros(len(before), bool), np.zeros(len(after), bool)
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(a=before, b=after, autojunk=False).get_opcodes():
        if tag == "equal":
            kept_before[a0:a1] = True
            kept_after[b0:b1] = True
    docs[sides["before"]["doc"]] = {**docs[sides["before"]["doc"]], "s_kept": kept_before}
    docs[sides["after"]["doc"]] = {**docs[sides["after"]["doc"]], "s_kept": kept_after}
    aligned += 1
missing = [row["doc"] for row in manifest if row["doc"] not in docs]
with open(OUT, "wb") as handle:
    pickle.dump({"docs": docs, "ranked": ranked, "tags": TAGS, "manifest": [r for r in manifest if r["doc"] in docs]}, handle, protocol=4)
print(f"{len(docs)} pages encoded, {aligned} pairs aligned, {len(missing)} manifest rows without a page")
print(collections.Counter(d.split(":")[0] for d in missing))
