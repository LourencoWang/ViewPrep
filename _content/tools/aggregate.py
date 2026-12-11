"""Aggregate cross-career notes, glossary suggestions and essentials nominations
from the audit records into audit/ for the Stage 4-5 agents.

Usage: python3 tools/aggregate.py
"""
import json, glob, os
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f'{V2}/audit'
cc, gl, es, mv = [], [], {}, []
SNAP = json.load(open(f'{A}/original.json', encoding='utf-8'))
for f in sorted(glob.glob(f'{A}/records/*.json')):
    R = json.load(open(f, encoding='utf-8'))
    deck = R.get('deck') or R.get('quiz') or os.path.basename(f)[:-5]
    x = R.get('cross_career')
    if x:
        if isinstance(x, list):
            for i in x: cc.append(f'- **{deck}**: {i if isinstance(i, str) else json.dumps(i, ensure_ascii=False)}')
        else: cc.append(f'- **{deck}**: {x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)}')
    for g in R.get('glossary', []) or []:
        gl.append(dict(g, from_deck=deck))
    if R.get('essentials'): es[deck] = R['essentials']
    for c in R.get('cards', []):
        if c.get('class') == 'MOVE' and c.get('moved_to') == 'glossary':
            o = next((y for y in SNAP['decks'].get(deck, {}).get('cards', []) if y['id'] == c['id']), {})
            mv.append({'deck': deck, 'id': c['id'], 'q': o.get('q'), 'takeaway': o.get('takeaway'), 'reason': c.get('reason')})
open(f'{A}/cross_career_all.md', 'w', encoding='utf-8').write('# Cross-career notes from every audit record\n\n' + '\n'.join(cc) + '\n')
json.dump(gl, open(f'{A}/glossary_suggestions.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump(mv, open(f'{A}/glossary_moved_cards.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump(es, open(f'{A}/essentials_nominations.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(cc), 'cross-career notes;', len(gl), 'glossary suggestions;', len(mv), 'cards moved to glossary;',
      sum(len(v) for v in es.values()), 'essentials nominations from', len(es), 'decks')
