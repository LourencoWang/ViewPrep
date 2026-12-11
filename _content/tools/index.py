"""List every current card (id, question, short answer) for one or more careers, or all.

Usage: python3 tools/index.py ib            # one career
       python3 tools/index.py all --q       # every career, questions only
Reads the source files in _content/out, so it shows edits as soon as they are saved.
Use it to spot cards in other topics that already test what you are writing."""
import json, sys, os
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(f'{V2}/topics.json', encoding='utf-8'))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
tracks = ['ib', 'st', 'pe', 'pc', 'hf', 'er', 'awm', 'wm'] if (not args or args[0] == 'all') else args
for tr in tracks:
    for t in T[tr]['topics']:
        d = json.load(open(f'{V2}/out/{tr}/{t["id"]}.json', encoding='utf-8'))
        print(f'== {tr} / {t["id"]}: {d["name"]} ({d["level"]}, {len(d["cards"])} cards)')
        for c in d['cards']:
            print(f'  {c["id"]}  {c["q"]}' + ('' if '--q' in sys.argv else f'\n      -> {c["takeaway"]}'))
