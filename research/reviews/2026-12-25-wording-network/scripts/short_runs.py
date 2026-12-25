#!/usr/bin/env python3
"""Saved short generations of the repository and their human sources, as text files with a manifest."""
import collections, glob, json, re
R = '/home/user/unswell/research/generation/runs/'
lp = {json.loads(l).get('repository', '').lower() for l in open('lp/manifest.jsonl')} - {''}
TAG = re.compile(r'<[^>]{1,200}>')


def clean(t):
    """Drop doc-comment markup: a format of the source, not its wording."""
    t = re.sub(r'\{@\w+\s+([^}]*)\}', r'`\1`', t)
    t = TAG.sub(' ', t)
    t = re.sub(r'^\s*@(param|return|returns|throws|see|since|author)\b.*$', '', t, flags=re.M)
    return re.sub(r'[ \t]+', ' ', t).strip() + '\n'


tasks, man, seen = {}, [], set()
for d in sorted(glob.glob(R + '*/')):
    t = json.load(open(d + 'tasks.json'))
    for x in (t['tasks'] if isinstance(t, dict) else t):
        tasks[x['id']] = x
    j = json.load(open(d + 'records.json'))
    for r in (j['records'] if isinstance(j, dict) else j):
        x, ident = tasks[r['task_id']], (r['response_id'], r['model'])
        if x['repository'].lower() in lp or int(x['words']) < 20 or ident in seen:
            continue
        if r['operation'] == 'polish' and float(r['overlap'] or 0) > 0.5:
            continue
        seen.add(ident)
        key = f"rs-{r['response_id']}-{re.sub('[^a-z0-9]', '', r['model'].lower())[-12:]}"
        man.append({"key": key, "kind": "response", "task": x['id'], "repository": x['repository'], "model": r['model'], "operation": r['operation'], "prompt": r['prompt']})
        open(f"runs-short/{key}.txt", 'w').write(clean(r['text']))
for i in sorted({m['task'] for m in man}):
    open(f"runs-short/rs-src-{i}.txt", 'w').write(clean(tasks[i]['text']))
    man.append({"key": "rs-src-" + i, "kind": "source", "task": i, "repository": tasks[i]['repository']})
open('runs-short/manifest.jsonl', 'w').write(''.join(json.dumps(m) + '\n' for m in man))
open('work/keys-rs.txt', 'w').write('\n'.join(m['key'] for m in man))
print(len(man), 'texts', len({m['repository'] for m in man}), 'repositories', collections.Counter((m.get('model'), m.get('operation')) for m in man))
