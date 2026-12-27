"""Prepare study inputs outside the checkout. See README for the pinned snapshots."""

import hashlib
import json
from pathlib import Path
import sys


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def arena(path):
    import duckdb

    query = """
    SELECT id, evaluation_session_id, model_a, conversation_a[-1].content
    FROM read_parquet(?)
    WHERE lower(language) IN ('english', 'en') AND NOT is_code
      AND conversation_a[-1].role = 'assistant'
    ORDER BY evaluation_session_id, evaluation_order, id
    """
    with duckdb.connect(config={"threads": 2}) as db:
        return db.execute(query, [str(path)]).fetchall()


def family(model):
    if model.startswith("claude"):
        return "Claude"
    if model.startswith(("gpt-", "chatgpt-", "o1-", "o3-", "o4-")):
        return "OpenAI"
    if model.startswith("gemini"):
        return "Gemini"
    return "Other"


def sample(directory):
    seen, sessions = set(), set()
    for part, shard in enumerate((0, 6)):
        for i, line in enumerate((directory / "dolly.jsonl").read_text().splitlines()):
            row = json.loads(line)
            if int(digest(row["instruction"])[0], 16) // 8 == part:
                text = row["response"].strip()
                if digest(text) not in seen and 20 <= len(text.split()) <= 500:
                    seen.add(digest(text))
                    yield part, "Dolly", str(i), text
        for key, session, model, content in arena(directory / f"arena{shard}.parquet"):
            text = "\n".join(p["text"] for p in content if p["type"] == "text" and p["text"]).strip()
            if session not in sessions and digest(text) not in seen and 20 <= len(text.split()) <= 500:
                seen.add(digest(text))
                sessions.add(session)
                yield part, family(model), key, text


def paired_qa(directory):
    for i, line in enumerate((directory / "qa.jsonl").read_text().splitlines()):
        row = json.loads(line)
        if row["human_answers"] and row["chatgpt_answers"]:
            yield "HC3 human", str(i), row["human_answers"][0]
            yield "HC3 ChatGPT", str(i), row["chatgpt_answers"][0]


def write(stream, group, key, text):
    print(json.dumps(dict(group=group, id=key, sha=digest(text), body=text)), file=stream)


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    with (directory / "dev.jsonl").open("w") as dev, (directory / "confirm.jsonl").open("w") as confirm:
        for part, group, key, text in sample(directory):
            write((dev, confirm)[part], group, key, text)
        for group, key, text in paired_qa(directory):
            write(confirm, group, key, text)
