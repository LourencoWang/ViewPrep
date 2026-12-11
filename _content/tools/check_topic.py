"""Validate one ViewPrep v2 topic file and its diagrams.

Usage: python3 check_topic.py <topic.json> [--quiet]
Prints ERROR / WARN lines, then OK if there are no errors.
"""
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diagrams as D

NS = {k: getattr(D, k) for k in ('formula', 'bars', 'hbars', 'flow', 'waterfall', 'table', 'spectrum', 'pyramid', 'line', 'split', 'ranges')}
LEVELS = {'beginner', 'intermediate', 'advanced'}
# real firms that must not appear (non-exhaustive) and leftovers of old invented names
FIRMS = r'Goldman|Morgan Stanley|J\.?P\.? ?Morgan|Barclays|HSBC|Lazard|Rothschild|Evercore|Citi(group|bank)?\b|UBS|Deutsche Bank|BNP|Blackstone|KKR|Carlyle|Apollo|Ares|Blue Owl|Citadel|Bridgewater|Millennium|Point72|BlackRock|Vanguard|Fidelity|Schroders|Amazon|Apple|Google|Microsoft|Tesla|Netflix|Nvidia|Meta\b|Coca|Unilever|Tesco|Calder|Halstead|Windmere|Harlow|Bramwell|Ferrow|Redhill'
ROLE_OK = {'Capital Markets', 'Capital Asset', 'Private Equity', 'Private Credit', 'Hedge Fund'}

errors, warns = [], []

# Idea matching, kept identical to normText/ideaHit in index.html: lower-case, every
# run of characters other than a-z 0-9 % becomes one space; an item hits when it
# appears at the start of a word (so 'covenant' also catches 'covenants').
def norm_text(s):
    s = s.lower().replace('\u2019', "'").replace("'", '')
    return re.sub(r'[^a-z0-9%]+', ' ', s).strip()
def idea_hit(hay, match):
    return any(all((' ' + norm_text(x)) in hay for x in alt) for alt in match)
GENERIC = {'bank', 'banks', 'debt', 'loan', 'loans', 'company', 'business', 'value', 'cash', 'money', 'risk', 'price', 'market', 'equity', 'return', 'returns', 'fund', 'funds', 'rate', 'rates', 'cost', 'costs', 'profit', 'growth', 'the', 'and', 'investor', 'investors', 'lender', 'lenders'}
def E(m): errors.append(m)
def W(m): warns.append(m)

path = sys.argv[1]
try:
    T = json.load(open(path, encoding='utf-8'))
except Exception as ex:
    print('ERROR cannot parse JSON:', ex); sys.exit(1)

QUIZ = '--quiz' in sys.argv
for k in (('id', 'name', 'description', 'intro', 'track', 'cards') if QUIZ else ('id', 'tag', 'name', 'description', 'intro', 'track', 'level', 'cards', 'test')):
    if k not in T: E(f'topic missing field {k!r}')
if not QUIZ and T.get('level') not in LEVELS: E(f'level must be one of {sorted(LEVELS)}')
if len(T.get('tag', '')) > 20: W('tag longer than 20 chars')
if len(T.get('description', '')) > 130: W(f'description is {len(T.get("description",""))} chars (aim <= 110)')
iw = len(T.get('intro', '').split())
if not 50 <= iw <= 240: W(f'intro is {iw} words (aim 70-200)')
cards = T.get('cards', [])
if QUIZ:
    if not 8 <= len(cards) <= 18: E(f'{len(cards)} questions (quick maths sets have 8-18)')
    for i, c in enumerate(cards, 1):
        if 'choices' not in c: E(f'card {i}: every quick maths question must be multiple choice')
elif not 6 <= len(cards) <= 50: E(f'{len(cards)} cards (a topic has 6-50; size it to what the topic deserves, no quota)')

def text_checks(where, s):
    if re.search(FIRMS, s): E(f'{where}: names a real or old invented company: {re.search(FIRMS, s).group(0)!r}')
    for m in re.finditer(r'\b([A-Z][a-z]+(?: [A-Z][a-z]+)?) (Ltd|plc|PLC|Inc|Holdings|Group|LLP|Partners)\b', s):
        if m.group(0) not in ROLE_OK: E(f'{where}: looks like a company name: {m.group(0)!r}')
    if '!' in s: W(f'{where}: exclamation mark')
    if re.search(r'\b(modeling|amortization|organization|favor|color|analyze|recognize|capitalize)\b', s): W(f'{where}: American spelling')
    m = re.search(r"\b(crucial(ly)?|plays? a (vital|key|crucial) role|it is (important|worth) (to note|noting)|in summary|ultimately,|in today's|delve|navigat(e|ing) the|landscape|robust|seamless(ly)?|leverag(e|es|ing) (its|their) )", s, re.I)
    if m: W(f'{where}: filler phrasing {m.group(0)!r}')

seen = set(); n_diag = 0; n_mcq = 0; ids_seen = set()
svgs = []
for i, c in enumerate(cards, 1):
    w = f'card {i}'
    for k in ('q', 'takeaway', 'a'):
        if not isinstance(c.get(k), str) or not c[k].strip(): E(f'{w}: missing {k}')
    extra = set(c) - {'id', 'q', 'takeaway', 'a', 'diagram', 'choices', 'answer', 'points', 'image'}
    cid = c.get('id', '')
    if not re.fullmatch(r'[a-z0-9]+\.(\d{2}|n\d+)', str(cid)): E(f'{w}: id {cid!r} must be an original id like deck.07 or a new one like deck.n3')
    elif cid in ids_seen: E(f'{w}: duplicate id {cid}')
    ids_seen.add(cid)
    if extra: E(f'{w}: unknown fields {sorted(extra)}')
    q, t, a = c.get('q', ''), c.get('takeaway', ''), c.get('a', '')
    if len(q) > 240: E(f'{w}: question is {len(q)} chars (max ~200)')
    elif len(q) > 200: W(f'{w}: question is {len(q)} chars (aim <= 200)')
    if len(t) > 190: E(f'{w}: takeaway is {len(t)} chars (max ~170)')
    aw = len(a.split())
    if aw < 20: E(f'{w}: full explanation only {aw} words (min 20)')
    elif aw > 280: E(f'{w}: full explanation is {aw} words (max ~250)')
    elif aw > 250: W(f'{w}: full explanation is {aw} words (aim to stay under 250)')
    if re.match(r'^(Your (MD|VP|associate|boss)|In a meeting|On a call|Before a)', q): E(f'{w}: scene-setting in the question')
    key = re.sub(r'\W+', ' ', q.lower()).strip()
    if key in seen: E(f'{w}: duplicate question')
    seen.add(key)
    for k in ('q', 'takeaway', 'a'): text_checks(f'{w} {k}', c.get(k, ''))
    pts = c.get('points')
    if pts is None or pts == []:
        pass   # optional: only where distinct, sayable points add something
    elif not (isinstance(pts, list) and 1 <= len(pts) <= 4 and all(isinstance(x, str) and x.strip() for x in pts)):
        E(f'{w}: points must be 1-4 non-empty strings (or omitted)')
    else:
        for x in pts:
            text_checks(f'{w} point', x)
            if len(x.split()) > 22: E(f'{w}: a point is {len(x.split())} words (max 20)')
        tw = sum(len(x.split()) for x in pts)
        if tw > 65: E(f'{w}: points total {tw} words (max 60)')
        if any(x.strip() == t.strip() for x in pts): E(f'{w}: a point repeats the takeaway')
    if 'choices' in c or 'answer' in c:
        n_mcq += 1
        ch = c.get('choices')
        if not (isinstance(ch, list) and len(ch) == 4 and all(isinstance(x, str) and x.strip() for x in ch)): E(f'{w}: choices must be 4 non-empty strings')
        elif len(set(ch)) < 4: E(f'{w}: duplicate choices')
        elif max(len(x) for x in ch) > 48: W(f'{w}: a choice is over 48 chars')
        if not (isinstance(c.get('answer'), int) and 0 <= c['answer'] < 4): E(f'{w}: answer must be an index 0-3')
    if c.get('diagram'):
        n_diag += 1
        try:
            svg = eval(c['diagram'], {'__builtins__': {}}, NS)
            assert isinstance(svg, str) and svg.startswith('<svg')
            svgs.append((i, svg))
        except Exception as ex:
            E(f'{w}: diagram does not render: {type(ex).__name__}: {ex}')
if cards:
    share = n_diag / len(cards)
    if share < .2 and not QUIZ: W(f'only {n_diag}/{len(cards)} cards have a diagram (use them where a picture genuinely helps)')
    if share > .75 and not QUIZ: W(f'{n_diag}/{len(cards)} cards have a diagram; keep them to where they help')

ans = [c['answer'] for c in cards if isinstance(c.get('answer'), int)]
if len(ans) >= 3 and len(set(ans)) == 1: E(f'every multiple-choice answer is option {ans[0]}: vary the position of the right answer')
tests = T.get('test', [])
if not QUIZ and not 3 <= len(tests) <= 7: E(f'test must have 3-7 written questions (has {len(tests)})')
tids = set()
for j, tq in enumerate(tests, 1):
    tid = tq.get('id', '')
    if not re.fullmatch(r'[a-z0-9]+\.(t\d+|tn\d+)', str(tid)): E(f'test {j}: id {tid!r} must be like deck.t2 (original) or deck.tn1 (new)')
    elif tid in tids: E(f'test {j}: duplicate id')
    tids.add(tid)
    extra = set(tq) - {'id', 'q', 'a', 'key', 'ideas'}
    if extra: E(f'test {j}: unknown fields {sorted(extra)}')
for j, tq in enumerate(tests, 1):
    w = f'test {j}'
    if not tq.get('q') or not tq.get('a'): E(f'{w}: needs q and a')
    key = tq.get('key', [])
    if not (isinstance(key, list) and len(key) == 4): E(f'{w}: key must be exactly 4 terms')
    for term in key if isinstance(key, list) else []:
        if term.lower() not in tq.get('a', '').lower(): E(f'{w}: key term {term!r} does not appear verbatim in its answer')
    ideas = tq.get('ideas')
    if ideas is None:
        (E if '--points' in sys.argv else W)(f'{w}: no idea checklist yet')
    elif not (isinstance(ideas, list) and 3 <= len(ideas) <= 4):
        E(f'{w}: ideas must be a list of 3-4')
    else:
        hay = ' ' + norm_text(tq.get('a', '')) + ' '
        for k, it in enumerate(ideas, 1):
            iw = f'{w} idea {k}'
            if not (isinstance(it, dict) and set(it) == {'idea', 'match'}): E(f'{iw}: needs exactly idea and match'); continue
            if not isinstance(it['idea'], str) or not it['idea'].strip(): E(f'{iw}: empty idea'); continue
            if len(it['idea'].split()) > 24: E(f'{iw}: idea is {len(it["idea"].split())} words (max 22)')
            text_checks(iw, it['idea'])
            m = it['match']
            if not (isinstance(m, list) and 2 <= len(m) <= 10 and all(isinstance(alt, list) and 1 <= len(alt) <= 3 and all(isinstance(x, str) and norm_text(x) for x in alt) for alt in m)):
                E(f'{iw}: match must be 2-10 alternatives, each a list of 1-3 non-empty strings'); continue
            for alt in m:
                if len(alt) == 1 and norm_text(alt[0]) in GENERIC: E(f'{iw}: {alt[0]!r} alone is too generic to show the idea')
                for x in alt:
                    if len(norm_text(x)) < 3: E(f'{iw}: match item {x!r} is too short')
            if not idea_hit(hay, m): E(f'{iw}: no match alternative fires on the model answer')
    aw = len(tq.get('a', '').split())
    if not 40 <= aw <= 170: W(f'{w}: model answer is {aw} words (aim 60-140)')
    text_checks(w, tq.get('q', '') + ' ' + tq.get('a', ''))
for k in ('name', 'description', 'intro'): text_checks(k, T.get(k, ''))

# ---- render diagrams in a browser and measure them ----
CHECK = r"""
(svg) => {
  const rgb = s => { const m = s.match(/[\d.]+/g); return m ? m.slice(0,4).map(Number) : null; };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4); };
                     return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x,y)+.05)/(Math.min(x,y)+.05); };
  const blend = (fg, bg) => { const a = fg.length > 3 ? fg[3] : 1; return [0,1,2].map(i => fg[i]*a + bg[i]*(1-a)); };
  const surface = rgb(getComputedStyle(document.getElementById('box')).backgroundColor);
  const S = svg.getBoundingClientRect(), sc = S.width / svg.viewBox.baseVal.width;
  const shapes = [...svg.querySelectorAll('rect,circle,ellipse,polygon,path')];
  const texts = [...svg.querySelectorAll('text')].filter(t => t.textContent.trim());
  const r = {outside: [], overlap: [], spill: [], contrast: [], shapeout: []};
  const boxes = texts.map(t => ({t, b: t.getBoundingClientRect(), s: t.textContent.trim().slice(0, 30)}));
  for (const sh of shapes) { const q = sh.getBoundingClientRect();
    const o = Math.max(S.left - q.left, q.right - S.right, S.top - q.top, q.bottom - S.bottom) / sc;
    if (o > 2) r.shapeout.push(sh.tagName + ' (' + o.toFixed(0) + ')'); }
  for (const {t, b, s} of boxes) {
    const o = Math.max(S.left - b.left, b.right - S.right, S.top - b.top, b.bottom - S.bottom) / sc;
    if (o > 1.5) r.outside.push(s + ' (' + o.toFixed(0) + ')');
    const cx = (b.left + b.right) / 2, cy = (b.top + b.bottom) / 2;
    let behind = null, area = 1e12;
    for (const sh of shapes) {
      const q = sh.getBoundingClientRect(), cs = getComputedStyle(sh);
      if (cs.fill === 'none' || !rgb(cs.fill) || parseFloat(cs.fillOpacity) < .05 || parseFloat(cs.opacity) < .05) continue;
      if (cx < q.left || cx > q.right || cy < q.top || cy > q.bottom) continue;
      const a = q.width * q.height; if (a < area && a > b.width * b.height * .6) { area = a; behind = {sh, q, cs}; }
    }
    if (behind && behind.sh.tagName === 'rect') {
      const sp = Math.max(behind.q.left - b.left, b.right - behind.q.right) / sc;
      if (sp > 1.5) r.spill.push(s + ' (' + sp.toFixed(0) + ')');
    }
    let bg = surface;
    if (behind) { const f = rgb(behind.cs.fill); f[3] = (f[3] ?? 1) * parseFloat(behind.cs.fillOpacity || 1) * parseFloat(behind.cs.opacity || 1); bg = blend(f, surface); }
    const fc = rgb(getComputedStyle(t).fill); if (!fc) continue;
    fc[3] = (fc[3] ?? 1) * parseFloat(getComputedStyle(t).fillOpacity || 1);
    const k = ratio(blend(fc, bg), bg); if (k < 3) r.contrast.push(s + ' ' + k.toFixed(2) + ':1');
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i].b, b = boxes[j].b;
    const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if (w > 1.5 * sc && h > 2 * sc) r.overlap.push('"' + boxes[i].s + '" / "' + boxes[j].s + '"');
  }
  return r;
}
"""
if svgs:
    try:
        from playwright.sync_api import sync_playwright
        vp = open(os.path.join(HERE, 'vp.css'), encoding='utf-8').read()
        page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{vp}
body{{background:var(--bg);margin:0;padding:24px;}}#box{{width:608px;padding:24px;background:var(--surface);}}
.face-diagram svg{{display:block;width:100%;height:auto;}}</style></head><body><div id="box"></div></body></html>"""
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(viewport={'width': 720, 'height': 900}); pg.set_content(page)
            for theme in ('light', 'dark'):
                if theme == 'dark': pg.evaluate("document.documentElement.setAttribute('data-theme','dark')")
                for i, svg in svgs:
                    pg.evaluate("(h)=>{document.getElementById('box').innerHTML='<div class=\"face-diagram\">'+h+'</div>'}", svg)
                    r = pg.locator('#box svg').evaluate(CHECK)
                    w = f'card {i} diagram'
                    if theme == 'light':
                        for x in r['outside']: E(f'{w}: text runs outside the frame: {x}')
                        for x in r['shapeout']: E(f'{w}: a shape runs outside the frame: {x}')
                        for x in r['overlap']: E(f'{w}: labels overlap: {x}')
                        for x in r['spill']: E(f'{w}: label wider than its box: {x}')
                    for x in r['contrast']: E(f'{w}: low contrast in {theme} mode: {x}')
            b.close()
    except ImportError:
        W('playwright not available: diagrams rendered but not measured')

for m in errors: print('ERROR', m)
if '--quiet' not in sys.argv:
    for m in warns: print('WARN ', m)
print(f'{len(cards)} cards, {n_diag} diagrams, {n_mcq} multiple choice, {len(tests)} test questions')
print('OK' if not errors else f'{len(errors)} ERROR(S)')
sys.exit(1 if errors else 0)
