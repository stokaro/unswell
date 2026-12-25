#!/usr/bin/env python3
"""Put each generated page and its human source through the same cleaning, for comparison of like with like."""
import json, sys
from pathlib import Path
sys.path.insert(0, '/home/user/unswell/research/reviews/2026-11-15-style-guide-text/scripts')
import prepare as lib
out = Path('mirror'); out.mkdir(exist_ok=True)
units = {(u['id'], u['variant']): u['model'] for u in json.load(open('gen/units-stage2.json'))}
for b in Path('gen/batches/s1').glob('polish-*.json'):
    for item in json.load(open(b)):
        units[(Path(item['out']).name.split('.')[0], 'polish')] = b.name.split('-')[1]
man, short = [], 0
for s in json.load(open('gen/sources.json')):
    Path(f"mirror/m-{s['id']}-src.txt").write_text(lib.clean(open(f"gen/src/{s['id']}.md").read()))
    man.append({"key": f"m-{s['id']}-src", "kind": "source", "task": s['id'], "role": s['role'], "repository": s['repository'], "origin": s['set']})
    for variant in ('polish', 'plain', 'guided'):
        path = Path(f"gen/out/{s['id']}.{variant}.md")
        if not path.exists():
            continue
        text = lib.clean(path.read_text())
        if len(text.split()) < 120:
            short += 1
            continue
        Path(f"mirror/m-{s['id']}-{variant}.txt").write_text(text)
        man.append({"key": f"m-{s['id']}-{variant}", "kind": "response", "task": s['id'], "role": s['role'], "repository": s['repository'],
                    "origin": s['set'], "variant": variant, "model": units[(s['id'], variant)]})
Path('mirror/manifest.jsonl').write_text(''.join(json.dumps(m) + '\n' for m in man))
Path('work/keys-mirror.txt').write_text('\n'.join(m['key'] for m in man))
import collections
print(len(man), 'texts,', short, 'too short', collections.Counter((m['role'], m.get('variant'), m.get('model')) for m in man if m['kind'] == 'response'))
