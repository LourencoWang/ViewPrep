"""One landing page per career path: careers/<slug>.html.

These are the pages people reach from searches such as "sales and trading
interview questions": what the interview covers, every topic in learning
order, a sample of real questions with their short answers, and links into
the practice tools. Everything is drawn from the live decks, so the pages
stay in step with the cards."""
import json

HUB = "careers/"

SLUG = {"ib": "investment-banking", "st": "sales-and-trading", "pe": "private-equity",
        "pc": "private-credit", "hf": "hedge-funds", "er": "equity-research",
        "awm": "asset-management", "wm": "wealth-management"}

INTRO = {
    "ib": "Banking interviews test whether you can read three financial statements, value a company "
          "several ways and explain how a deal changes the numbers. These topics run from accounting "
          "basics through DCFs, LBOs and M&amp;A to the capital markets, restructuring and sector questions "
          "asked in later rounds.",
    "st": "Sales and trading interviews test how markets work, quick and accurate maths, and whether you "
          "can form and defend a view. These topics cover the desk, the economy, bonds, rates, FX, equities, "
          "options, credit and commodities, then pitching a trade, clients, probability and the questions "
          "on why you want the job.",
    "pe": "Private equity interviews centre on the leveraged buyout: how debt and growth create returns, "
          "how to sanity-check a deal on paper, and what you would look for in diligence. These topics build "
          "from sourcing and IRR to value creation, exits and portfolio monitoring.",
    "pc": "Private credit interviews ask whether a company can repay what it borrows and what protects the "
          "lender if it cannot. These topics cover credit analysis, cash flow, leverage and coverage ratios, "
          "loan structures, covenants, documentation and recoveries.",
    "hf": "Hedge fund interviews revolve around ideas: a stock pitch, why the market is wrong, what would "
          "change your mind and how much you would put at risk. These topics cover strategies, modelling, "
          "valuation, catalysts, shorting, macro, sizing and risk.",
    "er": "Equity research interviews test whether you can understand an industry, build a forecast and "
          "turn it into a rating that clients will listen to. These topics cover the model, earnings, "
          "multiples, quality of earnings, writing and calls with investors.",
    "awm": "Asset management interviews ask how portfolios are built and judged: asset classes, fixed "
           "income, allocation, performance, fund structures, investment styles, stewardship and how the "
           "business makes money.",
    "wm": "Wealth management interviews focus on clients: understanding what they need, suitability and "
          "regulation, financial planning and tax, retirement, protection and advising people with "
          "complex wealth.",
}

LEVELS = [("beginner", "Start here", "The foundations every later question assumes."),
          ("intermediate", "Core technicals", "The questions most likely to come up in a first-round interview."),
          ("advanced", "Later rounds", "Topics for final rounds and for particular teams.")]

CSS = """
  .cq-list{display:grid;gap:0;margin:0 0 var(--s-7);border-top:1px solid var(--line);}
  .cq{padding:var(--s-5) 0;border-bottom:1px solid var(--line);}
  .cq h3{font-size:var(--fs-md);font-weight:650;line-height:1.4;margin:0 0 var(--s-2);color:var(--ink-strong);}
  .cq p{margin:0 0 var(--s-2);color:var(--ink-soft);line-height:1.6;}
  .cq a{font-size:var(--fs-sm);}
  .career-links{display:flex;flex-wrap:wrap;gap:var(--s-3) var(--s-5);margin:0 0 var(--s-7);}
"""


def url(site, track):
    return f"{site}/{HUB}{SLUG[track]}.html"


def page(track, decks, case, quiz_n, ctx):
    esc, SITE, head, footer, level_tag, name = (ctx[k] for k in
        ("esc", "SITE", "head", "footer", "level_tag", "name"))
    ds = [d for d in decks if d["track"] == track]
    n_cards = sum(len(d["cards"]) for d in ds)
    n_written = sum(len(ctx["testbank"].get(d["id"], [])) for d in ds)
    qname = name.replace("Hedge funds", "Hedge fund")  # "hedge fund interview questions", as people search
    title = f"{qname} interview questions and answers | ViewPrep"
    desc = (f"{n_cards} {qname.lower()} interview questions with full answers in {len(ds)} topics, "
            "plus written practice, a timed case study and maths drills. Free, no account.")
    canonical = url(SITE, track)

    out = [head(title, desc, canonical, section="careers", track=track, extra_css=CSS)]
    out.append(f'  <p class="crumb"><a href="{SITE}/">ViewPrep</a> / '
               f'<a href="{SITE}/decks/">Topics</a> / {esc(name)}</p>')
    out.append(f"  <h1>{esc(qname)} interview questions</h1>")
    out.append(f'  <p class="lede">{INTRO[track]}</p>')
    out.append('  <div class="meta-row">'
               f'<span>{n_cards} cards</span><span>{len(ds)} topics</span>'
               f'<span>{n_written} written questions</span><span>Free, no signup</span></div>')

    out.append(f'  <div class="career-links"><a class="btn" href="{SITE}/?track={track}">Start the {esc(name.lower())} path</a>'
               + (f'<a class="text-link" href="{SITE}/cases/{case["id"]}.html">Try the 30-minute case study</a>' if case else "")
               + "</div>")

    # Topics in learning order, grouped by level.
    for lvl, heading, note in LEVELS:
        group = [d for d in ds if d.get("level") == lvl]
        if not group:
            continue
        out.append(f'  <h2 class="track">{heading}</h2>')
        out.append(f'  <p>{note}</p>')
        out.append('  <div class="deck-list">')
        for d in group:
            out.append(
                f'    <a class="deck-item" href="{SITE}/decks/{d["id"]}.html">'
                f'<span class="deck-tag">{esc(d["tag"])}</span>{level_tag(d)}'
                f'<span class="deck-name">{esc(d["name"])}</span>'
                f'<span class="deck-desc">{esc(d["description"])}</span>'
                f'<span class="deck-count">{len(d["cards"])} cards</span></a>')
        out.append("  </div>")

    # A sample of real questions: the opening card of each topic, with its short answer.
    out.append("  <h2 class=\"track\">Questions you are likely to be asked</h2>")
    out.append("  <p>One question from each topic, with the one-line answer. Each links to the full "
               "worked answer and the rest of the topic.</p>")
    out.append('  <div class="cq-list">')
    for d in ds:
        c = next((c for c in d["cards"] if "choices" not in c), None)
        if not c:
            continue
        out.append(f'    <div class="cq"><h3>{esc(c["q"])}</h3><p>{esc(c["takeaway"])}</p>'
                   f'<a class="text-link" href="{SITE}/decks/{d["id"]}.html">'
                   f'Full answer and {len(d["cards"]) - 1} more on {esc(d["name"].lower())}</a></div>')
    out.append("  </div>")

    out.append('  <div class="cta-band">')
    extras = []
    if quiz_n:
        extras.append(f"{quiz_n} quick-maths questions")
    if case:
        extras.append("a timed case study")
    extras.append("interview drills that follow up the way an interviewer does")
    out.append(f"    <p>Study the path with scheduled review, then practise with {', '.join(extras[:-1])}"
               f"{' and ' if len(extras) > 1 else ''}{extras[-1]}.</p>")
    out.append(f'    <a class="btn" href="{SITE}/?track={track}">Start learning</a>')
    out.append("  </div>")

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ViewPrep", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Topics", "item": f"{SITE}/decks/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": canonical}]},
        {"@type": "ItemList", "name": f"{name} interview topics", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/decks/{d['id']}.html", "name": d["name"]}
            for i, d in enumerate(ds)]}]}
    out.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>")
    out.append(footer())
    return "\n".join(out)
