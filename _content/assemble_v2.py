"""Assemble the checked v2 topics into the site's data files.

decks.json   - the 60 live topics (what the app loads)
testbank.json- their Test Yourself questions
archive.json - the 38 pre-v2 decks, kept only so their pages stay online (hidden)
Run from anywhere; writes into the repo.
"""
import json, os, sys
REPO = '/home/user/ViewPrep'; V2 = '/root/vp2'
sys.path.insert(0, f'{V2}/tools')
import diagrams as D
NS = {k: getattr(D, k) for k in ('formula', 'bars', 'hbars', 'flow', 'waterfall', 'table', 'spectrum', 'pyramid', 'line', 'split', 'ranges')}

TOPICS = json.load(open(f'{V2}/topics.json', encoding='utf-8'))
ORDER = ['ib', 'st', 'pe', 'pc', 'hf', 'er', 'awm', 'wm']
def live_id(track, tid):
    # IB topics get fresh ids: progress is stored per card number, and these decks
    # were rewritten, so reusing the old ids would attach old progress to new cards.
    return 'ib' + tid if track == 'ib' else tid

decks, bank = [], {}
for tr in ORDER:
    for t in TOPICS[tr]['topics']:
        T = json.load(open(f'{V2}/out/{tr}/{t["id"]}.json', encoding='utf-8'))
        assert T['id'] == t['id'] and T['track'] == tr, (tr, t['id'])
        did = live_id(tr, t['id'])
        cards = []
        for c in T['cards']:
            o = {'id': c['id'], 'q': c['q']}
            if 'choices' in c: o['choices'] = c['choices']; o['answer'] = c['answer']
            o['takeaway'] = c['takeaway']; o['a'] = c['a']
            if c.get('points'): o['points'] = c['points']
            if c.get('diagram'): o['image'] = eval(c['diagram'], {'__builtins__': {}}, NS)
            cards.append(o)
        decks.append({'id': did, 'tag': T['tag'], 'name': T['name'], 'description': T['description'], 'intro': T['intro'],
                      'track': tr, 'level': T['level'], 'cards': cards})
        bank[did] = T['test']
        assert all(c.get('id') for c in T['cards']) and all(q.get('id') for q in T['test']), (tr, t['id'], 'every card and written question needs an id')

# Quick maths: one multiple-choice set per track. The IB set predates v2 and is kept
# as it is in the repo (its id 'quickmaths' carries saved answers); the other five
# are built from quiz/<track>.json the same way as the decks.
TRACK_TITLE = {'ib': 'Investment Banking', 'st': 'Sales and Trading', 'pe': 'Private Equity', 'pc': 'Private Credit',
               'hf': 'Hedge Funds', 'er': 'Equity Research', 'awm': 'Asset Management',
               'wm': 'Wealth Management'}
quizzes = []
for tr in ORDER:
    if True:
        Q = json.load(open(f'{V2}/quiz/{tr}.json', encoding='utf-8'))
        # The asset management set took a new id when wealth management split off,
        # so answers saved against the old combined set are not misattributed.
        assert Q['track'] == tr and Q['id'] == {'awm': 'amquickmaths', 'ib': 'quickmaths'}.get(tr, tr + 'quickmaths'), (tr, Q['id'])
        qs = []
        for c in Q['cards']:
            o = {'id': c['id'], 'q': c['q'], 'choices': c['choices'], 'answer': c['answer'], 'takeaway': c['takeaway'], 'a': c['a']}
            if c.get('diagram'): o['image'] = eval(c['diagram'], {'__builtins__': {}}, NS)
            elif c.get('image'): o['image'] = c['image']   # the IB set predates diagram expressions
            qs.append(o)
        q = {'id': Q['id'], 'name': '', 'track': tr, 'description': Q['description'], 'intro': Q['intro'], 'questions': qs}
    q['name'] = 'Quick maths: ' + TRACK_TITLE[tr]
    quizzes.append(q)

# Interview drills: per-track chains of existing cards, asked in order. Every
# step must name a live deck and copy that card's question exactly, so a card
# edit that changes a question cannot silently break a drill.
by_id = {d['id']: d for d in decks}
# Every card is found by its stable id, wherever the audit moved it.
where = {}
for d in decks:
    for i, c in enumerate(d['cards']):
        assert c['id'] not in where, ('duplicate card id', c['id'])
        where[c['id']] = (d['id'], i)
# A retired card is followed to its successor via the audit records (merged into,
# replaced by, covered by). Anything with no successor is reported, not hidden.
import glob as _g
FOLLOW = {}
for _p in _g.glob(f'{V2}/audit/records/*.json'):
    _R = json.load(open(_p, encoding='utf-8'))
    for _r in _R.get('cards', []):
        if _r.get('outcome_id') and _r['outcome_id'] != _r['id']: FOLLOW[_r['id']] = _r['outcome_id']
MISSING = []
def locate(cid, ctx, required=True):
    seen = set()
    while cid not in where and cid in FOLLOW and cid not in seen:
        seen.add(cid); cid = FOLLOW[cid]
    if cid not in where:
        MISSING.append((ctx, cid))
        if required and '--strict' in sys.argv: raise AssertionError((ctx, 'card id no longer exists', cid))
        return None
    dk, i = where[cid]
    return dk, i, by_id[dk]['cards'][i]['q']
chains = {}
for tr in ORDER:
    path = f'{V2}/chains/{tr}.json'
    if not os.path.exists(path):
        continue
    C = json.load(open(path, encoding='utf-8'))
    assert C['track'] == tr, path
    for ch in C['chains']:
        assert 3 <= len(ch['steps']) <= 6, (tr, ch['id'])
        kept = []
        for st in ch['steps']:
            loc = locate(st['id'], ('drill', tr, ch['id']))
            if loc: st['deck'], st['card'], st['q'] = loc; kept.append(st)
        ch['steps'] = kept
        if len(kept) < 3: MISSING.append((('drill', tr, ch['id']), 'fewer than 3 steps left; drill dropped')); continue
        # A drill lives on the track of its opening question (asset and wealth
        # management share one chains file from before they were split).
        home = by_id[ch['steps'][0]['deck']]['track']
        chains.setdefault(home, []).append({'id': ch['id'], 'title': ch['title'], 'intro': ch['intro'],
                    'steps': [{'deck': st['deck'], 'card': st['card'], 'q': st['q'], 'why': st['why']} for st in ch['steps']]})
json.dump(chains, open(f'{REPO}/chains.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# Essential questions: per-career subsets of existing cards, listed by id.
ES = json.load(open(f'{V2}/essentials.json', encoding='utf-8'))
ess = {}
for tr, v in ES.items():
    steps = []
    seen_e = set()
    for st in v['steps']:
        loc = locate(st['id'], ('essentials', tr))
        if not loc or (loc[0], loc[1]) in seen_e: continue
        seen_e.add((loc[0], loc[1]))
        steps.append({'deck': loc[0], 'card': loc[1], 'q': loc[2]})
    ess[tr] = {'id': v['id'], 'title': v['title'].replace('{n}', str(len(steps))), 'intro': v['intro'], 'steps': steps}
    if v.get('label'): ess[tr]['label'] = v['label']
# Competency questions: one shared set of general fit cards (they live in the IB fit
# topic), shown in every other career's interview preparation stage.
CP = json.load(open(f'{V2}/competency.json', encoding='utf-8'))
cp_steps = []
for st in CP['steps']:
    loc = locate(st['id'], ('competency', 'shared'))
    if loc and (loc[0], loc[1]) not in {(x['deck'], x['card']) for x in cp_steps}:
        cp_steps.append({'deck': loc[0], 'card': loc[1], 'q': loc[2]})
ess['competency'] = {'id': CP['id'], 'title': CP['title'], 'label': CP['label'], 'intro': CP['intro'], 'steps': cp_steps}
json.dump(ess, open(f'{REPO}/essentials.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(ess) - 1, 'essential sets,', sum(len(v['steps']) for k, v in ess.items() if k != 'competency'), 'cards;', len(cp_steps), 'shared competency questions')

# Card map: where each card and written question of the original content now
# lives, so saved progress follows the question rather than its position. Only
# decks whose layout changed are listed; null means retired or replaced by a
# question with a different learning objective (its history is not carried over).
SNAP = json.load(open(f'{V2}/audit/original.json', encoding='utf-8'))
twhere = {}
for did, tq in bank.items():
    for i, q in enumerate(tq): twhere[q['id']] = (did, i)
qwhere = {}
for q in quizzes:
    for i, x in enumerate(q['questions']): qwhere[x['id']] = (q['id'], i)
def ref(loc, home):
    if loc is None: return None
    return loc[1] if loc[0] == home else loc[0] + ':' + str(loc[1])
cm_cards, cm_tests = {}, {}
for did, D in SNAP['decks'].items():
    m = [ref(where.get(c['id']), did) for c in D['cards']]
    if m != list(range(len(D['cards']))) or len(by_id.get(did, {'cards': []})['cards']) != len(m): cm_cards[did] = m
    t = [ref(twhere.get(q['id']), did) for q in D['test']]
    if t != list(range(len(D['test']))): cm_tests[did] = t
for qid, Q in SNAP['quizzes'].items():
    t = [ref(qwhere.get(q['id']), qid) for q in Q['questions']]
    if t != list(range(len(Q['questions']))): cm_tests[qid] = t
CONTENT_VERSION = 2 if (cm_cards or cm_tests) else 1
cardmap = {'version': CONTENT_VERSION, 'maps': {'2': {'cards': cm_cards, 'tests': cm_tests}} if CONTENT_VERSION == 2 else {}}
json.dump(cardmap, open(f'{REPO}/cardmap.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('card map: version', CONTENT_VERSION, len(cm_cards), 'decks remapped,', len(cm_tests), 'written/quick-maths sets remapped')
print(sum(len(v) for v in chains.values()), 'interview drills,', sum(len(c['steps']) for v in chains.values() for c in v), 'steps')

# Case studies: one per track, rendered as static pages by build_pages.py.
cases = []
for tr in ORDER:
    for path in sorted(__import__('glob').glob(f'{V2}/cases/*.json')):
        K = json.load(open(path, encoding='utf-8'))
        if K['track'] != tr:
            continue
        for k in ('id', 'title', 'minutes', 'summary', 'brief', 'exhibits', 'steps', 'mistakes', 'debrief'):
            assert K.get(k), (path, k)
        assert sum(st['minutes'] for st in K['steps']) == K['minutes'], (path, 'step minutes')
        for ex in K['exhibits']:
            assert ex['type'] in ('table', 'text'), (path, ex['title'])
            if ex['type'] == 'table':
                assert all(len(r) == len(ex['columns']) for r in ex['rows']), (path, ex['title'])
        K['decks'] = [d for d in K.get('decks', []) if d in by_id]
        cases.append(K)
json.dump(cases, open(f'{REPO}/cases.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(cases), 'case studies')

old = json.load(open(f'{V2}/archive_source/decks.json', encoding='utf-8'))
assert not ({d['id'] for d in old} & {d['id'] for d in decks}), 'id clash between live and archived decks'
json.dump(decks, open(f'{REPO}/decks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(bank, open(f'{REPO}/testbank.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
json.dump(quizzes, open(f'{REPO}/quizzes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(old, open(f'{REPO}/archive.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(decks), 'live decks,', sum(len(d['cards']) for d in decks), 'cards,', sum(1 for d in decks for c in d['cards'] if 'image' in c), 'diagrams;',
      sum(len(v) for v in bank.values()), 'test questions;', len(old), 'archived decks')
print(len(quizzes), 'quick maths sets,', sum(len(q['questions']) for q in quizzes), 'questions')
print('decks.json', os.path.getsize(f'{REPO}/decks.json') // 1024, 'KB')
if MISSING:
    print(len(MISSING), 'references to retired cards with no successor:')
    for ctx, cid in MISSING: print('  ', ctx, cid)
