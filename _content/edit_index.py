"""Turn the two-track app (IB + consulting) into six finance tracks. Every replacement must match exactly once."""
P = '/home/user/ViewPrep/index.html'
s = open(P, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:90])
    s = s.replace(old, new)

TITLE_OLD = 'ViewPrep: Investment banking &amp; consulting interview flashcards'
TITLE_NEW = 'ViewPrep: Finance interview flashcards for IB, PE, credit, hedge funds, research &amp; wealth'
rep(f'<title>{TITLE_OLD}</title>', f'<title>{TITLE_NEW}</title>')
rep(f'<meta property="og:title" content="{TITLE_OLD}">', f'<meta property="og:title" content="{TITLE_NEW}">')
rep(f'<meta name="twitter:title" content="{TITLE_OLD}">', f'<meta name="twitter:title" content="{TITLE_NEW}">')
rep('content="Free flashcards for investment banking and consulting interviews. 618 cards across 38 decks, written so anyone can follow them with no finance background."',
    'content="Free flashcards for finance interviews: investment banking, private equity, private credit, hedge funds, equity research and asset &amp; wealth management. 1,214 cards across 60 topics, written so anyone can follow them."')
rep('<meta property="og:description" content="618 flashcards across 38 decks. Every card makes sense with no prior finance background. Free.">',
    '<meta property="og:description" content="1,214 flashcards across six finance careers. Every card makes sense with no prior finance background. Free.">')
rep('<meta name="twitter:description" content="618 flashcards across 38 decks. Every card makes sense with no prior finance background. Free.">',
    '<meta name="twitter:description" content="1,214 flashcards across six finance careers. Every card makes sense with no prior finance background. Free.">')
rep('content="ViewPrep: flip the card, know the numbers. 618 cards, 38 decks, free."', 'content="ViewPrep: flip the card, know the numbers. Free finance interview flashcards."')

# --- track switch: six tabs, scrolls sideways on a phone instead of wrapping
rep("""  /* Track switch: two tabs on a rule, same language as the header nav. */
  .track-toggle-wrap{margin:0 0 var(--s-5);scroll-margin-top:var(--s-9);}
  .track-toggle{display:flex;gap:var(--s-6);border-bottom:var(--rule-strong);}""",
"""  /* Track switch: six tabs on a rule, same language as the header nav. They wrap
     on a wide screen and become a sideways strip on a phone. */
  .track-toggle-wrap{margin:0 0 var(--s-5);scroll-margin-top:var(--s-9);}
  .track-toggle{display:flex;flex-wrap:wrap;column-gap:var(--s-6);row-gap:0;border-bottom:var(--rule-strong);}
  @media (max-width:640px){
    .track-toggle{flex-wrap:nowrap;column-gap:var(--s-5);overflow-x:auto;scrollbar-width:none;overscroll-behavior-x:contain;}
    .track-toggle::-webkit-scrollbar{display:none;}
    .track-toggle .track-btn{flex:0 0 auto;white-space:nowrap;font-size:var(--fs-md);}
    .track-toggle .track-btn::after{bottom:0;}
  }""")

# --- header: one "Tracks" menu (tracks in the panel, topics in the flyout) instead of IB + Consulting
rep("""      <div class="nav-drop" data-menu="ib">
        <button class="nav-item nav-trigger" type="button" aria-expanded="false" aria-haspopup="true">Investment Banking<span class="nav-chev" aria-hidden="true"></span></button>
        <div class="nav-panel" hidden>
          <div class="nav-cats"></div>
          <div class="nav-sub" hidden></div>
        </div>
      </div>
      <div class="nav-drop" data-menu="consulting">
        <button class="nav-item nav-trigger" type="button" aria-expanded="false" aria-haspopup="true">Consulting<span class="nav-chev" aria-hidden="true"></span></button>
        <div class="nav-panel" hidden>
          <div class="nav-cats"></div>
          <div class="nav-sub" hidden></div>
        </div>
      </div>""",
"""      <div class="nav-drop" data-menu="all">
        <button class="nav-item nav-trigger" type="button" aria-expanded="false" aria-haspopup="true">Tracks<span class="nav-chev" aria-hidden="true"></span></button>
        <div class="nav-panel" hidden>
          <div class="nav-cats"></div>
          <div class="nav-sub" hidden></div>
        </div>
      </div>""")

# --- hero
rep('<p class="hero-eyebrow">Field notes for investment banking &amp; consulting interviews</p>',
    '<p class="hero-eyebrow">Field notes for finance interviews</p>')
rep('<p class="hero-sub">ViewPrep drills the financial-statement, valuation, Excel-modeling, and case-interview fundamentals that come up in investment banking and consulting interviews, one card, one concept, at a time.</p>',
    '<p class="hero-sub">ViewPrep drills the technical questions behind investment banking, private equity, private credit, hedge fund, equity research and asset &amp; wealth management interviews, one card, one concept, at a time.</p>')
rep("""          <div class="hero-stat"><dt>Flashcards</dt><dd>618</dd></div>
          <div class="hero-stat"><dt>Investment banking decks</dt><dd>20</dd></div>
          <div class="hero-stat"><dt>Consulting decks</dt><dd>18</dd></div>
          <div class="hero-stat"><dt>Written questions</dt><dd>190</dd></div>""",
"""          <div class="hero-stat"><dt>Flashcards</dt><dd>1,214</dd></div>
          <div class="hero-stat"><dt>Finance careers</dt><dd>6</dd></div>
          <div class="hero-stat"><dt>Topics</dt><dd>60</dd></div>
          <div class="hero-stat"><dt>Written questions</dt><dd>300</dd></div>""")

# --- catalog track toggle: built from TRACKS
rep("""        <div class="track-toggle" role="group" aria-label="Choose your interview track">
          <button type="button" class="track-btn" id="track-ib-btn" data-track="ib" aria-pressed="false">Investment Banking</button>
          <button type="button" class="track-btn" id="track-consulting-btn" data-track="consulting" aria-pressed="false">Consulting</button>
        </div>""",
"""        <div class="track-toggle" id="track-toggle" role="group" aria-label="Choose your track"></div>""")
rep('<span class="guide-sub">Sixteen multiple-choice drills on the arithmetic an analyst does out loud. Pick an answer and the working appears either way.</span>',
    '<span class="guide-sub">Sixteen multiple-choice drills on the arithmetic every finance interview asks for out loud. Pick an answer and the working appears either way.</span>')

# --- JS: setTrack drives every tab, and an unknown track (an old link) falls back to IB
rep("""    state.track = track;
    if (els.trackIbBtn){
      els.trackIbBtn.classList.toggle('is-active', track === 'ib');
      els.trackConsultingBtn.classList.toggle('is-active', track === 'consulting');
      els.trackIbBtn.setAttribute('aria-pressed', String(track === 'ib'));
      els.trackConsultingBtn.setAttribute('aria-pressed', String(track === 'consulting'));
    }""",
"""    if (!DECK_GROUPS[track] || track === 'all') { track = 'ib'; }
    state.track = track;
    Array.prototype.forEach.call(document.querySelectorAll('#track-toggle .track-btn'), function(b){
      var on = b.dataset.track === track;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', String(on));
      if (on && b.scrollIntoView && b.parentNode.scrollWidth > b.parentNode.clientWidth) {
        b.parentNode.scrollLeft = b.offsetLeft - 16;
      }
    });""")

OLD_GROUPS_START = "  var DECK_GROUPS = {\n    ib: ["
i0 = s.index(OLD_GROUPS_START); i1 = s.index("  };\n", i0) + len("  };\n")
s = s[:i0] + """  // The six tracks, in menu order. Each track's topics are split into a few
  // categories for the rail; '_quiz' and '_guides' are links rather than decks.
  var TRACKS = [
    { id: 'ib',  name: 'Investment Banking' },
    { id: 'pe',  name: 'Private Equity' },
    { id: 'pc',  name: 'Private Credit' },
    { id: 'hf',  name: 'Hedge Funds' },
    { id: 'er',  name: 'Equity Research' },
    { id: 'awm', name: 'Asset & Wealth Management', short: 'Asset & Wealth' }
  ];
  var GUIDES = { id: '_guides', name: 'Guides', decks: [] };
  var DECK_GROUPS = {
    ib: [
      { id: 'foundations', name: 'Foundations', decks: ['ibaccounting', 'ibthreestatement', 'ibevbridge'] },
      { id: 'valuation', name: 'Valuation', decks: ['ibcomps', 'ibprecedents', 'ibdcf'] },
      { id: 'deals', name: 'Deals', decks: ['iblbo', 'ibmna', 'ibdealprocess'] },
      { id: 'craft', name: 'Craft', decks: ['ibexcel'] },
      { id: '_quiz', name: 'Quick maths', quiz: 'quickmaths', decks: [] },
      GUIDES
    ],
    pe: [
      { id: 'buyout', name: 'The buyout', decks: ['pelbo', 'peirr', 'pevaluation', 'pedebt'] },
      { id: 'deal', name: 'Doing the deal', decks: ['pesourcing', 'pediligence', 'pethesis'] },
      { id: 'owning', name: 'Owning and selling', decks: ['pevalue', 'pemonitoring', 'peexits'] },
      GUIDES
    ],
    pc: [
      { id: 'fundamentals', name: 'Credit fundamentals', decks: ['pcanalysis', 'pccashflow', 'pcratios', 'pcstructure'] },
      { id: 'docs', name: 'Documentation', decks: ['pccovenants', 'pcterms'] },
      { id: 'market', name: 'The market and the downside', decks: ['pcdirect', 'pcrecovery'] },
      { id: 'case', name: 'Making the case', decks: ['pcdiligence', 'pcmemos'] },
      GUIDES
    ],
    hf: [
      { id: 'business', name: 'The business', decks: ['hfstrategies', 'hfperformance'] },
      { id: 'ideas', name: 'Finding ideas', decks: ['hfmodelling', 'hfvaluation', 'hfpitch', 'hfcatalysts', 'hfshort'] },
      { id: 'risk', name: 'Markets and risk', decks: ['hfmacro', 'hfrisk', 'hfsizing'] },
      GUIDES
    ],
    er: [
      { id: 'model', name: 'The sector and the model', decks: ['erindustry', 'ermodelling', 'erforecast'] },
      { id: 'results', name: 'Results and valuation', decks: ['erearnings', 'ermultiples', 'erquality'] },
      { id: 'job', name: 'The job', decks: ['ercalls', 'erwriting', 'erratings', 'erpitch'] },
      GUIDES
    ],
    awm: [
      { id: 'markets', name: 'Markets', decks: ['awmassets', 'awmfixedincome'] },
      { id: 'portfolios', name: 'Portfolios', decks: ['awmallocation', 'awmportfolio', 'awmperformance', 'awmfunds'] },
      { id: 'clients', name: 'Clients and advice', decks: ['awmplanning', 'awmretirement', 'awmclients', 'awmregulation'] },
      GUIDES
    ]
  };
  // The header's one menu: a track per row, and its topics in the flyout.
  DECK_GROUPS.all = TRACKS.map(function(t){
    var ids = [];
    DECK_GROUPS[t.id].forEach(function(g){ ids = ids.concat(g.decks); });
    return { id: t.id, name: t.name, decks: ids };
  });
""" + s[i1:]

# the header menu's trigger goes back to the catalog on the current track
rep("if (!drop.classList.contains('is-open')) { goToCatalogTrack(drop.dataset.menu); }",
    "if (!drop.classList.contains('is-open')) { goToCatalogTrack(drop.dataset.menu === 'all' ? (state.track || 'ib') : drop.dataset.menu); }")

# Test yourself: one group per track
rep("""    ['ib', 'consulting'].forEach(function(tr){
      var group = decks.filter(function(d){ return d.track === tr && bankFor(d.id).length; });
      if (!group.length) { return; }
      var lbl = document.createElement('p');
      lbl.className = 'test-group-lbl';
      lbl.textContent = tr === 'ib' ? 'Investment banking' : 'Consulting';""",
"""    TRACKS.forEach(function(trk){
      var tr = trk.id;
      var group = decks.filter(function(d){ return d.track === tr && bankFor(d.id).length; });
      if (!group.length) { return; }
      var lbl = document.createElement('p');
      lbl.className = 'test-group-lbl';
      lbl.textContent = trk.name;""")

# track tabs, built once; old listeners removed
rep("""  els.trackIbBtn.addEventListener('click', function(){ setTrack('ib'); });
  els.trackConsultingBtn.addEventListener('click', function(){ setTrack('consulting'); });""",
"""  (function(){
    var bar = document.getElementById('track-toggle');
    if (!bar) { return; }
    TRACKS.forEach(function(t){
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'track-btn';
      b.dataset.track = t.id;
      b.setAttribute('aria-pressed', 'false');
      b.textContent = t.short || t.name;
      if (t.short) { b.title = t.name; }
      b.addEventListener('click', function(){ setTrack(t.id); });
      bar.appendChild(b);
    });
  })();""")

# deep links: ?track=<any of the six>, #track-<id>
rep("""      if (t === 'ib' || t === 'consulting') {""", """      if (t && DECK_GROUPS[t] && t !== 'all') {""")
rep("""    if (h === '#track-ib' || h === '#track-consulting'){
      setTrack(h.slice(7), true);""",
"""    if (h.indexOf('#track-') === 0 && DECK_GROUPS[h.slice(7)] && h.slice(7) !== 'all'){
      setTrack(h.slice(7), true);""")

open(P, 'w', encoding='utf-8').write(s)
print('index.html updated')
