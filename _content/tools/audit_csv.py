"""Write the per-item audit files from the records.

Usage: python3 tools/audit_csv.py

Writes, under _content/audit/:
  card_audit.csv      one row per original flashcard (2,000 rows)
  written_audit.csv   one row per original written question
  quiz_audit.csv      one row per original quick-maths question
  new_items.csv       every card and written question added during the audit
and prints the classification counts, checking that they reconcile with the
original inventory.
"""
import csv, json, os, glob, collections
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f'{V2}/audit'
SNAP = json.load(open(f'{A}/original.json', encoding='utf-8'))
REC = {}
for f in glob.glob(f'{A}/records/*.json'):
    REC[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8'))
ORDER = ['KEEP', 'REFINE', 'REWRITE', 'MERGE', 'MOVE', 'REMOVE', 'REPLACE']


def career_of(deck):
    for pre, c in (('ib', 'Investment Banking'), ('st', 'Sales & Trading'), ('pe', 'Private Equity'),
                   ('pc', 'Private Credit'), ('hf', 'Hedge Funds'), ('er', 'Equity Research'),
                   ('am', 'Asset Management'), ('wm', 'Wealth Management')):
        if deck.startswith(pre): return c
    return REC.get(deck, {}).get('career', '')


def main():
    cards, tests, missing = [], [], []
    by_career = collections.defaultdict(collections.Counter)
    for deck, d in SNAP['decks'].items():
        R = REC.get(deck)
        if not R:
            missing.append(deck); continue
        rc = {r['id']: r for r in R['cards']}
        car = R.get('career') or career_of(deck)
        for c in d['cards']:
            r = rc.get(c['id'], {})
            cards.append({'deck': deck, 'career': car, 'id': c['id'], 'original_question': c['q'],
                          'class': r.get('class', ''), 'outcome_id': r.get('outcome_id') or '',
                          'moved_to': r.get('moved_to') or '', 'revised_question': r.get('revised_q') or '',
                          'reason': r.get('reason', ''), 'accuracy_fix': r.get('accuracy_fix') or '',
                          'verification': r.get('verification', '')})
            by_career[car][r.get('class', '?')] += 1
        rt = {r['id']: r for r in R['tests']}
        for q in d['test']:
            r = rt.get(q['id'], {})
            tests.append({'deck': deck, 'career': car, 'id': q['id'], 'original_question': q['q'],
                          'class': r.get('class', ''), 'outcome_id': r.get('outcome_id') or '',
                          'revised_question': r.get('revised_q') or '', 'reason': r.get('reason', '')})
    quiz = []
    for qid, qz in SNAP.get('quizzes', {}).items():
        R = REC.get(qid)
        rq = {r['id']: r for r in (R or {}).get('questions', [])}
        for q in qz['questions']:
            r = rq.get(q['id'], {})
            quiz.append({'quiz': qid, 'id': q['id'], 'original_question': q['q'], 'class': r.get('class', ''),
                         'reason': r.get('reason', ''), 'accuracy_fix': r.get('accuracy_fix') or '',
                         'verification': r.get('verification', '')})
    new = []
    for deck, R in sorted(REC.items()):
        for n in R.get('new_cards', []) or []:
            new.append({'deck': deck, 'kind': 'card', 'id': n['id'], 'question': n['q'], 'why': n.get('why', '')})
        for n in R.get('new_tests', []) or []:
            new.append({'deck': deck, 'kind': 'written', 'id': n['id'], 'question': n['q'], 'why': n.get('why', '')})

    def write(name, rows):
        if not rows: return
        with open(f'{A}/{name}', 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
    write('card_audit.csv', cards); write('written_audit.csv', tests)
    write('quiz_audit.csv', quiz); write('new_items.csv', new)

    tot = collections.Counter(r['class'] for r in cards)
    n_orig = sum(len(d['cards']) for d in SNAP['decks'].values())
    print(f'cards: {len(cards)} rows of {n_orig} original; missing records: {missing or "none"}')
    print('  ' + ', '.join(f'{k} {tot[k]}' for k in ORDER) + f'  (sum {sum(tot[k] for k in ORDER)})')
    for car, c in sorted(by_career.items()):
        print(f'  {car:20s} ' + ' '.join(f'{k[:3]} {c[k]:3d}' for k in ORDER) + f'  = {sum(c.values())}')
    tt = collections.Counter(r['class'] for r in tests)
    print(f'written: {len(tests)} rows; ' + ', '.join(f'{k} {tt[k]}' for k in ORDER if tt[k]))
    qq = collections.Counter(r['class'] for r in quiz)
    print(f'quick maths: {len(quiz)} rows; ' + ', '.join(f'{k} {qq[k]}' for k in ORDER if qq[k]) +
          (f', unreviewed {qq[""]}' if qq[''] else ''))
    print(f'new: {sum(1 for n in new if n["kind"] == "card")} cards, {sum(1 for n in new if n["kind"] == "written")} written questions')


if __name__ == '__main__':
    main()
