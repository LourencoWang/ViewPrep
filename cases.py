"""Case studies: one original 30-minute case per track.

Imported by build_pages.py. The data comes from cases.json, written by the
assemble step from /root/vp2/cases/*.json. Each case is a static page so it can
be read, printed and found by search: the brief, the exhibits, then the steps,
each with a box for your own working (kept in this browser only), a hint and
the worked answer behind a fold, so you try before you look.
"""

import json
import os

HUB = "cases/"
# A figure: optional sign or currency, digits, then an optional unit.
_NUM = __import__("re").compile(r"^[\u2212+\-(]?[\u00a3$\u20ac]?[\d.,]+\)?\s?(%|x|p|m|bn|k|pp|yrs|years)?\)?$|^(n/a|\u2013|\u2014|-)$", __import__("re").I)

CSS = """
  .case-clock{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-2) var(--s-4);
    margin:0 0 var(--s-5);padding:var(--s-3) 0;background:var(--bg);border-bottom:1px solid var(--line);}
  .case-time{font-family:var(--mono);font-weight:500;font-size:1.375rem;letter-spacing:-.02em;font-variant-numeric:tabular-nums;min-width:4.5ch;}
  .case-time.is-over{color:var(--red);}
  .case-clock-note{font-size:var(--fs-sm);color:var(--ink-soft);margin:0 0 var(--s-5);max-width:66ch;}
  /* the workspace: exhibits on the left, your work on the right */
  .page > .case-clock:not(.site-header):not(.site-footer),
  .page > .case-ws:not(.site-header):not(.site-footer){max-width:none;}
  .case-ws{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--s-6);}
  .case-pane{min-width:0;}
  .case-pane > .case-h:first-child{margin-top:0;}
  .ws-switch{display:none;margin-left:auto;padding:2px;border:1px solid var(--line);border-radius:var(--r-input,8px);background:var(--surface-2);}
  .ws-switch button{all:unset;cursor:pointer;padding:var(--s-1) var(--s-3);min-height:2rem;display:inline-flex;align-items:center;
    border-radius:6px;font-size:var(--fs-sm);font-weight:600;color:var(--ink-soft);}
  .ws-switch button[aria-pressed="true"]{background:var(--bg);color:var(--ink-strong);box-shadow:0 0 0 1px var(--line);}
  .ws-switch button:focus-visible{outline:2px solid var(--focus);outline-offset:1px;}
  @media (min-width:1024px){
    .case-ws{grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--s-7);align-items:start;}
    .case-ex{position:sticky;top:var(--clock-h,4.25rem);max-height:calc(100vh - var(--clock-h,4.25rem));overflow:auto;
      padding:var(--s-1) var(--s-4) var(--s-6) 0;overscroll-behavior:contain;}
  }
  @media (max-width:1023px){
    .ws-switch{display:inline-flex;}
    .case-ws[data-show="ex"] .case-work,.case-ws[data-show="work"] .case-ex{display:none;}
  }
  .case-btn{all:unset;cursor:pointer;display:inline-flex;align-items:center;min-height:2.25rem;padding:0 var(--s-3);
    border:1px solid var(--line);border-radius:var(--r-1);font-size:var(--fs-sm);font-weight:600;color:var(--ink-strong);background:var(--bg);}
  .case-btn:hover{background:var(--hover);border-color:var(--ink-soft);}
  .case-btn:focus-visible{outline:2px solid var(--focus);outline-offset:2px;}
  .case-h{font-family:var(--display);font-weight:650;font-size:1.375rem;letter-spacing:-.02em;color:var(--ink-strong);
    margin:var(--s-7) 0 var(--s-4);padding-top:var(--s-4);border-top:1px solid var(--line);}
  .case-brief p{font-size:var(--fs-md);line-height:1.7;margin:0 0 var(--s-4);max-width:66ch;}
  .exhibit{margin:0 0 var(--s-6);}
  .exhibit h3{font-family:var(--display);font-weight:700;font-size:var(--fs-md);margin:0 0 var(--s-3);}
  .ex-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:var(--r-2);background:var(--surface);}
  .ex-wrap:focus-visible,.case-ex:focus-visible{outline:2px solid var(--focus);outline-offset:2px;}
  .ex-table{width:100%;border-collapse:collapse;font-size:var(--fs-sm);font-variant-numeric:tabular-nums;}
  .ex-table th,.ex-table td{padding:var(--s-2) var(--s-3);border-bottom:var(--rule);text-align:right;white-space:nowrap;}
  .ex-table th:first-child,.ex-table td:first-child{text-align:left;white-space:normal;min-width:10rem;}
  .ex-table .t{text-align:left;white-space:normal;}
  .ex-table thead th{font-size:var(--fs-xs);color:var(--ink-faint);font-weight:700;border-bottom:var(--rule-strong);}
  .ex-table tbody tr:last-child td{border-bottom:0;}
  .ex-text{margin:0;padding:var(--s-4) var(--s-5);border:1px solid var(--line);border-radius:var(--r-2);background:var(--surface);
    font-size:var(--fs-md);line-height:1.65;color:var(--ink);}
  .ex-note{font-size:var(--fs-xs);color:var(--ink-faint);margin:var(--s-2) 0 0;}
  .steps{list-style:none;margin:0;padding:0;counter-reset:step;}
  .step{counter-increment:step;background:var(--surface);border:1px solid var(--line);border-radius:var(--r-2);
    padding:var(--s-5);margin:0 0 var(--s-4);}
  .step-k{font-size:var(--fs-sm);font-weight:500;color:var(--ink-soft);margin:0 0 var(--s-2);}
  .step-q{font-family:var(--display);font-weight:600;font-size:var(--fs-lg);line-height:1.4;margin:0 0 var(--s-4);}
  .step textarea{display:block;width:100%;box-sizing:border-box;min-height:6.5rem;resize:vertical;padding:var(--s-3);
    font-family:var(--body);font-size:var(--fs-md);line-height:1.5;color:var(--ink);background:var(--bg);
    border:1px solid var(--line);border-radius:var(--r-1);margin:0 0 var(--s-3);}
  .step textarea:focus{outline:2px solid var(--focus);outline-offset:1px;border-color:var(--focus);}
  .step details{border-top:var(--rule);padding:var(--s-3) 0 0;margin-top:var(--s-3);}
  .step summary{cursor:pointer;font-size:var(--fs-sm);font-weight:700;color:var(--link);}
  .step summary:focus-visible{outline:2px solid var(--focus);outline-offset:2px;}
  .step-hint{font-size:var(--fs-md);color:var(--ink-soft);margin:var(--s-3) 0 0;}
  .step-sol{font-size:var(--fs-md);line-height:1.65;color:var(--ink);margin:var(--s-3) 0 0;}
  .step-sol p{margin:0 0 var(--s-2);}
  .step-sol .work{font-variant-numeric:tabular-nums;padding-left:var(--s-3);border-left:2px solid var(--line);color:var(--ink-soft);}
  .step-ans{margin:var(--s-3) 0 0;padding-top:var(--s-3);border-top:1px solid var(--line-soft);font-family:var(--display);font-weight:600;color:var(--ink-strong);}
  .case-mistakes{margin:0 0 var(--s-5);padding-left:1.15rem;max-width:66ch;}
  .case-mistakes li{margin:0 0 var(--s-2);line-height:1.65;}
  .case-debrief{font-size:var(--fs-md);line-height:1.7;max-width:66ch;}
  .case-decks a{color:var(--link);text-underline-offset:3px;}
  .case-list{list-style:none;margin:0 0 var(--s-7);padding:0;}
  .case-item{display:block;padding:var(--s-4) 0;border-bottom:var(--rule);text-decoration:none;color:inherit;}
  .case-item:first-child{border-top:var(--rule-strong);}
  .case-item-k{display:block;margin-bottom:var(--s-1);}
  .case-item-t{display:block;font-family:var(--display);font-weight:700;font-size:1.1875rem;line-height:1.3;color:var(--ink);}
  .case-item-s{display:block;font-size:var(--fs-sm);color:var(--ink-soft);line-height:1.5;margin-top:var(--s-1);}
  @media (hover:hover){ .case-item:hover .case-item-t{color:var(--link);} }
  .sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;}
  @media print{ .case-clock,.site-header,.site-footer,.cta-band,textarea{display:none;} .step details{display:block;}
    .case-ws{display:block;} .case-ws .case-ex,.case-ws .case-work{display:block !important;position:static;max-height:none;overflow:visible;} }
"""

JS = r"""
(function(){
  var KEY = 'vp-case-notes-v1', id = document.body.getAttribute('data-case');
  var store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch(e){}
  var mine = store[id] || {};
  Array.prototype.forEach.call(document.querySelectorAll('.step textarea'), function(t){
    var k = t.getAttribute('data-step');
    if (mine[k]) { t.value = mine[k]; }
    t.addEventListener('input', function(){
      mine[k] = t.value; store[id] = mine;
      try { localStorage.setItem(KEY, JSON.stringify(store)); } catch(e){}
    });
  });
  var ws = document.getElementById('case-ws'), clock = document.querySelector('.case-clock');
  if (ws) {
    var btns = document.querySelectorAll('.ws-switch button');
    var show = function(p, scroll){
      ws.setAttribute('data-show', p);
      Array.prototype.forEach.call(btns, function(b){ b.setAttribute('aria-pressed', b.getAttribute('data-pane') === p ? 'true' : 'false'); });
      var top = ws.getBoundingClientRect().top, ch = clock ? clock.offsetHeight : 0;
      if (scroll && top < ch) { window.scrollBy(0, top - ch - 8); }
    };
    Array.prototype.forEach.call(btns, function(b){ b.addEventListener('click', function(){ show(b.getAttribute('data-pane'), true); }); });
    show('ex', false);
    var setH = function(){ if (clock) { ws.style.setProperty('--clock-h', clock.offsetHeight + 'px'); } };
    setH(); window.addEventListener('resize', setH);
  }
  var out = document.getElementById('case-time'), go = document.getElementById('case-go'), rs = document.getElementById('case-reset');
  if (!out) { return; }
  var total = +out.getAttribute('data-s'), left = total, timer = null;
  function paint(){
    var a = Math.abs(left), m = Math.floor(a / 60), s = a % 60;
    out.textContent = (left < 0 ? '−' : '') + m + ':' + (s < 10 ? '0' : '') + s;
    out.classList.toggle('is-over', left < 0);
  }
  go.addEventListener('click', function(){
    if (timer) { clearInterval(timer); timer = null; go.textContent = 'Carry on'; return; }
    timer = setInterval(function(){ left--; paint(); }, 1000);
    go.textContent = 'Pause';
  });
  rs.addEventListener('click', function(){
    if (timer) { clearInterval(timer); timer = null; }
    left = total; paint(); go.textContent = 'Start the clock';
  });
  paint();
})();
"""


def load():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases.json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []


def _para(esc, text):
    return "".join(f"<p>{esc(p.strip())}</p>" for p in text.split("\n\n") if p.strip())


def _solution(esc, text):
    """Lines that carry working (an = sign or a ÷ × sign) are set as working;
    the rest as prose. Blank lines separate paragraphs."""
    out = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        work = ("=" in line or "÷" in line or "×" in line) and len(line) < 160
        out.append(f'<p class="work">{esc(line)}</p>' if work else f"<p>{esc(line)}</p>")
    return "".join(out)


# The search-result title for each case: the career and "case study" first,
# because that is what people type, then what the case is about. The page's
# own heading keeps the full case title.
SEARCH_TITLE = {
    "ibcase": "Investment banking case study: value a private company",
    "stcase": "Sales and trading case study: pitch a rates trade | ViewPrep",
    "pecase": "Private equity case study: paper LBO and IC view | ViewPrep",
    "pccase": "Private credit case study: size a unitranche loan | ViewPrep",
    "hfcase": "Hedge fund case study: long, short or pass | ViewPrep",
    "ercase": "Equity research case study: results day first take | ViewPrep",
    "amcase": "Asset management case study: endowment review | ViewPrep",
    "wmcase": "Wealth management case study: suitability report | ViewPrep",
}


def case_page(c, decks_by_id, track_name, esc, site, head, footer):
    title = SEARCH_TITLE.get(c["id"], f"{c['title']} | ViewPrep case study")
    desc = c["summary"]
    canonical = f"{site}/{HUB}{c['id']}.html"
    out = [head(title, desc, canonical, section="cases", track=c["track"], extra_css=CSS)
           .replace("<body>", f'<body data-case="{esc(c["id"])}">', 1)]
    out.append(f'  <p class="crumb"><a href="{site}/">ViewPrep</a> / <a href="{site}/{HUB}">Case studies</a> / '
               f'{esc(track_name[c["track"]])}</p>')
    out.append(f"  <h1>{esc(c['title'])}</h1>")
    out.append(f'  <p class="lede">{esc(c["summary"])}</p>')
    out.append('  <div class="meta-row">'
               f'<span>{esc(track_name[c["track"]])}</span><span>{c["minutes"]} minutes</span>'
               f'<span>{len(c["steps"])} steps</span><span>Free, no signup</span></div>')
    secs = c["minutes"] * 60
    out.append(f'  <div class="case-clock"><span class="case-time" id="case-time" data-s="{secs}">{c["minutes"]}:00</span>'
               '<button class="case-btn" id="case-go" type="button">Start the clock</button>'
               '<button class="case-btn" id="case-reset" type="button">Reset</button>'
               '<div class="ws-switch" role="group" aria-label="Show">'
               '<button type="button" data-pane="ex" aria-pressed="true" aria-controls="case-ex">Exhibits</button>'
               '<button type="button" data-pane="work" aria-pressed="false" aria-controls="case-work">Your work</button></div></div>')
    out.append('  <p class="case-clock-note">Read the brief and exhibits, then work each step before opening its answer.</p>')
    out.append('  <div class="case-ws" id="case-ws">')
    out.append('  <div class="case-pane case-ex" id="case-ex" tabindex="0" role="region" aria-label="Brief and exhibits">')
    out.append('  <h2 class="case-h">The brief</h2>')
    out.append(f'  <div class="case-brief">{_para(esc, c["brief"])}</div>')
    out.append('  <h2 class="case-h">Exhibits</h2>')
    for ex in c["exhibits"]:
        out.append('  <section class="exhibit">')
        out.append(f'    <h3>{esc(ex["title"])}</h3>')
        if ex["type"] == "table":
            # Words read left-aligned, figures right-aligned: a column is text
            # if any of its cells is not a figure.
            text_col = [any(v.strip() and not _NUM.match(v.strip()) for v in col)
                        for col in zip(*ex["rows"])]
            cls = lambda j: ' class="t"' if j and text_col[j] else ""
            head_row = "".join(f'<th scope="col"{cls(j)}>{esc(h)}</th>' for j, h in enumerate(ex["columns"]))
            rows = "".join("<tr>" + "".join(
                f'<td{cls(j)}>{esc(v)}</td>' for j, v in enumerate(r)) + "</tr>" for r in ex["rows"])
            out.append(f'    <div class="ex-wrap" tabindex="0" role="region" aria-label="{esc(ex["title"])}"><table class="ex-table"><thead><tr>{head_row}</tr></thead>'
                       f'<tbody>{rows}</tbody></table></div>')
        else:
            out.append(f'    <div class="ex-text">{_para(esc, ex["text"])}</div>')
        if ex.get("note"):
            out.append(f'    <p class="ex-note">{esc(ex["note"])}</p>')
        out.append("  </section>")
    out.append('  </div>')
    out.append('  <div class="case-pane case-work" id="case-work" aria-label="Your work">')
    out.append('  <h2 class="case-h">Your task</h2>')
    out.append('  <ol class="steps">')
    for i, st in enumerate(c["steps"]):
        out.append('    <li class="step">')
        out.append(f'      <p class="step-k">Step {i + 1} &middot; about {st["minutes"]} minutes</p>')
        out.append(f'      <p class="step-q">{esc(st["q"])}</p>')
        out.append(f'      <label class="sr-only" for="w-{i}">Your working for step {i + 1}</label>'
                   f'<textarea id="w-{i}" data-step="{i}" placeholder="Your working. Saved in this browser only."></textarea>')
        out.append(f'      <details><summary>Hint</summary><p class="step-hint">{esc(st["hint"])}</p></details>')
        out.append('      <details><summary>Worked answer</summary>'
                   f'<div class="step-sol">{_solution(esc, st["solution"])}</div>'
                   f'<p class="step-ans">{esc(st["answer"])}</p></details>')
        out.append("    </li>")
    out.append("  </ol>")
    out.append('  </div>')
    out.append('  </div>')
    out.append('  <h2 class="case-h">Common mistakes</h2>')
    out.append('  <ul class="case-mistakes">' + "".join(f"<li>{esc(m)}</li>" for m in c["mistakes"]) + "</ul>")
    out.append('  <h2 class="case-h">What a strong answer sounds like</h2>')
    out.append(f'  <div class="case-debrief">{_para(esc, c["debrief"])}</div>')
    links = [f'<a href="{site}/?deck={d}">{esc(decks_by_id[d]["name"])}</a>' for d in c.get("decks", []) if d in decks_by_id]
    if links:
        out.append(f'  <p class="case-decks">Practise the skills behind this case: {", ".join(links)}.</p>')
    out.append('  <div class="cta-band"><p>One case per track. Try another, or go back to the cards to '
               'shore up whatever slowed you down.</p>'
               f'<a class="btn" href="{site}/{HUB}">All case studies</a></div>')
    out.append(f"  <script>{JS}</script>")
    out.append(footer())
    return "\n".join(out)


def hub_page(cases, track_order, track_name, esc, site, head, footer):
    title = "Finance interview case studies | ViewPrep"
    desc = ("Free 30-minute finance interview case studies for banking, private equity, credit, hedge funds, "
            "research and wealth, with exhibits and worked answers.")
    out = [head(title, desc, f"{site}/{HUB}", section="cases", extra_css=CSS)]
    out.append(f'  <p class="crumb"><a href="{site}/">ViewPrep</a> / Case studies</p>')
    out.append("  <h1>Case studies</h1>")
    out.append('  <p class="lede">One original case per track, built like the 30-minute exercises used at '
               "assessment centres and in final-round interviews. Read the brief and the exhibits, work each "
               "step yourself, then compare with the worked answer and the mistakes candidates usually make.</p>")
    out.append('  <ul class="case-list">')
    by_track = {c["track"]: c for c in cases}
    for t in track_order:
        c = by_track.get(t)
        if not c:
            continue
        out.append(f'    <li><a class="case-item" href="{site}/{HUB}{c["id"]}.html">'
                   f'<span class="case-item-k vp-label">{esc(track_name[t])} &middot; {c["minutes"]} minutes</span>'
                   f'<span class="case-item-t">{esc(c["title"])}</span>'
                   f'<span class="case-item-s">{esc(c["summary"])}</span></a></li>')
    out.append("  </ul>")
    out.append(footer())
    return "\n".join(out)
