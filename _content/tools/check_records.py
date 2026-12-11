"""Check an audit record against the original snapshot and the current topic files.

Usage: python3 tools/check_records.py <deck id> [<deck id> ...]     e.g. ibaccounting stfx
       python3 tools/check_records.py --all

A record lives at _content/audit/records/<deck id>.json. Prints ERROR lines, then OK.
"""
import json, sys, os, re, glob
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = json.load(open(f'{V2}/audit/original.json', encoding='utf-8'))
TOP = json.load(open(f'{V2}/topics.json', encoding='utf-8'))
CLASSES = {'KEEP', 'REFINE', 'REWRITE', 'MERGE', 'MOVE', 'REMOVE', 'REPLACE'}
VERIFY = re.compile(r'^(checked|recomputed|source: .+|FLAG: .+)$')


def live(tr, tid): return 'ib' + tid if tr == 'ib' else tid


# every card and written question as it stands now, by id
FILE = {}
CARDS, TESTS = {}, {}
for tr in TOP:
    for t in TOP[tr]['topics']:
        L = live(tr, t['id'])
        path = f'{V2}/out/{tr}/{t["id"]}.json'
        FILE[L] = path
        d = json.load(open(path, encoding='utf-8'))
        for c in d['cards']: CARDS.setdefault(c['id'], []).append(L)
        for q in d['test']: TESTS.setdefault(q['id'], []).append(L)


def check(deck):
    errs = []
    E = errs.append
    path = f'{V2}/audit/records/{deck}.json'
    if not os.path.exists(path): return [f'no record file {path}']
    try: R = json.load(open(path, encoding='utf-8'))
    except Exception as ex: return [f'record does not parse: {ex}']
    orig = SNAP['decks'][deck]
    for k in ('deck', 'career', 'summary', 'cards', 'new_cards', 'tests', 'new_tests', 'essentials', 'glossary', 'examples'):
        if k not in R: E(f'missing key {k!r}')
    if errs: return errs
    if R['deck'] != deck: E('deck field does not match the file name')
    cur = json.load(open(FILE[deck], encoding='utf-8'))
    cur_ids = [c['id'] for c in cur['cards']]
    # ---- original cards: each exactly once
    want = [c['id'] for c in orig['cards']]
    got = [r.get('id') for r in R['cards']]
    if sorted(got) != sorted(want):
        miss = set(want) - set(got); extra = set(got) - set(want)
        E(f'cards must list every original card once; missing {sorted(miss)} extra {sorted(extra)}' +
          (' (duplicates)' if len(got) != len(set(got)) else ''))
    oq = {c['id']: c['q'] for c in orig['cards']}
    for r in R['cards']:
        i = r.get('id'); w = f'card {i}'
        cl = r.get('class')
        if cl not in CLASSES: E(f'{w}: class {cl!r} not one of {sorted(CLASSES)}'); continue
        if not r.get('reason'): E(f'{w}: needs a reason')
        if not VERIFY.match(str(r.get('verification', ''))): E(f'{w}: verification must be checked | recomputed | source: ... | FLAG: ...')
        out = r.get('outcome_id')
        here = CARDS.get(i, [])
        if cl in ('KEEP', 'REFINE'):
            if out != i: E(f'{w}: {cl} keeps its id, so outcome_id must be {i}')
            if deck not in here: E(f'{w}: {cl} but the card is not in this deck any more')
        if cl == 'KEEP':
            c = next((c for c in cur['cards'] if c['id'] == i), None)
            if c and c['q'] != oq.get(i): E(f'{w}: KEEP but the question text changed (use REFINE)')
        if cl == 'REWRITE':
            if out == i:
                if deck not in here: E(f'{w}: REWRITE keeps id but card not found here')
            elif not (out and out in CARDS): E(f'{w}: REWRITE with a new objective needs outcome_id of the new card that exists')
        if cl == 'MERGE':
            if not out or out == i or out not in CARDS: E(f'{w}: MERGE needs outcome_id of the existing card it merged into')
            if here: E(f'{w}: MERGE but the card id {i} still exists')
        if cl == 'MOVE':
            mt = r.get('moved_to')
            if mt in ('intro', 'glossary'):
                if here: E(f'{w}: moved to {mt} but card id still exists')
                if out is not None: E(f'{w}: moved to {mt}: outcome_id must be null')
            elif mt in FILE:
                if out != i or mt not in here: E(f'{w}: moved to deck {mt}: keep the id and put the card in that deck file')
            else: E(f'{w}: MOVE needs moved_to = intro | glossary | <deck id>')
        if cl in ('REMOVE', 'REPLACE'):
            if here: E(f'{w}: {cl} but card id {i} still exists')
            if cl == 'REPLACE' and not (out and out in CARDS): E(f'{w}: REPLACE needs outcome_id of the new card')
            if cl == 'REMOVE' and out not in (None,) and out not in CARDS: E(f'{w}: REMOVE outcome_id must be null or an existing card that already covers it')
        if cl not in ('KEEP',) and cl in ('REFINE', 'REWRITE', 'REPLACE') and not r.get('revised_q'):
            E(f'{w}: {cl} needs revised_q')
    # ---- every card in the deck file is explained
    new_ids = {n.get('id') for n in R['new_cards']}
    orig_all = {c['id'] for d in SNAP['decks'].values() for c in d['cards']}
    for cid in cur_ids:
        if cid in orig_all: continue
        if cid not in new_ids: E(f'deck file has card {cid} that is neither original nor listed in new_cards')
    for n in R['new_cards']:
        if not n.get('id') or not n.get('q') or not n.get('why'): E(f'new card needs id, q and why: {n}')
        elif deck not in CARDS.get(n['id'], []) and not any(n['id'] in CARDS and d for d in CARDS.get(n['id'], [])): E(f'new card {n["id"]} not found in any deck file')
    # ---- written questions
    tw = [q['id'] for q in orig['test']]
    tg = [r.get('id') for r in R['tests']]
    if sorted(tg) != sorted(tw): E(f'tests must list every original written question once; missing {sorted(set(tw)-set(tg))}')
    for r in R['tests']:
        cl = r.get('class')
        if cl not in CLASSES: E(f'test {r.get("id")}: bad class {cl!r}')
        if not r.get('reason'): E(f'test {r.get("id")}: needs a reason')
        if cl in ('KEEP', 'REFINE', 'REWRITE') and r.get('outcome_id') == r.get('id') and deck not in TESTS.get(r['id'], []):
            E(f'test {r["id"]}: kept but not in the deck file')
    torig = {q['id'] for d in SNAP['decks'].values() for q in d['test']}
    tnew = {n.get('id') for n in R['new_tests']}
    for q in cur['test']:
        if q['id'] not in torig and q['id'] not in tnew: E(f'written question {q["id"]} not original and not in new_tests')
    # ---- essentials, glossary, examples
    for e in R['essentials']:
        if e not in CARDS: E(f'essential {e} is not a current card id')
    for g in R['glossary']:
        if not (isinstance(g, dict) and g.get('term') and g.get('definition')): E(f'glossary entries need term and definition: {g}')
    for x in R['examples']:
        if not (isinstance(x, dict) and x.get('before') and x.get('after') and x.get('why')): E(f'examples need before, after, why: {x}')
    return errs


QUIZ_IDS = {}
for f in glob.glob(f'{V2}/quiz/*.json'):
    qz = json.load(open(f, encoding='utf-8'))
    QUIZ_IDS[qz['id']] = [q['id'] for q in qz.get('cards', qz.get('questions', []))]


def check_quiz(qid):
    """A quick-maths record: every original question listed once with a class,
    a reason and a verification; questions keep their ids and positions."""
    errs = []
    E = errs.append
    path = f'{V2}/audit/records/{qid}.json'
    if not os.path.exists(path): return [f'no record file {path}']
    try: R = json.load(open(path, encoding='utf-8'))
    except Exception as ex: return [f'record does not parse: {ex}']
    if R.get('quiz') != qid: E('quiz field does not match the file name')
    want = [q['id'] for q in SNAP['quizzes'][qid]['questions']]
    got = [r.get('id') for r in R.get('questions', [])]
    if sorted(got) != sorted(want): E(f'questions must list every original question once; missing {sorted(set(want)-set(got))} extra {sorted(set(got)-set(want))}')
    now = QUIZ_IDS.get(qid, [])
    for r in R.get('questions', []):
        i = r.get('id'); cl = r.get('class')
        if cl not in CLASSES: E(f'{i}: class {cl!r} not one of {sorted(CLASSES)}')
        if not r.get('reason'): E(f'{i}: needs a reason')
        if not VERIFY.match(str(r.get('verification', ''))): E(f'{i}: verification must be checked | recomputed | source: ... | FLAG: ...')
        if cl in ('KEEP', 'REFINE', 'REWRITE') and i not in now: E(f'{i}: {cl} but the question is not in the quiz file')
        if cl in ('MERGE', 'MOVE', 'REMOVE', 'REPLACE') and i in now: E(f'{i}: {cl} but the question is still in the quiz file')
    return errs


decks = (sorted(SNAP['decks']) + sorted(SNAP['quizzes'])) if '--all' in sys.argv else sys.argv[1:]
bad = 0
for d in decks:
    if d in SNAP['quizzes']:
        errs = check_quiz(d)
        for e in errs: print(f'ERROR {d}: {e}')
        if errs: bad += 1
        elif '--all' not in sys.argv: print(f'{d}: OK')
        continue
    if d not in SNAP['decks']: print(f'ERROR {d}: unknown deck id (use the live id, e.g. ibaccounting)'); bad += 1; continue
    errs = check(d)
    for e in errs: print(f'ERROR {d}: {e}')
    if errs: bad += 1
    elif '--all' not in sys.argv: print(f'{d}: OK')
if '--all' in sys.argv:
    done = [d for d in decks if os.path.exists(f'{V2}/audit/records/{d}.json')]
    nd = sum(1 for d in done if d in SNAP['decks']); nq = len(done) - nd
    print(f'{nd}/{len(SNAP["decks"])} decks and {nq}/{len(SNAP["quizzes"])} quick-maths sets have records; {bad} with errors')
