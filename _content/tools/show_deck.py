"""Print an existing ViewPrep deck as plain text (no SVG). Usage: python3 show_deck.py <deck_id> [...]"""
import json, sys
D = {d['id']: d for d in json.load(open('/home/user/ViewPrep/decks.json', encoding='utf-8'))}
for k in sys.argv[1:]:
    d = D.get(k)
    if not d: print(f'(no deck {k!r})'); continue
    print(f'=== {k}: {d["name"]} ({d["level"]}, {len(d["cards"])} cards)')
    for i, c in enumerate(d['cards'], 1):
        print(f'\n[{i}] Q: {c["q"]}')
        if c.get('choices'): print('    choices:', c['choices'], 'answer:', c['answer'])
        print(f'    TAKEAWAY: {c["takeaway"]}\n    A: {c["a"]}' + ('\n    (has a diagram)' if c.get('image') else ''))
