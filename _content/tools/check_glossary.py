"""Check the curated glossary, _content/glossary.json.

Usage: python3 tools/check_glossary.py

Each entry: {"term", "definition", "decks": [live deck ids], "aliases": [], "old_slugs": []}.
Prints ERROR and WARN lines, then a summary of how the old auto-built glossary's anchors
are covered (every old anchor should still land on a term, unless deliberately dropped).
"""
import json, os, re, sys
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = json.load(open(f'{V2}/topics.json', encoding='utf-8'))
LIVE = {('ib' + t['id'] if tr == 'ib' else t['id']) for tr in TOP for t in TOP[tr]['topics']}
OLD = json.load(open(f'{V2}/audit/glossary_old.json', encoding='utf-8'))
US = re.compile(r'\b(analyz|organiz|realiz|recogniz|capitaliz|amortiz|optimiz|minimiz|maximiz|prioritiz|'
                r'behavior|favor|labor|center|defense|license[ds]? (?:to)|fulfill\b|program\b(?! trading)|'
                r'catalog\b|modeling|modeled|traveled|canceled)', re.I)
FILLER = re.compile(r'\b(crucial|pivotal|delve|landscape|robust|leverag(?:e|es|ing) (?:the|your)|'
                    r'in today\'s|it is important to note|plays a (?:key|vital|crucial) role)\b', re.I)


def slug(t): return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')


def main():
    path = f'{V2}/glossary.json'
    G = json.load(open(path, encoding='utf-8'))
    err = warn = 0
    def E(m):
        nonlocal err; err += 1; print('ERROR', m)
    def W(m):
        nonlocal warn; warn += 1; print('WARN ', m)
    seen, anchors = {}, {}
    for e in G:
        t = e.get('term', '')
        if not t or not e.get('definition'): E(f'entry needs term and definition: {e}'); continue
        k = t.lower()
        if k in seen: E(f'duplicate term {t!r}')
        seen[k] = e
        for f in e:
            if f not in ('term', 'definition', 'decks', 'aliases', 'old_slugs'): E(f'{t}: unknown field {f!r}')
        d = e['definition']
        n = len(d.split())
        if n < 8: W(f'{t}: definition only {n} words')
        if n > 60: E(f'{t}: definition {n} words (max 60)')
        if d.lower().startswith(k + ' is ') or d.lower().startswith('the ' + k + ' is '):
            W(f'{t}: definition restates the term; start with what it is')
        if US.search(d): W(f'{t}: American spelling? {US.search(d).group(0)!r}')
        if FILLER.search(d): W(f'{t}: filler phrasing {FILLER.search(d).group(0)!r}')
        decks = e.get('decks', [])
        if not decks: W(f'{t}: no deck linked')
        if len(decks) > 3: E(f'{t}: link at most three decks')
        for x in decks:
            if x not in LIVE: E(f'{t}: unknown deck {x!r}')
        for s in [slug(t)] + e.get('old_slugs', []):
            if s in anchors and anchors[s] != t: E(f'anchor {s!r} used by both {anchors[s]!r} and {t!r}')
            anchors[s] = t
    old = {o['slug']: o['term'] for o in OLD}
    lost = [f'{s} ({old[s]})' for s in old if s not in anchors]
    print(f'{len(G)} terms; {err} errors, {warn} warnings; '
          f'{len(old) - len(lost)}/{len(old)} old anchors still land on a term')
    if lost: print('Old anchors with no term (dropped on purpose?):', ', '.join(lost))
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
