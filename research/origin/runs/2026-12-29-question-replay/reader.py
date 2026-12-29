"""Run independent, greedy, short answers with the pinned local reader."""

import argparse
import json
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

from passages import HERE, digest, material

# isort: split
from pages import table

ENGINE = "llama.cpp b7010"
MODEL = "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"
LIMIT = 48
INSTRUCTION = (
    "Answer a question about Ptah, a database schema and migration tool. "
    "Give only the answer in one short sentence, at most 25 words. "
    "Preserve exact identifiers and conditions. "
)
READ = "Use only the passage. If the answer cannot be determined, reply UNKNOWN."
PRIOR = "There is no passage. Use your existing knowledge. If unsure, reply UNKNOWN."


def prompt(question, text):
    rule = READ if text else PRIOR
    passage = "Passage:\n" + text + "\n\n" if text else ""
    return (
        f"<|im_start|>system\n{INSTRUCTION}{rule}<|im_end|>\n"
        f"<|im_start|>user\n{passage}Question: {question}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )


def order(k):
    return digest(f"trial1/{k[0]}/{k[1]}")


def questions():
    rows = table(HERE / "questions.tsv")
    result = {q["id"]: q for q in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate key")
    return result


def trials(root):
    bank = questions()
    requests = {}
    seen = set()
    for r in material(root):
        item = r["id"]
        question = bank[item]["question"]
        for arm, text in r["texts"].items():
            requests[item, arm] = prompt(question, text)
        seen.add(item)
    if set(bank) != seen:
        raise ValueError("questions and sources disagree")
    for item, arm in sorted(requests, key=order):
        yield item, arm, requests[item, arm]


def answer(opener, text):
    body = {
        "prompt": text,
        "temperature": 0,
        "seed": 29,
        "n_predict": LIMIT,
        "repeat_penalty": 1.0,
        "cache_prompt": False,
        "stop": ["<|im_end|>", "<|im_start|>"],
    }
    req = Request(
        "http://127.0.0.1:18429/completion",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with opener.open(req, timeout=120) as response:
        result = json.load(response)
    if result["truncated"]:
        raise ValueError("truncated passage")
    return {
        "answer": result["content"],
        "tokens": result["tokens_predicted"],
        "stop": result["stop_type"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    opener = build_opener(ProxyHandler({}))
    with args.out.open("x") as f:
        for i, (item, arm, text) in enumerate(trials(args.root), 1):
            result = {"id": item, "arm": arm, "prompt": digest(text)}
            result.update(answer(opener, text))
            print(json.dumps(result, ensure_ascii=False), file=f, flush=True)
            if i % 25 == 0:
                print(i, "requests complete", flush=True)


if __name__ == "__main__":
    main()
