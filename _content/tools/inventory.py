"""Print the content inventory from the generated site data (run assemble_v2.py first).

Usage: python3 tools/inventory.py            current inventory, as a markdown table
       python3 tools/inventory.py --compare  current against the baseline in audit/BASELINE.md
"""
import json, os, re, sys, collections
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(V2)
ORDER = ['ib', 'st', 'pe', 'pc', 'hf', 'er', 'awm', 'wm']


def load(name): return json.load(open(f'{REPO}/{name}', encoding='utf-8'))


def current():
    decks, bank, quizzes = load('decks.json'), load('testbank.json'), load('quizzes.json')
    chains, ess = load('chains.json'), load('essentials.json')
    cases = load('cases.json')
    row = {t: collections.Counter() for t in ORDER}
    for d in decks:
        r = row[d['track']]
        r['topics'] += 1; r['cards'] += len(d['cards'])
        r['mcq'] += sum(1 for c in d['cards'] if 'choices' in c)
        r['written'] += len(bank.get(d['id'], []))
        r['diagrams'] += sum(1 for c in d['cards'] if c.get('image'))
        r['points'] += sum(1 for c in d['cards'] if c.get('points'))
    for q in quizzes: row[q['track']]['quick'] += len(q['questions'])
    for t, v in chains.items(): row[t]['drills'] += len(v); row[t]['steps'] += sum(len(c['steps']) for c in v)
    for t, v in ess.items():
        if t in row: row[t]['essentials'] += len(v['steps'])
    for c in cases: row[c.get('track', '?')]['case'] += 1 if c.get('track') in row else 0
    g = os.path.join(V2, 'glossary.json')
    gl = len(json.load(open(g, encoding='utf-8'))) if os.path.exists(g) else None
    return row, gl


def baseline():
    txt = open(f'{V2}/audit/BASELINE.md', encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^\| (\w+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$', txt, re.M):
        t = m.group(1)
        out[t] = dict(zip(['topics', 'cards', 'mcq', 'written', 'quick', 'drills', 'case'], map(int, m.groups()[1:])))
    return out


def main():
    row, gl = current()
    cols = [('topics', 'Topics'), ('cards', 'Flashcards'), ('mcq', 'of which multiple choice'),
            ('written', 'Written questions'), ('quick', 'Quick maths'), ('drills', 'Interview drills'),
            ('essentials', 'Essential questions'), ('case', 'Case')]
    base = baseline() if '--compare' in sys.argv else None
    print('| Career | ' + ' | '.join(h for _, h in cols) + ' |')
    print('|---' * (len(cols) + 1) + '|')
    tot = collections.Counter()
    for t in ORDER:
        r = row[t]; tot.update(r)
        cells = []
        for k, _ in cols:
            v = r[k]
            if base and k in base.get(t, {}): cells.append(f'{base[t][k]} → {v}')
            else: cells.append(str(v))
        print(f'| {t} | ' + ' | '.join(cells) + ' |')
    cells = []
    for k, _ in cols:
        b = sum(base[t][k] for t in ORDER if base and k in base.get(t, {})) if base else None
        cells.append(f'{b} → {tot[k]}' if base and b else str(tot[k]))
    print('| **Total** | ' + ' | '.join(cells) + ' |')
    print(f'\nDrill steps: {tot["steps"]}. Cards with diagrams: {tot["diagrams"]}. '
          f'Cards with key points: {tot["points"]}. Glossary terms: {gl if gl is not None else "auto"}.')


if __name__ == '__main__':
    main()
