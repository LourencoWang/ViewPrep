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

# Card map: saved progress is stored by position, so every published layout of the
# content is frozen (audit/layouts/v<N>.json: card, written and quick-maths ids in
# order) and cardmap.json lists, for each step from version k-1 to k, where every
# position of the older layout now lives: a new position, "deck:position" in another
# deck, or null when the question was retired or replaced by one with a different
# learning objective (its history is deliberately not carried over). The app follows
# the steps in turn, so a browser or synced row from any earlier version lands on the
# right card. Version 1 is the original content (audit/original.json).
#
# A new version is created only when the layout changes. Until that version is live
# (the cardmap.json on origin/main still names an older one), rebuilding overwrites
# it rather than stacking unpublished versions.
import subprocess
LAYOUTS = f'{V2}/audit/layouts'
os.makedirs(LAYOUTS, exist_ok=True)
SNAP = json.load(open(f'{V2}/audit/original.json', encoding='utf-8'))
def layout_of(deck_list, bank_map, quiz_list):
    tests = {did: [q['id'] for q in tq] for did, tq in bank_map.items()}
    tests.update({q['id']: [x['id'] for x in q['questions']] for q in quiz_list})
    return {'cards': {d['id']: [c['id'] for c in d['cards']] for d in deck_list}, 'tests': tests}
v1 = {'cards': {did: [c['id'] for c in D['cards']] for did, D in SNAP['decks'].items()},
      'tests': {**{did: [q['id'] for q in D['test']] for did, D in SNAP['decks'].items()},
                **{qid: [q['id'] for q in Q['questions']] for qid, Q in SNAP['quizzes'].items()}}}
layouts = {1: v1}
for fn in os.listdir(LAYOUTS):
    if fn.startswith('v') and fn.endswith('.json'):
        layouts[int(fn[1:-5])] = json.load(open(f'{LAYOUTS}/{fn}', encoding='utf-8'))
assert sorted(layouts) == list(range(1, len(layouts) + 1)), ('gap in frozen layouts', sorted(layouts))
current = layout_of(decks, bank, quizzes)
newest = max(layouts)
def published_version():
    try:
        out = subprocess.run(['git', '-C', REPO, 'show', 'origin/main:cardmap.json'], capture_output=True, text=True, timeout=20)
        return json.loads(out.stdout).get('version', 1) if out.returncode == 0 else None
    except Exception:
        return None
if current != layouts[newest]:
    live = published_version()
    # Overwrite the newest version only when it is provably unpublished; otherwise add one.
    version = newest if (newest > 1 and live is not None and live < newest) else newest + 1
    layouts[version] = current
    json.dump(current, open(f'{LAYOUTS}/v{version}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
else:
    version = newest
def step_map(old, new):
    cwhere = {cid: (did, i) for did, ids in new['cards'].items() for i, cid in enumerate(ids)}
    twhere = {qid: (did, i) for did, ids in new['tests'].items() for i, qid in enumerate(ids)}
    def ref(loc, home):
        if loc is None: return None
        return loc[1] if loc[0] == home else loc[0] + ':' + str(loc[1])
    cm_cards, cm_tests = {}, {}
    for did, ids in old['cards'].items():
        m = [ref(cwhere.get(c), did) for c in ids]
        if m != list(range(len(ids))) or len(new['cards'].get(did, [])) != len(m): cm_cards[did] = m
    for did, ids in old['tests'].items():
        t = [ref(twhere.get(q), did) for q in ids]
        if t != list(range(len(ids))): cm_tests[did] = t
    return {'cards': cm_cards, 'tests': cm_tests}
maps = {str(k): step_map(layouts[k - 1], layouts[k]) for k in range(2, version + 1)}
cardmap = {'version': version, 'maps': maps}
json.dump(cardmap, open(f'{REPO}/cardmap.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('card map: version', version, '; '.join(f'step {k}: {len(m["cards"])} decks, {len(m["tests"])} written/quick-maths sets remapped' for k, m in maps.items()))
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
