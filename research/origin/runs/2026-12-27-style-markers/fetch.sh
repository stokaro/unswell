#!/usr/bin/env bash
set -eu
fetch_sample() {
  curl -fsSL --retry 2 --max-time 150 "https://huggingface.co/datasets/$1/resolve/$2/$3" -o "$4" && sha256sum "$4"
}
fetch_sample lmarena-ai/arena-human-preference-140k 6322995ab34d7c2693e3f47dd13fa5caa0789a74 data/train-00000-of-00007.parquet arena0.parquet &
fetch_sample lmarena-ai/arena-human-preference-140k 6322995ab34d7c2693e3f47dd13fa5caa0789a74 data/train-00006-of-00007.parquet arena6.parquet &
fetch_sample databricks/databricks-dolly-15k bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a databricks-dolly-15k.jsonl dolly.jsonl &
fetch_sample Hello-SimpleAI/HC3 4d0ff18143b5a7e1b1e79beb540c04549d1e59d3 open_qa.jsonl qa.jsonl &
wait
