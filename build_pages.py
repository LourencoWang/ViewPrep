#!/usr/bin/env python3
"""
Generate crawlable static pages for ViewPrep from decks.json.

Why this exists: the site is a single page that loads all 400 cards from JSON with
JavaScript. Google therefore indexes one page instead of 400, and AI answer engines
(GPTBot, ClaudeBot, PerplexityBot) see nothing at all, because they read raw HTML and
do not run JavaScript. These pages put the same content in plain HTML.

They are not doorway pages: each one is a genuinely readable reference version of a
deck, linked both ways with the interactive study tool.

Run from the repo root:   python3 build_pages.py
Re-run after any decks.json change.
"""

import json
import re
import legal_pages
import calculators
import careers
import drills
import market_making
import cases
import os
import html
import datetime

SITE = "https://viewprep.net"
OUT_DIR = "decks"

TRACK_NAME = {"ib": "Investment banking", "st": "Sales and trading", "pe": "Private equity", "pc": "Private credit",
              "hf": "Hedge funds", "er": "Equity research", "awm": "Asset management", "wm": "Wealth management",
              "consulting": "Consulting"}
TRACK_ORDER = ["ib", "st", "pe", "pc", "hf", "er", "awm", "wm"]

# ------------------------------------------------------------------ search ---
# How people actually search for each topic. A deck page's title, heading and
# description are built from this, so the words in the search result match the
# words typed into the search box ("DCF interview questions", not "DCF
# flashcards"). Where a topic name is generic ("Fit and motivation", "Due
# diligence", "Valuation") the career goes in front, so no two pages share a
# title and each one says which interview it is for.
SEARCH_PHRASE = {
    "ibaccounting": "IB accounting", "ibthreestatement": "three-statement model",
    "ibevbridge": "enterprise value", "ibcomps": "trading comps", "ibprecedents": "precedent transactions",
    "ibdcf": "DCF", "iblbo": "LBO", "ibmna": "M&A and accretion/dilution", "ibdealprocess": "IB deal process",
    "ibexcel": "pitch book and Excel", "ibecm": "ECM", "ibdcm": "DCM and leveraged finance",
    "ibrx": "restructuring", "ibadvacc": "advanced accounting", "ibfig": "FIG",
    "ibsectors": "sector valuation", "ibspecial": "sum-of-the-parts and carve-out",
    "ibmarkets": "IB markets and economy", "ibfit": "investment banking fit",
    "stdesk": "sales and trading desk", "stmacro": "sales and trading macro", "stbonds": "bond maths",
    "strates": "rates and yield curve", "stfx": "FX", "stequities": "equity derivatives",
    "stoptions": "options and Greeks", "stcredit": "credit trading", "stcommod": "commodities trading",
    "stpitch": "pitch-a-trade", "stmaths": "trading mental maths", "stfit": "sales and trading fit",
    "stvol": "volatility trading", "stswaps": "swaps and repo", "stprob": "trading probability",
    "stsales": "institutional sales",
    "pelbo": "paper LBO", "peirr": "IRR and MOIC", "pevaluation": "private equity valuation",
    "pedebt": "LBO debt financing", "pediligence": "private equity due diligence",
    "pethesis": "private equity investment thesis", "pesourcing": "private equity deal sourcing",
    "pevalue": "private equity value creation", "pemonitoring": "private equity portfolio monitoring",
    "peexits": "private equity exits", "pefit": "private equity fit",
    "pcanalysis": "credit analysis", "pccashflow": "debt capacity", "pcratios": "leverage and coverage ratio",
    "pcstructure": "capital structure", "pccovenants": "covenant", "pcterms": "loan terms and documentation",
    "pcdirect": "direct lending", "pcrecovery": "recovery analysis", "pcdiligence": "private credit due diligence",
    "pcmemos": "credit memo", "pcfit": "private credit fit",
    "hfstrategies": "hedge fund strategies", "hfmodelling": "hedge fund modelling",
    "hfvaluation": "hedge fund valuation", "hfpitch": "hedge fund stock pitch",
    "hfcatalysts": "hedge fund catalyst", "hfshort": "short selling", "hfmacro": "hedge fund macro",
    "hfrisk": "hedge fund risk management", "hfsizing": "position sizing",
    "hfperformance": "hedge fund performance", "hffit": "hedge fund fit",
    "erindustry": "equity research industry", "ermodelling": "equity research modelling",
    "erforecast": "equity research forecasting", "erearnings": "earnings analysis",
    "ermultiples": "valuation multiples", "ercalls": "channel check and management call",
    "erquality": "quality of earnings", "erwriting": "equity research report writing",
    "erratings": "ratings and price target", "erpitch": "equity research stock pitch",
    "erfit": "equity research fit",
    "awmassets": "asset class", "awmallocation": "asset allocation", "awmportfolio": "portfolio management",
    "awmperformance": "portfolio performance and risk", "awmfixedincome": "fixed income",
    "awmfunds": "fund and product", "awmstyles": "investment style and factor",
    "awmstewardship": "ESG and stewardship", "awmbusiness": "asset management industry",
    "awmfit": "asset management fit",
    "awmplanning": "financial planning and tax", "awmretirement": "retirement and estate planning",
    "awmclients": "client suitability", "awmregulation": "UK wealth regulation",
    "wmbusiness": "wealth management industry", "wmprotection": "protection and insurance",
    "wmhnw": "high-net-worth client", "wmfit": "wealth management fit",
}
TITLE_MAX = 62  # about as much as a desktop search result shows before cutting it off
DESC_MAX = 158


def _cap(s):
    return s[:1].upper() + s[1:]


def _lower_first(s):
    # "Unlevered free cash flow" -> "unlevered ...", but "DCF, WACC" and "M&A" keep their capitals.
    return s if len(s) > 1 and not s[1].islower() else s[:1].lower() + s[1:]


def deck_search(deck):
    """Title, heading and description for a deck page, in the words people search with."""
    phrase = SEARCH_PHRASE.get(deck["id"], deck["name"].lower())
    n = len(deck["cards"])
    core = f"{n} {phrase} interview questions"
    title = next(t for t in (f"{core} with answers | ViewPrep", f"{core} with answers",
                             f"{core} | ViewPrep", core) if len(t) <= TITLE_MAX or t == core)
    h1 = f"{_cap(phrase)} interview questions"
    body = deck["description"].rstrip(".")
    lead = [] if ":" in body else [  # never two colons in one sentence
        f"Practise {n} {phrase} interview questions with model answers: {_lower_first(body)}.",
        f"{n} {phrase} interview questions with model answers: {_lower_first(body)}."]
    desc = next(d for d in lead + [
        f"{body}. {n} interview questions with model answers, free.",
        f"{body}. {n} questions with model answers, free.",
        f"{body}."] if len(d) <= DESC_MAX or d == f"{body}.")
    return title, h1, desc
# The eight tracks as they appear across the header bar (short, to fit one line).
# Live deck ids, so a static page can count the cards due in this browser for
# the Reviews button without counting progress left on retired decks.
LIVE_IDS = [d["id"] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "decks.json"), encoding="utf-8"))]
REVIEWS_BTN = ('<a class="nav-item" href="{SITE}/#reviews">Revise'
               '<span class="reviews-n" id="reviews-n" hidden></span></a>')
# Same rule as the app: answered before and due now. Read-only, and silent if
# storage is unavailable.
REVIEWS_COUNT_JS = (
    "<script>(function(){try{var p=JSON.parse(localStorage.getItem('flashprep_progress_v2')||'{}'),"
    "ids=" + json.dumps(LIVE_IDS, separators=(",", ":")) + ",n=0,now=Date.now();"
    "ids.forEach(function(id){var d=p[id];if(!d)return;for(var k in d){var c=d[k];"
    "if(c&&typeof c.interval==='number'&&new Date(c.due).getTime()<=now)n++;}});"
    "var e=document.getElementById('reviews-n');if(e&&n){e.textContent=n>99?'99+':n;e.hidden=false;"
    "e.parentNode.setAttribute('aria-label','Revise, '+n+' ready to review');}}catch(err){}})();</script>")
def esc(s):
    return html.escape(str(s), quote=True)


# --- shared chrome -----------------------------------------------------------------

STYLE = """
  /* Generated pages. Tokens, labels, header, nav, buttons and footer come from
     /assets/vp.css, shared with the app. The frame matches the app's width so
     the header does not jump when you move between them; the reading column
     inside it stays narrow and left-aligned, like the app's own text. */
  .page{max-width:1240px;margin:0 auto;padding:0 var(--gutter) var(--s-8);}
  .page > :not(.site-header):not(.site-footer){max-width:48rem;}

  .crumb,.prose p.crumb{margin:var(--s-7) 0 var(--s-4);}
  .crumb a{color:inherit;text-decoration:none;}
  .crumb a:hover{color:var(--ink);}
  h1{
    font-family:var(--display);font-weight:700;
    font-size:clamp(1.875rem,1.4rem + 2vw,2.75rem);line-height:1.1;letter-spacing:-.03em;
    margin:0 0 var(--s-4);text-wrap:balance;color:var(--ink-strong);
  }
  .lede{font-size:var(--fs-lg);line-height:1.65;color:var(--ink-soft);max-width:62ch;margin:0 0 var(--s-6);}
  .meta-row{
    display:flex;flex-wrap:wrap;gap:var(--s-2) var(--s-5);padding:var(--s-3) 0;margin-bottom:var(--s-7);
    border-top:var(--rule);border-bottom:var(--rule);
  }
  .meta-line{color:var(--ink-faint);font-size:var(--fs-sm);margin:calc(-1 * var(--s-2)) 0 var(--s-6);}
  .meta-line a{color:var(--link);text-underline-offset:3px;}

  /* ---------- a deck, read as a list of index cards ---------- */
  .card{
    background:var(--surface);border:1px solid var(--line);border-radius:var(--r-2);
    padding:0 var(--s-6) var(--s-6);margin-bottom:var(--s-5);box-shadow:var(--shadow-card);
  }
  .card-n{
    display:flex;align-items:center;gap:var(--s-2);
    margin:0 calc(-1 * var(--s-6)) var(--s-5);padding:var(--s-3) var(--s-6);border-bottom:var(--rule);
    color:var(--ink-soft);
  }
  .card h2{
    font-family:var(--display);font-weight:600;font-size:var(--fs-xl);line-height:1.3;
    letter-spacing:var(--tr-heading);margin:0 0 var(--s-5);color:var(--ink);text-wrap:pretty;
  }
  .takeaway{
    font-family:var(--display);font-weight:600;font-size:var(--fs-lg);line-height:1.4;color:var(--ink);
    margin:0 0 var(--s-4);
  }
  .answer{font-size:var(--fs-md);line-height:1.65;color:var(--ink-soft);margin:0;}
  .diagram{margin:0 0 var(--s-5);}
  .diagram svg{display:block;width:100%;height:auto;}
  .opts{list-style:none;margin:0 0 var(--s-5);padding:0;display:flex;flex-direction:column;gap:var(--s-2);}
  .opt{
    display:flex;align-items:flex-start;gap:var(--s-3);padding:var(--s-3) var(--s-4);
    border:1px solid var(--line-soft);border-radius:var(--r-1);font-size:var(--fs-sm);line-height:1.45;color:var(--ink-soft);
  }
  .opt-k{
    flex:0 0 auto;display:grid;place-items:center;width:1.5rem;height:1.5rem;
    border:1px solid var(--line);border-radius:var(--r-1);font-size:.6875rem;font-weight:700;color:var(--ink-faint);
  }
  .opt.is-right{border-color:var(--green);color:var(--ink);}
  .opt.is-right .opt-k{border-color:var(--green);background:var(--green);color:var(--contrast);}

  /* ---------- deck lists: the same table of contents as the app ---------- */
  h2.track{font-size:var(--fs-lg);margin:var(--s-7) 0 0;padding-bottom:var(--s-3);}
  .deck-list{list-style:none;margin:0 0 var(--s-7);padding:0;counter-reset:deck;}
  .deck-item{
    position:relative;counter-increment:deck;
    display:grid;grid-template-columns:3rem minmax(0,1fr) auto;column-gap:var(--s-5);row-gap:var(--s-1);
    padding:var(--s-4) 0;border-bottom:var(--rule);text-decoration:none;color:inherit;
  }
  .deck-item:first-child{border-top:var(--rule-strong);}
  .deck-item::before{
    content:counter(deck,decimal-leading-zero);grid-column:1;grid-row:1 / span 3;padding-top:.15rem;
    font-family:var(--display);font-weight:700;font-size:var(--fs-sm);font-variant-numeric:tabular-nums;color:var(--ink-faint);
  }
  .deck-item .deck-tag{display:none;}
  .deck-item .deck-level{grid-column:2;margin-bottom:var(--s-1);}
  .deck-name{
    grid-column:2;font-family:var(--display);font-weight:700;font-size:1.1875rem;line-height:1.3;
    letter-spacing:-.01em;color:var(--ink);transition:color var(--t-fast);
  }
  .deck-desc{grid-column:2;font-size:var(--fs-sm);color:var(--ink-soft);line-height:1.5;}
  .deck-count{grid-column:3;grid-row:1;padding-top:.3rem;white-space:nowrap;}
  @media (hover:hover){ .deck-item:hover .deck-name{color:var(--link);} }
  .deck-item:focus-visible{outline:2px solid var(--focus);outline-offset:2px;}

  /* ---------- the Resources menu (the app has the full track menus) ---------- */
  .nav-trigger{gap:var(--s-2);}
  .nav-chev{width:.38rem;height:.38rem;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;
    transform:rotate(45deg) translate(-1px,-1px);transition:transform var(--t-med);}
  .nav-drop.is-open .nav-chev{transform:rotate(-135deg) translate(-2px,-2px);}
  .nav-panel{position:absolute;left:0;right:0;top:100%;z-index:60;background:var(--bg);padding-bottom:var(--s-2);}
  .nav-cats{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-2);box-shadow:var(--shadow-pop);padding:var(--s-2);}
  .nav-cat{display:flex;align-items:center;min-height:var(--control-h);padding:0 var(--s-3);border-radius:var(--r-1);
    font-family:var(--body);font-size:var(--fs-md);color:var(--ink);text-decoration:none;white-space:nowrap;}
  .nav-cat:hover{background:var(--hover);}
  .nav-cat:focus-visible{outline:2px solid var(--focus);outline-offset:-2px;}
  @media (min-width:721px){
    .nav-panel{right:auto;background:none;padding-bottom:0;}
    .nav-cats{width:17rem;}
    .nav-cat{min-height:2.5rem;font-size:var(--fs-sm);}
  }

  /* ---------- glossary ---------- */
  .gl-tools{display:flex;flex-wrap:wrap;gap:var(--s-3) var(--s-4);align-items:center;margin:var(--s-6) 0 var(--s-3);}
  .gl-search{
    flex:1 1 16rem;min-width:13rem;min-height:var(--control-h);padding:0 var(--s-4);
    font-family:var(--body);font-size:var(--fs-md);color:var(--ink);
    background:var(--surface);border:1px solid var(--line);border-radius:var(--r-1);
  }
  .gl-search::placeholder{color:var(--ink-faint);}
  .gl-search:focus{outline:2px solid var(--focus);outline-offset:1px;border-color:var(--focus);}
  /* The A-Z index as one strip of cells rather than a scatter of chips. */
  .page > .gl-az{max-width:none;}
  .gl-az{display:flex;flex-wrap:wrap;margin:var(--s-4) 0 var(--s-6);padding:1px 0 0 1px;}
  .gl-az a{
    display:grid;place-items:center;min-width:2.25rem;height:2.25rem;margin:-1px 0 0 -1px;
    font-family:var(--display);font-size:.8125rem;font-weight:700;color:var(--ink-soft);text-decoration:none;
    border:var(--rule);transition:color var(--t-fast),background-color var(--t-fast);
  }
  .gl-az a:hover{color:var(--ink);background:var(--surface);}
  .gl-letter{font-size:var(--fs-xl);line-height:1;margin:var(--s-7) 0 var(--s-2);}
  .gl-item{border-top:var(--rule);padding:var(--s-4) 0;}
  .gl-term{font-family:var(--display);font-weight:700;font-size:var(--fs-lg);letter-spacing:var(--tr-heading);margin:0 0 var(--s-1);}
  .gl-def{font-size:var(--fs-md);line-height:1.6;color:var(--ink);margin:0 0 var(--s-2);}
  .gl-src{font-size:var(--fs-xs);color:var(--ink-faint);}
  .gl-src a{color:var(--link);text-decoration:none;}
  .gl-src a:hover{text-decoration:underline;text-underline-offset:3px;}
  .gl-empty{color:var(--ink-faint);font-size:var(--fs-md);padding:var(--s-5) 0;}

  /* ---------- prose pages ---------- */
  .prose{font-size:var(--fs-md);}
  .prose h2{
    font-family:var(--display);font-weight:700;font-size:var(--fs-lg);letter-spacing:var(--tr-heading);
    margin:var(--s-7) 0 var(--s-3);padding-top:var(--s-4);border-top:var(--rule);
  }
  .prose p{margin:0 0 var(--s-4);line-height:1.75;max-width:66ch;}
  .prose ul{margin:0 0 var(--s-5);padding-left:1.15rem;max-width:66ch;}
  .prose li{margin:0 0 var(--s-2);line-height:1.7;}
  .prose a{color:var(--link);text-underline-offset:3px;}
  .prose a.btn{color:var(--on-navy);}
  .prose .crumb a{color:var(--ink-strong);}   /* breadcrumbs stay ink, set apart from the grey trail */   /* .prose a would otherwise tint the button label */
  /* the editorial guide: a standfirst, larger section heads, a measured column */
  .prose .lede{font-size:var(--fs-lg);line-height:1.65;color:var(--ink-soft);max-width:62ch;margin:0 0 var(--s-6);}
  .ed-meta{font-size:var(--fs-sm);color:var(--ink-faint);margin:calc(-1 * var(--s-2)) 0 var(--s-5) !important;}
  .prose-ed h2{font-size:1.375rem;font-weight:650;letter-spacing:-.02em;margin:var(--s-8) 0 var(--s-3);padding-top:var(--s-5);}
  .prose-ed p,.prose-ed li{font-size:1.0625rem;line-height:1.75;}
  .prose-ed p{max-width:68ch;}

  /* calls to action are ruled bands, not boxes */
  .archive-banner{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:var(--s-2) var(--s-5);
    margin:var(--s-5) 0 0;padding:var(--s-4) var(--s-5);border:1px solid var(--line);border-radius:var(--r-2);
    background:var(--surface);color:var(--ink);text-decoration:none;font-size:var(--fs-sm);line-height:1.5;}
  .archive-banner-go{font-weight:700;color:var(--link);white-space:nowrap;}
  @media (hover:hover){ .archive-banner:hover .archive-banner-go{text-decoration:underline;} }
  .cta-band,.cta-block{
    display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:var(--s-4) var(--s-5);
    margin:var(--s-7) 0;padding:var(--s-5) 0;border-top:var(--rule-strong);border-bottom:var(--rule);text-align:left;
  }
  .cta-band p,.cta-block p{margin:0;flex:1 1 20rem;color:var(--ink-soft);font-size:var(--fs-md);}

  @media (max-width:640px){
    .lede{font-size:var(--fs-md);}
    .card{padding:0 var(--s-5) var(--s-5);}
    .card-n{margin:0 calc(-1 * var(--s-5)) var(--s-4);padding:var(--s-3) var(--s-5);}
    .deck-item{grid-template-columns:2rem minmax(0,1fr);column-gap:var(--s-3);}
    .deck-count{grid-column:2;grid-row:auto;padding-top:var(--s-1);}
    .cta-band .btn,.cta-block .btn{width:100%;}
  }
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Geist:wght@400..800&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@300..600&display=swap">')

# The shared design system. It is inlined into every page rather than linked, so
# a page can never load without it (a missing /assets folder once left the whole
# site unstyled).
VP_CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "vp.css"),
              encoding="utf-8").read()
VP_BEGIN = "/* vp.css:begin - copied from assets/vp.css by build_pages.py; edit that file and rebuild */"
VP_END = "/* vp.css:end */"


BAND_RE = re.compile(r'(<p class="crumb">.*?</p>\s*)<h1>(.*?)</h1>((?:\s*<p class="ed-meta">.*?</p>)?(?:\s*<p class="lede">.*?</p>)?)', re.S)


def bandify(page):
    """Put a page's crumb, heading and standfirst in the black band, with the
    heading's last word in navy serif italic."""
    if 'class="band page-band"' in page:
        return page
    def wrap(m):
        inner = m.group(2)
        head, _, last = inner.rpartition(' ')
        h1 = (head + ' ' if head else '') + f'<em class="acc">{last}</em>'
        return f'<div class="band page-band">{m.group(1)}<h1>{h1}</h1>{m.group(3)}</div>'
    return BAND_RE.sub(wrap, page, count=1)


def bandify_all(root="."):
    import glob
    for path in glob.glob(os.path.join(root, "*.html")) + glob.glob(os.path.join(root, "decks", "*.html")) \
            + glob.glob(os.path.join(root, "cases", "*.html")) + glob.glob(os.path.join(root, "careers", "*.html")):
        if path in (os.path.join(root, "index.html"),):
            continue
        s = open(path, encoding="utf-8").read()
        new = bandify(s)
        if new != s:
            open(path, "w", encoding="utf-8").write(new)


def sync_app_css(path="index.html"):
    """Refresh the copy of assets/vp.css inside index.html. Only the text between
    the two markers changes; the app's own styles and scripts are left alone."""
    s = open(path, encoding="utf-8").read()
    a, b = s.index(VP_BEGIN), s.index(VP_END)
    assert s.count(VP_BEGIN) == 1 and s.count(VP_END) == 1 and a < b
    new = s[:a] + VP_BEGIN + "\n" + VP_CSS + s[b:]
    if new != s:
        open(path, "w", encoding="utf-8").write(new)


def sync_counts(paths, n_cards, n_topics, n_written):
    """Stamp the real content counts into every page that quotes them, so no page
    can keep advertising a number the data no longer has. Only numbers followed by
    the words that name them are touched (never a figure inside card text)."""
    cards = f"{n_cards:,}"
    pats = [
        (re.compile(r"(?<![£$€\d,.])\d{1,2},\d{3}(?=(?: free)?(?: finance)?(?: interview)? (?:cards|flashcards|questions)\b)"), cards),
        (re.compile(r"(?<=all )\d+(?= topics\b)"), str(n_topics)),
        (re.compile(r"(?<=across )\d+(?= topics\b)"), str(n_topics)),
        (re.compile(r"\d+(?= topics in all\b)"), str(n_topics)),
        (re.compile(r'(?<=data-count="cards">)[\d,]+'), cards),
        (re.compile(r'(?<=data-count="topics">)[\d,]+'), str(n_topics)),
        (re.compile(r'(?<=data-count="written">)[\d,]+'), f"{n_written:,}"),
    ]
    for path in paths:
        if not os.path.exists(path) or not path.endswith(".html"): continue
        s = open(path, encoding="utf-8").read()
        new = s
        for rx, val in pats: new = rx.sub(val, new)
        if new != s: open(path, "w", encoding="utf-8").write(new)


def scope_diagram(svg, uid):
    """Confine a diagram's own <style> rules to that diagram.

    Each diagram ships a stylesheet, and different diagrams reuse class names
    with different meanings (.lbl alone has 23 versions). In the app only one
    diagram is ever on screen, but a deck page shows them all, and unscoped
    rules are global: every diagram was restyled by whichever loaded last.
    Prefixing each selector with the diagram's id keeps each one as drawn."""
    svg = svg.replace('<svg ', f'<svg id="{uid}" ', 1)
    def scope_block(m):
        rules = re.sub(r'([^{}]+)\{',
                       lambda r: ', '.join(f'#{uid} {sel.strip()}' for sel in r.group(1).split(',')) + '{',
                       m.group(1))
        return f'<style>{rules}</style>'
    return re.sub(r'<style>(.*?)</style>', scope_block, svg, flags=re.S)


def level_tag(deck):
    """The difficulty marker, styled by .deck-level in assets/vp.css."""
    lv = deck.get("level")
    return f'<span class="deck-level" data-level="{esc(lv)}">{esc(lv.capitalize())}</span>' if lv else ''


# Pre-v2 pages (the old investment banking and consulting decks) stay online for
# anyone with a bookmark, but search engines are told not to list them, so results
# show the current six-track site rather than the old version.
ROBOTS_NOINDEX = '\n<meta name="robots" content="noindex, follow">'


RESOURCES = [
    ("cases", "/cases/", "Case studies", "Timed cases with exhibits and worked answers"),
    ("calculators", "/calculators.html", "Calculators", "Check the arithmetic behind common questions"),
    ("mental-maths", "/mental-maths.html", "Mental maths", "Timed arithmetic and finance drills"),
    ("market-making", "/market-making.html", "Market-making practice", "Quote a dice market and manage risk"),
    ("glossary", "/glossary.html", "Glossary", "Plain definitions of the terms on the cards"),
    ("guide", "/commercial-awareness.html", "Commercial awareness", "How to follow markets and talk about a deal"),
    ("about", "/about.html", "About ViewPrep", "Who writes the cards and how they are checked"),
]
RESOURCE_SECTIONS = {r[0] for r in RESOURCES}


def site_header(section="cards", deck_id=None):
    """The same header as the app: four destinations, then the one action that
    matters on this page. Learn, Practice and Revise live in the app, so
    here they are plain links to it."""
    def cur(on):
        return ' is-active" aria-current="page' if on else ''
    res = "\n".join(
        f'            <a class="nav-link{cur(section == k)}" href="{SITE}{href}">{esc(name)}<small>{esc(sub)}</small></a>'
        for k, href, name, sub in RESOURCES)
    mm = "\n".join(f'      <a class="mm-sub" href="{SITE}{href}">{esc(name)}</a>' for k, href, name, sub in RESOURCES)
    cta = (f'<a class="account-btn" href="{SITE}/?deck={deck_id}">Study<span class="cta-long">&nbsp;these cards</span></a>'
           if deck_id else f'<a class="account-btn" href="{SITE}/#learn">Start<span class="cta-mid">&nbsp;learning</span></a>')
    return f"""  <header class="site-header">
    <a class="wordmark" href="{SITE}/" aria-label="ViewPrep home"><span class="wordmark-text"><span class="wordmark-primary">View</span><span class="wordmark-secondary">Prep</span></span></a>
    <nav class="main-nav" aria-label="Main">
      <a class="nav-item{cur(section == 'cards')}" href="{SITE}/#learn">Learn</a>
      <a class="nav-item" href="{SITE}/#practice">Practice</a>
      {REVIEWS_BTN.replace("{SITE}", SITE)}
      <div class="nav-drop" id="res-drop">
        <button class="nav-item nav-trigger{' is-active' if section in RESOURCE_SECTIONS else ''}" type="button" aria-expanded="false" aria-controls="res-panel">Resources<span class="nav-chev" aria-hidden="true"></span></button>
        <div class="nav-panel" id="res-panel" hidden>
          <div class="nav-links">
{res}
          </div>
        </div>
      </div>
    </nav>
    <div class="header-actions">
      <button class="theme-btn" id="theme-btn" type="button" aria-pressed="false"
              title="Switch between light and dark" aria-label="Switch between light and dark">
        <svg class="ic-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"
             stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/>
          <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
        <svg class="ic-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"
             stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>
      </button>
      {cta}
      <button class="menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open menu">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
    <nav class="mobile-menu" id="mobile-menu" aria-label="Main" hidden>
      <a href="{SITE}/#learn">Learn</a>
      <a href="{SITE}/#practice">Practice</a>
      <a href="{SITE}/#reviews">Revise</a>
      <p class="mm-label">Resources</p>
{mm}
    </nav>
  </header>"""


FOOTER_COLS = (
    '    <div class="footer-cols">\n'
    '      <div><h2>Learn</h2><ul>'
    + "".join(f'<li><a href="{{SITE}}/?track={t}">{{name_{t}}}</a></li>' for t in ["ib", "st", "pe", "pc", "hf", "er", "awm", "wm"])
    + '</ul></div>\n'
    '      <div><h2>Practice</h2><ul><li><a href="{SITE}/#test">Interview questions</a></li>'
    '<li><a href="{SITE}/cases/">Case studies</a></li><li><a href="{SITE}/calculators.html">Calculators</a></li>'
    '<li><a href="{SITE}/mental-maths.html">Mental maths</a></li><li><a href="{SITE}/market-making.html">Market-making practice</a></li>'
    '<li><a href="{SITE}/#reviews">Revise</a></li></ul></div>\n'
    '      <div><h2>Resources</h2><ul><li><a href="{SITE}/decks/">Browse all topics</a></li>'
    '<li><a href="{SITE}/glossary.html">Glossary</a></li><li><a href="{SITE}/commercial-awareness.html">Commercial awareness</a></li>'
    '<li><a href="{SITE}/faq.html">FAQ</a></li></ul></div>\n'
    '      <div><h2>ViewPrep</h2><ul><li><a href="{SITE}/about.html">About and editorial standards</a></li>'
    '<li><a href="{SITE}/privacy.html">Privacy</a></li><li><a href="{SITE}/terms.html">Terms</a></li></ul></div>\n'
    '    </div>\n')


def footer_cols(site):
    out = FOOTER_COLS.replace("{SITE}", site)
    for t in ["ib", "st", "pe", "pc", "hf", "er", "awm", "wm"]:
        out = out.replace("{name_" + t + "}", esc(TRACK_NAME[t]))
    return out


def head(title, desc, canonical, deck_id=None, section="cards", track=None, noindex=False, extra_css=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">{ROBOTS_NOINDEX if noindex else ""}
<meta name="theme-color" content="#FFFFFF">
<script>(function(){{try{{var s=localStorage.getItem('vp-theme');
var d=s?s==='dark':window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches;
if(d){{document.documentElement.setAttribute('data-theme','dark');}}}}catch(e){{}}}})();</script>
<link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml">
<link rel="icon" href="/favicon32.png?v=2" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/appletouchicon.png?v=2">
<meta property="og:type" content="article">
<meta property="og:site_name" content="ViewPrep">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/ogimage.png?v=4">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/ogimage.png?v=4">
{FONTS}
<style>{VP_CSS}{STYLE}{extra_css}</style>
</head>
<body>
<div class="page">
  <a class="skip-link" href="#content">Skip to content</a>
{site_header(section, deck_id)}
  <div id="content" tabindex="-1"></div>
  {REVIEWS_COUNT_JS}
"""


def footer(deck_id=None):
    return f"""
  <footer class="site-footer">
{footer_cols(SITE)}    <p>ViewPrep is an independent study resource. It is not affiliated with, endorsed
    by, or sourced from any university, employer, or prep platform.</p>
  </footer>
</div>
<script>
(function(){{
  var btn=document.getElementById('theme-btn');
  var meta=document.querySelector('meta[name="theme-color"]');
  function paint(){{
    var d=document.documentElement.getAttribute('data-theme')==='dark';
    if(btn){{btn.setAttribute('aria-pressed',String(d));}}
    if(meta){{meta.setAttribute('content', d?'#0A0A0A':'#FFFFFF');}}
  }}
  paint();
  var drop=document.getElementById('res-drop'), mb=document.getElementById('menu-btn'), mm=document.getElementById('mobile-menu');
  var trig=drop&&drop.querySelector('.nav-trigger'), panel=drop&&drop.querySelector('.nav-panel');
  function close(){{
    if(drop){{drop.classList.remove('is-open');panel.hidden=true;trig.setAttribute('aria-expanded','false');}}
    if(mm){{mm.hidden=true;mb.setAttribute('aria-expanded','false');mb.setAttribute('aria-label','Open menu');}}
  }}
  if(drop){{trig.addEventListener('click',function(e){{
    e.stopPropagation();var open=!drop.classList.contains('is-open');close();
    if(open){{drop.classList.add('is-open');panel.hidden=false;trig.setAttribute('aria-expanded','true');}}
  }});}}
  if(mb){{mb.addEventListener('click',function(e){{
    e.stopPropagation();var open=mm.hidden;close();mm.hidden=!open;
    mb.setAttribute('aria-expanded',String(open));mb.setAttribute('aria-label',open?'Close menu':'Open menu');
    if(open){{var f=mm.querySelector('a');if(f){{f.focus();}}}}
  }});}}
  document.addEventListener('click',function(e){{if(!e.target.closest('#res-drop')&&!e.target.closest('#mobile-menu')){{close();}}}});
  document.addEventListener('keydown',function(e){{if(e.key==='Escape'){{var m=mm&&!mm.hidden;close();if(m){{mb.focus();}}}}}});
  if(btn){{btn.addEventListener('click',function(){{
    var d=document.documentElement.getAttribute('data-theme')==='dark';
    if(d){{document.documentElement.removeAttribute('data-theme');}}
    else{{document.documentElement.setAttribute('data-theme','dark');}}
    try{{localStorage.setItem('vp-theme', d?'light':'dark');}}catch(e){{}}
    paint();
  }});}}
}})();
</script>
</body>
</html>
"""


# Decks whose sums have a calculator on calculators.html: (anchor, name).
CALC_LINKS = {
    "ibdcf": [("tv", "terminal value"), ("wacc", "WACC")],
    "iblbo": [("lbo", "paper LBO")], "pelbo": [("lbo", "paper LBO")], "peirr": [("lbo", "paper LBO")],
    "ibmna": [("ad", "accretion and dilution")],
    "pccovenants": [("cov", "covenant headroom")], "pcratios": [("cov", "covenant headroom")],
    "awmfixedincome": [("bond", "bond price and duration")],
}


def deck_page(deck, all_decks, archived=False):
    cards = deck["cards"]
    if archived:
        title = f"{deck['name']} flashcards | ViewPrep"
        desc = f"{deck['description']} {len(cards)} free flashcards with answers, written for people with no finance background."
        h1 = deck["name"]
    else:
        title, h1, desc = deck_search(deck)
    canonical = f"{SITE}/{OUT_DIR}/{deck['id']}.html"

    out = [head(title, desc, canonical, None if archived else deck["id"],
                track=None if archived else deck.get("track"), noindex=archived)]
    if archived:
        out.append('  <a class="archive-banner" href="' + SITE + '/#catalog">'
                   '<span>ViewPrep now focuses on finance careers: investment banking, sales and trading, private equity, '
                   'private credit, hedge funds, equity research and asset &amp; wealth management.</span>'
                   '<span class="archive-banner-go">Explore career paths &#8594;</span></a>')
    out.append(f'  <p class="crumb"><a href="{SITE}/">ViewPrep</a> / '
               f'<a href="{SITE}/{OUT_DIR}/">Topics</a> / '
               + (f'<a href="{careers.url(SITE, deck["track"])}">{esc(TRACK_NAME[deck["track"]])}</a></p>'
                  if deck["track"] in careers.SLUG and not archived else f'{esc(TRACK_NAME[deck["track"]])}</p>'))
    out.append(f"  <h1>{esc(h1)}</h1>")
    out.append(f'  <p class="lede">{esc(deck["intro"])}</p>')
    out.append('  <div class="meta-row">'
               f'{level_tag(deck)}'
               f'<span>{len(cards)} cards</span>'
               f'<span>{esc(TRACK_NAME[deck["track"]])}</span>'
               '<span>Free, no signup</span></div>')
    calc = CALC_LINKS.get(deck["id"]) if not archived else None
    if calc:
        links = " and ".join(f'<a href="{SITE}/calculators.html#{a}">{esc(t)}</a>' for a, t in calc)
        out.append(f'  <p class="meta-line">Work the numbers yourself with the {links} '
                   f'calculator{"s" if len(calc) > 1 else ""}.</p>')

    for i, c in enumerate(cards):
        out.append('  <article class="card">')
        out.append(f'    <div class="card-n">Card {i + 1} of {len(cards)}</div>')
        out.append(f'    <h2>{esc(c["q"])}</h2>')
        if c.get("choices"):
            # Multiple-choice card: the static page marks the right option, since
            # there is nothing to click on a page that has to work for a crawler.
            out.append('    <ul class="opts">')
            for k, ch in enumerate(c["choices"]):
                cls = " is-right" if k == c.get("answer") else ""
                out.append(f'      <li class="opt{cls}"><span class="opt-k">{"ABCD"[k]}</span>'
                           f'<span>{esc(ch)}</span></li>')
            out.append("    </ul>")
        if c.get("image"):
            # Deck-authored inline SVG, not user input, so it is inserted as markup.
            out.append(f'    <div class="diagram">{scope_diagram(c["image"], f"dg-{deck['id']}-{i}")}</div>')
        if c.get("takeaway"):
            out.append(f'    <p class="takeaway">{esc(c["takeaway"])}</p>')
        out.append(f'    <p class="answer">{esc(c["a"])}</p>')
        out.append('  </article>')

    out.append('  <div class="cta-band">')
    if archived:
        out.append('    <p>This topic is no longer updated. The current topics cover eight finance careers, '
                   'with scheduled review so the cards come back before you forget them.</p>')
        out.append(f'    <a class="btn" href="{SITE}/#catalog">Explore career paths</a>')
    else:
        out.append('    <p>Reading is not the same as remembering. Study these cards with '
                   'scheduled review so the cards come back before you forget them.</p>')
        out.append(f'    <a class="btn" href="{SITE}/?deck={deck["id"]}">Study {esc(deck["name"])}</a>')
    out.append('  </div>')

    # Sibling decks in the same track give crawlers a path between pages.
    sibs = [d for d in all_decks if d["track"] == deck["track"] and d["id"] != deck["id"]]
    if sibs:
        out.append(f'  <h2 class="track">More {esc(TRACK_NAME[deck["track"]].lower())} decks</h2>')
        out.append('  <div class="deck-list">')
        for s in sibs:
            out.append(
                f'    <a class="deck-item" href="{SITE}/{OUT_DIR}/{s["id"]}.html">'
                f'<span class="deck-tag">{esc(s["tag"])}</span>'
                f'{level_tag(s)}'
                f'<span class="deck-name">{esc(s["name"])}</span>'
                f'<span class="deck-desc">{esc(s["description"])}</span>'
                f'<span class="deck-count">{len(s["cards"])} cards</span></a>')
        out.append('  </div>')

    # Each card is a flashcard, so the page is marked up as one: a Quiz whose
    # questions are flashcards (search engines' education Q&A format). Every
    # question and answer here is also printed in full on the page above.
    track_name = TRACK_NAME[deck["track"]]
    ld = [{
        "@context": "https://schema.org",
        "@type": "Quiz",
        "name": h1,
        "about": {"@type": "Thing", "name": deck["name"]},
        "educationalAlignment": [{"@type": "AlignmentObject", "alignmentType": "educationalSubject",
                                  "targetName": f"{track_name} interviews"}],
        "inLanguage": "en-GB",
        "isAccessibleForFree": True,
        "hasPart": [
            {"@type": "Question", "eduQuestionType": "Flashcard", "text": c["q"],
             "acceptedAnswer": {"@type": "Answer",
                                "text": (c.get("takeaway", "") + " " + c["a"]).strip()}}
            for c in cards
        ],
    }]
    if not archived and deck["track"] in careers.SLUG:
        ld.append({
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "ViewPrep", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": track_name, "item": careers.url(SITE, deck["track"])},
                {"@type": "ListItem", "position": 3, "name": deck["name"], "item": canonical},
            ]})
    for block in ld:
        out.append('  <script type="application/ld+json">'
                   + json.dumps(block, ensure_ascii=False).replace("</", "<\\/") + '</script>')
    out.append(footer(deck["id"]))
    return "\n".join(out)


def hub_page(decks):
    total = sum(len(d["cards"]) for d in decks)
    title = "Finance interview questions by topic, with answers | ViewPrep"
    desc = (f"All {total} finance interview questions across {len(decks)} topics, from accounting and DCF to "
            "options, credit and wealth planning. Every answer in full, free.")
    canonical = f"{SITE}/{OUT_DIR}/"

    out = [head(title, desc, canonical)]
    out.append(f'  <p class="crumb"><a href="{SITE}/">ViewPrep</a> / Topics</p>')
    out.append("  <h1>Browse all topics</h1>")
    out.append(f'  <p class="lede">All {total} cards, ordered so each '
               'topic starts with the plainest concepts and builds toward the harder, multi-step '
               'questions interviewers use to separate candidates. Every card below shows its '
               'full answer.</p>')
    out.append('  <div class="meta-row">'
               f'<span>{total} cards</span><span>{len(decks)} topics</span><span>{len(TRACK_ORDER)} career paths</span>'
               '<span>Free, no signup</span></div>')

    for track in TRACK_ORDER:
        ds = [d for d in decks if d["track"] == track]
        out.append(f'  <h2 class="track" id="{track}"><a href="{careers.url(SITE, track)}">{esc(TRACK_NAME[track])}</a> &middot; {len(ds)} topics</h2>')
        out.append('  <div class="deck-list">')
        for d in ds:
            out.append(
                f'    <a class="deck-item" href="{SITE}/{OUT_DIR}/{d["id"]}.html">'
                f'<span class="deck-tag">{esc(d["tag"])}</span>'
                f'{level_tag(d)}'
                f'<span class="deck-name">{esc(d["name"])}</span>'
                f'<span class="deck-desc">{esc(d["description"])}</span>'
                f'<span class="deck-count">{len(d["cards"])} cards</span></a>')
        out.append('  </div>')

    out.append('  <div class="cta-band">')
    out.append('    <p>Pick a topic and study it with scheduled review, so cards come back '
               'just before you would have forgotten them.</p>')
    out.append(f'    <a class="btn" href="{SITE}/#learn">Start learning</a>')
    out.append('  </div>')
    out.append(footer())
    return "\n".join(out)


def simple_page(slug, title, desc, body, jsonld=None):
    """A standalone prose page (privacy, terms, FAQ). Uses the same head() and
    footer() as every deck page so these cannot drift out of style."""
    canonical = f"{SITE}/{slug}"
    section = {"commercial-awareness.html": "guide", "about.html": "about"}.get(slug, "page")
    out = [head(title, desc, canonical, section=section, noindex=slug == "404.html")]
    if section == "guide":
        # An editorial page: a reading time from the text itself, and the first
        # paragraph set as the standfirst.
        words = len(re.sub(r"<[^>]+>", " ", body).split())
        body = body.replace("{READ_MIN}", str(max(1, round(words / 230))))
        body = re.sub(r'(<p class="ed-meta">.*?</p>\s*)<p>', r'\1<p class="lede">', body, count=1, flags=re.S)
        out.append('  <div class="prose prose-ed">')
    else:
        out.append('  <div class="prose">')
    out.append(body)
    out.append("  </div>")
    if jsonld is not None:
        out.append('  <script type="application/ld+json">'
                   + json.dumps(jsonld, ensure_ascii=False) + "</script>")
    out.append(footer())
    return "\n".join(out)


def tool_ld(mod):
    """Structured data for an interactive tool page: a free web application."""
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": mod.TITLE.split(" | ")[0],
          "description": mod.DESC, "url": f"{SITE}/{mod.SLUG}", "applicationCategory": "EducationalApplication",
          "operatingSystem": "Any", "isAccessibleForFree": True,
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}}
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"


LASTMOD_FILE = os.path.join("_content", "sitemap_lastmod.json")


def _page_fingerprint(path):
    """What a reader or a search engine would count as the page's content: the
    text, title, description and structured data, not the shared stylesheet or
    scripts, so a site-wide style change does not mark every page as updated."""
    import hashlib
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<style>.*?</style>|<script>.*?</script>|<script src=[^>]*></script>", "", s, flags=re.S)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def _url_path(u):
    rel = u[len(SITE) + 1:]
    return (rel + "index.html") if rel == "" or rel.endswith("/") else rel


def sitemap(decks):
    """lastmod is the day a page's content last changed, kept in LASTMOD_FILE,
    not the build date: a sitemap that says every page changed today is one
    search engines learn to ignore."""
    today = datetime.date.today().isoformat()
    try:
        seen = json.load(open(LASTMOD_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}
    urls = [(f"{SITE}/", "1.0"), (f"{SITE}/{OUT_DIR}/", "0.9"),
            (f"{SITE}/glossary.html", "0.8"), (f"{SITE}/{calculators.SLUG}", "0.8"),
            (f"{SITE}/{drills.SLUG}", "0.8"), (f"{SITE}/{market_making.SLUG}", "0.8")]
    case_list = cases.load()
    if case_list:
        urls.append((f"{SITE}/{cases.HUB}", "0.8"))
        urls += [(f"{SITE}/{cases.HUB}{c['id']}.html", "0.7") for c in case_list]
    urls += [(careers.url(SITE, t), "0.9") for t in TRACK_ORDER]
    urls += [(f"{SITE}/{OUT_DIR}/{d['id']}.html", "0.8") for d in decks]
    # A 404 page carries priority None so it is generated but kept out of the sitemap.
    urls += [(f"{SITE}/{slug}", pri)
             for slug, _t, _d, _b, _j, pri in legal_pages.PAGES if pri]
    record, dated = {}, []
    for u, p in urls:
        path = _url_path(u)
        fp = _page_fingerprint(path) if os.path.exists(path) else ""
        old_fp, old_day = seen.get(u, ["", ""])
        day = old_day if fp and fp == old_fp and old_day else today
        record[u] = [fp, day]
        dated.append((u, p, day))
    os.makedirs(os.path.dirname(LASTMOD_FILE), exist_ok=True)
    with open(LASTMOD_FILE, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=0, sort_keys=True)
    body = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{day}</lastmod>\n"
        f"    <priority>{p}</priority>\n  </url>" for u, p, day in dated)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{body}\n</urlset>\n")


ROBOTS = f"""# ViewPrep

User-agent: *
Allow: /

# Answer engines are welcome to read and cite these cards.
User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {SITE}/sitemap.xml
"""



# ---------------------------------------------------------------- glossary ---
# Terms are derived from the decks themselves, never written by hand: a card
# only becomes an entry when its own takeaway opens by naming the term. That
# keeps every definition traceable to a real card and stops the glossary
# drifting away from what the site actually teaches.

_BAD_END = {"when","before","after","minus","plus","the","a","an","and","or","of","for","to",
            "it","is","are","that","which","on","in","with","by","from","than","you","your"}
_GENERIC = {"company","books","grid","case","thing","business","money","number","people","work",
            "return","growth","interest","equities","final year","exit debt","entry equity",
            "when inflation","what the client keeps","allocation","group growth"}
# A takeaway that works through an example ("here ... = 30%") explains a sum, not a
# term, so it never becomes a definition on its own.
_WORKED = re.compile(r"=|÷|\bhere\b|\bso the deal\b", re.I)
_VERB_START = {"build","buy","use","keep","start","make","take","pick","run","ask","say","tell",
               "show","add","put","find","know","learn","name","answer","check","write","treat"}


def _clean_term(t):
    t = t.strip().strip(".,;:")
    t = re.sub(r"^(?:an?|the)\s+", "", t, flags=re.I)
    w = t.split()
    if not w or len(w) > 4 or len(t) < 3: return None
    if w[0].lower() in _VERB_START: return None
    if w[-1].lower() in _BAD_END: return None
    if t.lower() in _GENERIC: return None
    return t


def _defines(term, definition):
    head = definition[:70].lower()
    return term.lower().rstrip("s") in head or term.lower() in head


# Core terms whose only card takeaway works through an example. Each gets a plain
# definition here, still tied to the deck that teaches it.
_GLOSSARY_EXTRA = [
    ("Alpha", "hfperformance", "The return a fund earns beyond what its market exposure alone would have earned: fund return minus [cash return + beta × (market return minus cash return)]."),
    ("Active share", "awmportfolio", "How far a portfolio differs from its index: half the sum of the absolute differences between each holding's portfolio weight and index weight. 0% is an index tracker; 100% shares nothing with the index."),
    ("After-tax cost of debt", "ibdcf", "The interest rate on a company's debt multiplied by one minus its tax rate, because interest is tax-deductible. It is the cost of debt that goes into WACC."),
    ("Portfolio duration", "awmfixedincome", "The value-weighted average duration of the bonds in a portfolio. It gives the approximate percentage change in the portfolio's value for a one-point move in yields."),
    ("Capacity for loss", "awmclients", "How much a client could lose before their essential goals or standard of living are affected. It is a financial fact, assessed separately from attitude to risk."),
    ("Defined benefit pension", "awmretirement", "A pension that pays an income set by a formula, typically accrual rate times years of service times pensionable salary. The employer bears the investment and longevity risk."),
    ("EPS", "ermodelling", "Earnings per share: profit attributable to the parent company's shareholders divided by the number of shares, usually on a diluted basis."),
    ("Forward P/E", "ermultiples", "Share price divided by forecast earnings per share for the next year. Turned upside down, it is the forward earnings yield."),
    ("Lifetime value", "erindustry", "The gross profit a customer is expected to generate over the whole relationship, usually compared with the cost of winning that customer."),
    ("Portfolio turnover", "awmportfolio", "How much of a fund is traded in a year: usually the lesser of purchases and sales divided by average assets. Higher turnover means higher trading costs."),
    ("Justified P/E", "ermultiples", "The P/E a company should trade on given its payout ratio, cost of equity and growth: payout divided by (cost of equity minus growth), from the dividend discount model."),
    ("Bond price", "awmfixedincome", "The present value of a bond's coupons and principal, discounted at the market yield. Prices and yields move in opposite directions."),
    ("Pro forma", "pccovenants", "Calculated as if a transaction had already happened, for example including both the new debt and a full year of an acquired company's EBITDA."),
    ("VaR", "hfrisk", "Value at risk: the loss a portfolio should not exceed on a given share of days, such as 95% of days over one day. It says nothing about how large losses are beyond that point."),
]


def glossary_terms(decks):
    out = {}
    for d in decks:
        if d["tag"] == "Fit & motivation":   # interview advice, not terms to define
            continue
        for c in d["cards"]:
            tk = c["takeaway"].strip()
            if "choices" in c or _WORKED.search(tk): continue
            cands = [_clean_term(q) for q in re.findall(r'[\u201c"]([^\u201d"]{2,45})[\u201d"]', c["q"])]
            m = re.match(r"^(?:The |A |An )?([A-Za-z][A-Za-z0-9 \-/&'\u2019]{2,45}?)\s+(?:is|are|means|refers to)\s", tk)
            if m:
                cands.append(_clean_term(m.group(1)))
            for t in dict.fromkeys([x for x in cands if x]):
                if not _defines(t, tk): continue
                k = t.lower()
                if k in out: continue
                out[k] = {"term": t, "deck": d["id"], "deck_name": d["name"],
                          "track": d["track"], "definition": tk}
    by_id = {d["id"]: d for d in decks}
    for t, did, definition in _GLOSSARY_EXTRA:
        d = by_id[did]
        out.setdefault(t.lower(), {"term": t, "deck": d["id"], "deck_name": d["name"],
                                   "track": d["track"], "definition": definition})
    return out


def _slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


CURATED_GLOSSARY = os.path.join("_content", "glossary.json")


def curated_glossary(decks):
    """The hand-edited glossary: standalone definitions, each linked to the topics
    that teach the term. Entries may list old anchors so links made to the earlier,
    auto-extracted glossary keep landing on the right term."""
    if not os.path.exists(CURATED_GLOSSARY):
        return None
    by_id = {d["id"]: d for d in decks}
    out = {}
    for e in json.load(open(CURATED_GLOSSARY, encoding="utf-8")):
        links = [by_id[x] for x in e.get("decks", []) if x in by_id]
        k = e["term"].lower()
        assert k not in out, ("duplicate glossary term", e["term"])
        out[k] = {"term": e["term"], "definition": e["definition"],
                  "links": [(d["id"], d["name"]) for d in links],
                  "aliases": e.get("aliases", []), "old_slugs": e.get("old_slugs", [])}
    return out


def glossary_page(decks):
    curated = curated_glossary(decks)
    if curated is None:
        terms = glossary_terms(decks)
        for e in terms.values():
            e["links"] = [(e["deck"], e["deck_name"])]
            e["aliases"], e["old_slugs"] = [], []
    else:
        terms = curated
    keys = sorted(terms, key=lambda k: terms[k]["term"].lower())
    letters = sorted({terms[k]["term"][0].upper() for k in keys})

    title = f"Finance glossary: {len(terms)} terms explained simply | ViewPrep"
    desc = (f"{len(terms)} finance terms for interviews, each explained in a sentence or two, "
            "from EBITDA and the cost of capital to duration and the Greeks. Free, no account.")
    canonical = f"{SITE}/glossary.html"

    out = [head(title, desc, canonical, section="glossary")]
    out.append(f'  <p class="crumb"><a href="{SITE}/">ViewPrep</a> / Glossary</p>')
    out.append("  <h1>Finance glossary</h1>")
    out.append(f'  <p class="lede">{len(terms)} finance terms, each defined in a sentence or two and '
               "linked to the topics where it is taught properly.</p>")
    out.append('  <div class="gl-tools">'
               '<input class="gl-search" id="gl-search" type="search" '
               'placeholder="Search a term, e.g. EBITDA" aria-label="Search the glossary">'
               f'<span class="gl-count" id="gl-count">{len(terms)} terms</span></div>')
    out.append('  <div class="gl-az">' + "".join(
        f'<a href="#letter-{L}">{L}</a>' for L in letters) + "</div>")

    cur = None
    for k in keys:
        e = terms[k]
        L = e["term"][0].upper()
        if L != cur:
            cur = L
            out.append(f'  <h2 class="gl-letter" id="letter-{L}">{L}</h2>')
        sl = _slug(e["term"])
        search = " ".join([e["term"].lower()] + [a.lower() for a in e["aliases"]] + [e["definition"].lower()])
        out.append(f'  <div class="gl-item" id="{sl}" data-term="{esc(search)}">')
        for old_sl in e["old_slugs"]:
            if old_sl != sl: out.append(f'    <span id="{esc(old_sl)}"></span>')
        out.append(f'    <h3 class="gl-term">{esc(e["term"])}</h3>')
        out.append(f'    <p class="gl-def">{esc(e["definition"])}</p>')
        if e["links"]:
            first_id = e["links"][0][0]
            taught = ", ".join(f'<a href="{SITE}/{OUT_DIR}/{did}.html">{esc(name)}</a>' for did, name in e["links"][:3])
            out.append(f'    <p class="gl-src">Taught in {taught} '
                       f'&middot; <a href="{SITE}/?deck={first_id}">study these cards</a></p>')
        out.append("  </div>")
    out.append('  <p class="gl-empty" id="gl-empty" hidden>No term matches that. '
               'Try a shorter word.</p>')

    out.append("""  <script>
  (function(){
    var box = document.getElementById('gl-search');
    var items = [].slice.call(document.querySelectorAll('.gl-item'));
    var heads = [].slice.call(document.querySelectorAll('.gl-letter'));
    var count = document.getElementById('gl-count');
    var empty = document.getElementById('gl-empty');
    if (!box) { return; }
    box.addEventListener('input', function(){
      var q = box.value.trim().toLowerCase();
      var shown = 0;
      items.forEach(function(el){
        var hit = !q || el.getAttribute('data-term').indexOf(q) !== -1;
        el.hidden = !hit;
        if (hit) { shown++; }
      });
      // hide a letter heading when everything under it is filtered out
      heads.forEach(function(h){
        var n = h.nextElementSibling, any = false;
        while (n && !n.classList.contains('gl-letter')) {
          if (n.classList.contains('gl-item') && !n.hidden) { any = true; break; }
          n = n.nextElementSibling;
        }
        h.hidden = !any;
      });
      count.textContent = shown + (shown === 1 ? ' term' : ' terms');
      empty.hidden = shown !== 0;
    });
  })();
  </script>""")
    ld = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "ViewPrep finance glossary",
          "url": canonical, "hasDefinedTerm": [
              {"@type": "DefinedTerm", "name": terms[k]["term"], "description": terms[k]["definition"],
               "url": f"{canonical}#{_slug(terms[k]['term'])}"} for k in keys]}
    out.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>")
    out.append(footer())
    return "\n".join(out)


def main():
    decks = json.load(open("decks.json", encoding="utf-8"))
    archive = json.load(open("archive.json", encoding="utf-8")) if os.path.exists("archive.json") else []
    assert not ({d["id"] for d in decks} & {d["id"] for d in archive})
    os.makedirs(OUT_DIR, exist_ok=True)

    written = []
    for d in decks:
        path = os.path.join(OUT_DIR, f"{d['id']}.html")
        open(path, "w", encoding="utf-8").write(deck_page(d, decks))
        written.append(path)
    # Pre-v2 decks stay online at their old addresses (people arrive from search),
    # hidden from the app and the hub, with a banner pointing to the live tracks.
    for d in archive:
        page = deck_page(d, archive, archived=True)
        for path in (os.path.join(OUT_DIR, f"{d['id']}.html"), f"{d['id']}.html"):
            if path.startswith(OUT_DIR) or os.path.exists(path):
                open(path, "w", encoding="utf-8").write(page)
                written.append(path)

    open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(hub_page(decks))
    written.append(os.path.join(OUT_DIR, "index.html"))
    for slug, title, desc, body_fn, jsonld_fn, _pri in legal_pages.PAGES:
        html = simple_page(slug, title, desc, body_fn(),
                           jsonld_fn() if jsonld_fn else None)
        open(slug, "w", encoding="utf-8").write(html)
        written.append(slug)

    os.makedirs(careers.HUB, exist_ok=True)
    quiz_n = {q.get("track"): len(q.get("questions", [])) for q in json.load(open("quizzes.json", encoding="utf-8"))}
    case_by_track = {c["track"]: c for c in cases.load()}
    testbank = json.load(open("testbank.json", encoding="utf-8"))
    for t in TRACK_ORDER:
        path = f"{careers.HUB}{careers.SLUG[t]}.html"
        open(path, "w", encoding="utf-8").write(careers.page(t, decks, case_by_track.get(t), quiz_n.get(t), {
            "esc": esc, "SITE": SITE, "head": head, "footer": footer, "level_tag": level_tag, "name": TRACK_NAME[t], "testbank": testbank}))
        written.append(path)

    open("glossary.html", "w", encoding="utf-8").write(glossary_page(decks))
    written.append("glossary.html")

    calc = [head(calculators.TITLE, calculators.DESC, f"{SITE}/{calculators.SLUG}",
                 section="calculators", extra_css=calculators.CSS),
            calculators.body(esc, SITE), tool_ld(calculators), footer()]
    open(calculators.SLUG, "w", encoding="utf-8").write("\n".join(calc))
    written.append(calculators.SLUG)

    for mod, section in ((drills, "mental-maths"), (market_making, "market-making")):
        page = [head(mod.TITLE, mod.DESC, f"{SITE}/{mod.SLUG}", section=section, extra_css=mod.CSS),
                mod.body(esc, SITE), tool_ld(mod), footer()]
        open(mod.SLUG, "w", encoding="utf-8").write("\n".join(page))
        written.append(mod.SLUG)

    case_list = cases.load()
    if case_list:
        by_id = {d["id"]: d for d in decks}
        os.makedirs(cases.HUB, exist_ok=True)
        for c in case_list:
            path = f"{cases.HUB}{c['id']}.html"
            open(path, "w", encoding="utf-8").write(
                cases.case_page(c, by_id, TRACK_NAME, esc, SITE, head, footer))
            written.append(path)
        path = f"{cases.HUB}index.html"
        open(path, "w", encoding="utf-8").write(
            cases.hub_page(case_list, TRACK_ORDER, TRACK_NAME, esc, SITE, head, footer))
        written.append(path)

    open("robots.txt", "w", encoding="utf-8").write(ROBOTS)
    written.append("robots.txt")

    # Older builds wrote each deck page to the site root as well. Those copies are
    # still served (viewprep.net/accounting.html), so keep them identical to
    # decks/ rather than letting them serve stale text.
    for d in decks:
        root_copy = f"{d['id']}.html"
        if os.path.exists(root_copy):
            open(root_copy, "w", encoding="utf-8").write(deck_page(d, decks))
            written.append(root_copy)

    sync_app_css()
    bandify_all()
    n_written = sum(len(v) for v in testbank.values())
    sync_counts(written + ["index.html", "404.html"], sum(len(d["cards"]) for d in decks), len(decks), n_written)
    # Last, so each page's fingerprint is taken from its finished text.
    open("sitemap.xml", "w", encoding="utf-8").write(sitemap(decks))  # archived pages are noindex
    written.append("sitemap.xml")

    total_cards = sum(len(d["cards"]) for d in decks)
    total_kb = sum(os.path.getsize(p) for p in written) / 1024
    print(f"{len(written)} files, {total_cards} cards, {total_kb:.0f} KB total")


if __name__ == "__main__":
    main()
