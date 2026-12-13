#!/usr/bin/env python3
"""Convert an exported question bank (raw JSON: {cert:{code,name,domains}, questions:[...]}) into
data/certs/<id>/questions.en.json + questions.vi.json (schema 2).

Usage: python3 -I scripts/import-bank.py RAW.json CERT_ID

Raw question fields: n, domain, type (mc|mr), ans (0-based indices), q, opts, rationale, why_en,
q_vi, opts_vi, rationale_vi, why. Questions are renumbered 1..n (by n when unique, else source order). rationale is optional.
Explanation = rationale, then one line per option (A, B, …)."""
import json, sys, pathlib

raw, cert_id = sys.argv[1], sys.argv[2]
d = json.load(open(raw, encoding='utf-8'))
dom, qs = d['cert']['domains'], d['questions']
if len({q['n'] for q in qs}) == len(qs): qs = sorted(qs, key=lambda q: q['n'])  # otherwise keep source order
L = 'ABCDEFGH'
expl = lambda rat, why: '\n\n'.join(([rat.strip()] if rat and rat.strip() else []) + [f'{L[i]}: {w.strip()}' for i, w in enumerate(why)])
schema = '../../schema/questions.schema.json'
en = {'$schema': schema, 'schema': 2, 'certification': cert_id, 'language': 'en',
      'note': f"{d['cert']['code']} question bank, republished with permission. Domain weights follow the published exam guide.",
      'domains': [{'name': dom[k]['en'], 'weight': dom[k]['w']} for k in sorted(dom, key=int)], 'questions': []}
vi = {'$schema': schema, 'schema': 2, 'certification': cert_id, 'language': 'vi', 'translates': 'questions.en.json',
      'about': 'Vietnamese translation of questions.en.json, matched by id and array position.', 'questions': []}
for i, q in enumerate(qs, 1):
    ans = set(q['ans'])
    assert len(q['opts']) == len(q['opts_vi']) == len(q['why']) == len(q['why_en']), q['n']
    assert ans and max(ans) < len(q['opts']) and (len(ans) == 1) == (q['type'] == 'mc'), q['n']
    en['questions'].append({'id': i, 'type': 'single' if q['type'] == 'mc' else 'multiple', 'domain': dom[str(q['domain'])]['en'],
        'question': q['q'].strip(),
        'options': [{'text': t.strip(), **({'correct': True} if j in ans else {})} for j, t in enumerate(q['opts'])],
        'explanation': expl(q.get('rationale'), [('Correct: ' if j in ans else 'Incorrect: ') + w for j, w in enumerate(q['why_en'])])})
    vi['questions'].append({'id': i, 'question': q['q_vi'].strip(), 'options': [t.strip() for t in q['opts_vi']],
        'explanation': expl(q.get('rationale_vi'), q['why'])})
out = pathlib.Path('data/certs') / cert_id
out.mkdir(parents=True, exist_ok=True)
for name, obj in (('questions.en.json', en), ('questions.vi.json', vi)):
    (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(f'{cert_id}: {len(qs)} questions, {len(dom)} domains')
