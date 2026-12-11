"""Six tracks in the page builder, plus archived (hidden) pages for the pre-v2 decks."""
P = '/home/user/ViewPrep/build_pages.py'
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:80]); s = s.replace(old, new)

rep('TRACK_NAME = {"ib": "Investment banking", "consulting": "Consulting"}',
    '''TRACK_NAME = {"ib": "Investment banking", "pe": "Private equity", "pc": "Private credit",
              "hf": "Hedge funds", "er": "Equity research", "awm": "Asset & wealth management",
              "consulting": "Consulting"}
TRACK_ORDER = ["ib", "pe", "pc", "hf", "er", "awm"]''')

# header nav on every static page: one Tracks link instead of IB + Consulting
rep('''      <a class="nav-item{' is-active' if section == 'cards' else ''}" href="{SITE}/#track-ib">Investment Banking</a>
      <a class="nav-item" href="{SITE}/#track-consulting">Consulting</a>''',
    '''      <a class="nav-item{' is-active' if section == 'cards' else ''}" href="{SITE}/{OUT_DIR}/">Tracks</a>''')

# deck pages: archived decks get a banner, point onward to the tracks, and link to each other
rep('def deck_page(deck, all_decks):', 'def deck_page(deck, all_decks, archived=False):')
rep('''    out = [head(title, desc, canonical, deck["id"])]
    out.append(f'  <p class="crumb"><a href="{SITE}/">ViewPrep</a> / \'''',
    '''    out = [head(title, desc, canonical, None if archived else deck["id"])]
    if archived:
        out.append('  <a class="archive-banner" href="' + SITE + '/#catalog">'
                   '<span>ViewPrep now focuses on finance careers: investment banking, private equity, '
                   'private credit, hedge funds, equity research and asset &amp; wealth management.</span>'
                   '<span class="archive-banner-go">Explore the tracks &#8594;</span></a>')
    out.append(f'  <p class="crumb"><a href="{SITE}/">ViewPrep</a> / \'''')
rep('''    out.append('  <div class="cta-band">')
    out.append('    <p>Reading is not the same as remembering. Study this deck with '
               'scheduled review so the cards come back before you forget them.</p>')
    out.append(f'    <a class="btn" href="{SITE}/?deck={deck["id"]}">Study {esc(deck["name"])}</a>')
    out.append('  </div>')''',
    '''    out.append('  <div class="cta-band">')
    if archived:
        out.append('    <p>This deck is no longer updated. The current decks cover six finance careers, '
                   'with scheduled review so the cards come back before you forget them.</p>')
        out.append(f'    <a class="btn" href="{SITE}/#catalog">Explore the tracks</a>')
    else:
        out.append('    <p>Reading is not the same as remembering. Study this deck with '
                   'scheduled review so the cards come back before you forget them.</p>')
        out.append(f'    <a class="btn" href="{SITE}/?deck={deck["id"]}">Study {esc(deck["name"])}</a>')
    out.append('  </div>')''')

# hub page: six tracks
rep('''    desc = (f"All {total} ViewPrep flashcards across {len(decks)} decks covering investment "
            "banking and consulting interviews. Free, with full answers.")''',
    '''    desc = (f"All {total} ViewPrep flashcards across {len(decks)} topics covering investment banking, "
            "private equity, private credit, hedge fund, equity research and wealth management interviews. "
            "Free, with full answers.")''')
rep('''               f'<span>{total} cards</span><span>{len(decks)} decks</span>\'''',
    '''               f'<span>{total} cards</span><span>{len(decks)} topics</span><span>6 tracks</span>\'''')
rep('''    for track in ("ib", "consulting"):
        ds = [d for d in decks if d["track"] == track]
        out.append(f'  <h2 class="track">{esc(TRACK_NAME[track])} &middot; {len(ds)} decks</h2>')''',
    '''    for track in TRACK_ORDER:
        ds = [d for d in decks if d["track"] == track]
        out.append(f'  <h2 class="track" id="{track}">{esc(TRACK_NAME[track])} &middot; {len(ds)} topics</h2>')''')

rep('''    desc = (f"{len(terms)} finance and consulting terms explained in one line each, "
            "from accounting basics to case structuring. Free, no account.")''',
    '''    desc = (f"{len(terms)} finance terms explained in one line each, "
            "from accounting basics to portfolio risk. Free, no account.")''')

# main(): live pages, then archived pages (same URLs as before, now with the banner)
rep('''    decks = json.load(open("decks.json", encoding="utf-8"))
    os.makedirs(OUT_DIR, exist_ok=True)

    written = []
    for d in decks:
        path = os.path.join(OUT_DIR, f"{d['id']}.html")
        open(path, "w", encoding="utf-8").write(deck_page(d, decks))
        written.append(path)''',
    '''    decks = json.load(open("decks.json", encoding="utf-8"))
    archive = json.load(open("archive.json", encoding="utf-8")) if os.path.exists("archive.json") else []
    assert not ({d["id"] for d in decks} & {d["id"] for d in archive})
    os.makedirs(OUT_DIR, exist_ok=True)

    written = []
    for d in decks:
        path = os.path.join(OUT_DIR, f"{d['id']}.html")
        open(path, "w", encoding="utf-8").write(deck_page(d, decks))
        written.append(path)
    # Pre-v2 decks stay online at their old addresses (people arrive from search),
    # hidden from the app and the hub, with a banner pointing to the six tracks.
    for d in archive:
        page = deck_page(d, archive, archived=True)
        for path in (os.path.join(OUT_DIR, f"{d['id']}.html"), f"{d['id']}.html"):
            if path.startswith(OUT_DIR) or os.path.exists(path):
                open(path, "w", encoding="utf-8").write(page)
                written.append(path)''')
rep('''    open("sitemap.xml", "w", encoding="utf-8").write(sitemap(decks))''',
    '''    open("sitemap.xml", "w", encoding="utf-8").write(sitemap(decks + archive))''')

# banner style
rep("  .cta-band,.cta-block{", '''  .archive-banner{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:var(--s-2) var(--s-5);
    margin:var(--s-5) 0 0;padding:var(--s-4) var(--s-5);border:1px solid var(--accent);border-radius:var(--r-2);
    background:var(--surface);color:var(--ink);text-decoration:none;font-size:var(--fs-sm);line-height:1.5;}
  .archive-banner-go{font-weight:700;color:var(--link);white-space:nowrap;}
  @media (hover:hover){ .archive-banner:hover .archive-banner-go{text-decoration:underline;} }
  .cta-band,.cta-block{''')

open(P, 'w', encoding='utf-8').write(s)
print('build_pages.py updated')
