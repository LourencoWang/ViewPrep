"""Market-making practice: an introductory, fictional quoting simulator.

Imported by build_pages.py, which wraps the body in the shared head() and
footer(). It is a teaching toy, not a model of any real market. A contract pays
something simple (the sum of two dice, the highest of three dice and so on);
the user quotes a bid and an offer, sees the fair value, gets some of the
outcome revealed, re-quotes, and then simulated counterparties trade against
the quote: some at random, some who already know the outcome. After a few
rounds the contract settles and the feedback looks at the quality of the
quotes (centring, width, inventory, reaction to news), not just the P&L, since
a sound quote can lose money on the roll of a die.

Everything is a few hundred dice outcomes enumerated in the browser. Games are
seeded (shown as "Game 123456"; ?seed=N reproduces one), and nothing is stored.
"""

from drills import BASE_CSS

SLUG = "market-making.html"
TITLE = "Market-making practice: quote a dice market | ViewPrep"
DESC = ("A free, fictional market-making simulator for trading interviews: quote a bid and offer on a dice contract, "
        "update on new information, trade with informed and uninformed counterparties, and get feedback on your quotes.")

CSS = BASE_CSS + """
  .mk-head{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:var(--s-1) var(--s-4);margin:0 0 var(--s-4);}
  .mk-game{font-size:var(--fs-sm);color:var(--ink-faint);font-variant-numeric:tabular-nums;}
  .mk-steps{list-style:none;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:var(--s-2);margin:0 0 var(--s-6);padding:0;}
  .mk-steps li{border-top:3px solid var(--line-soft);padding-top:var(--s-2);font-size:var(--fs-xs);color:var(--ink-faint);font-weight:500;line-height:1.3;min-width:0;}
  .mk-steps b{display:block;font-family:var(--mono);font-weight:500;}
  .mk-steps li.is-done{border-top-color:var(--ink-soft);color:var(--ink-soft);}
  .mk-steps li[aria-current]{border-top-color:var(--acc);color:var(--ink-strong);font-weight:650;}
  .mk-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--s-6);}
  .mk-main,.mk-side{min-width:0;}
  @media (min-width:900px){
    .mk-grid{grid-template-columns:minmax(0,1fr) 18rem;}
    .mk-side{border-left:1px solid var(--line-soft);padding-left:var(--s-6);}
  }
  @media (max-width:899px){ .mk-side{border-top:1px solid var(--line-soft);padding-top:var(--s-5);} }
  .mk-name{margin:0 0 var(--s-2);}
  .mk-rule{font-size:var(--fs-md);line-height:1.6;color:var(--ink);margin:0 0 var(--s-3);max-width:62ch;}
  .mk-info{font-size:var(--fs-md);line-height:1.5;color:var(--ink-strong);font-weight:600;margin:0 0 var(--s-3);
    padding:var(--s-3) 0 var(--s-3) var(--s-4);border-left:3px solid var(--acc);}
  .mk-stage{margin:var(--s-5) 0 var(--s-1);padding-top:var(--s-4);border-top:1px solid var(--line-soft);}
  .mk-form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) auto;gap:var(--s-3);align-items:end;max-width:34rem;margin:var(--s-3) 0 0;}
  .mk-form label small{font-weight:400;color:var(--ink-faint);}
  @media (max-width:480px){ .mk-form{grid-template-columns:repeat(2,minmax(0,1fr));} .mk-form .btn{grid-column:1 / -1;} }
  .mk-rules{font-size:var(--fs-xs);color:var(--ink-faint);margin:var(--s-2) 0 0;}
  .mk-fb{margin:var(--s-4) 0 var(--s-4);font-size:var(--fs-md);line-height:1.6;color:var(--ink);max-width:62ch;font-variant-numeric:tabular-nums;}
  .mk-fb p{margin:0 0 var(--s-2);}
  .mk-pos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--s-3) var(--s-4);margin:0 0 var(--s-5);}
  .mk-pos dt{font-size:var(--fs-xs);color:var(--ink-soft);margin:0 0 2px;}
  .mk-pos dd{margin:0;font-family:var(--mono);font-size:var(--fs-md);font-weight:500;color:var(--ink-strong);font-variant-numeric:tabular-nums;overflow-wrap:anywhere;}
  .mk-side h3{margin-top:0;}
  .mk-log{list-style:none;margin:0;padding:0;font-size:var(--fs-sm);line-height:1.45;border-top:1px solid var(--line-soft);}
  .mk-log li{padding:var(--s-2) 0;border-bottom:1px solid var(--line-soft);color:var(--ink);font-variant-numeric:tabular-nums;}
  .mk-log li.is-pass{color:var(--ink-faint);}
  .mk-log .mk-r{display:block;font-size:var(--fs-xs);color:var(--ink-faint);}
  .mk-log .mk-tag{font-weight:600;color:var(--ink-strong);}
  .mk-empty{font-size:var(--fs-sm);color:var(--ink-faint);margin:0;}
  .mk-fbk{margin:0 0 var(--s-5);border-top:1px solid var(--line-soft);}
  .mk-fbk > div{padding:var(--s-3) 0;border-bottom:1px solid var(--line-soft);}
  .mk-fbk dt{font-weight:600;color:var(--ink-strong);font-size:var(--fs-md);}
  .mk-fbk dt span{font-weight:500;color:var(--ink-soft);}
  .mk-fbk dd{margin:var(--s-1) 0 0;font-size:var(--fs-sm);line-height:1.6;color:var(--ink);max-width:62ch;font-variant-numeric:tabular-nums;}
  .mk-luck{border-left:3px solid var(--acc);padding:var(--s-2) 0 var(--s-2) var(--s-4);margin:0 0 var(--s-5);font-size:var(--fs-md);line-height:1.6;color:var(--ink);max-width:62ch;}
  .mk-result h3:first-child{margin-top:0;}
  .mk-result:focus{outline:none;}
"""

JS = r"""
(function(){
  'use strict';
  var MK = window.VPMK = {};
  function seeded(seed){
    var a = seed >>> 0;
    return function(){ a = (a + 0x6D2B79F5) | 0; var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function rd(x, dp){ var f = Math.pow(10, dp), y = Math.round(Math.abs(x) * f + 1e-7) / f; return x < 0 ? -y : y; }
  function f2(x){ var v = rd(x, 2); return (v < 0 ? '−' : '') + Math.abs(v).toFixed(2); }
  function money(x){ var v = rd(x, 2); return (v < 0 ? '−' : v > 0 ? '+' : '') + '£' + Math.abs(v).toFixed(2); }
  function inv(n){ return (n > 0 ? '+' : n < 0 ? '−' : '') + Math.abs(n); }

  var DIE = { v: [1, 2, 3, 4, 5, 6], die: true };
  var COIN = { v: [1, 0], coin: true };
  function dice(n){ var o = [], w = ['first', 'second', 'third']; for (var i = 0; i < n; i++) { o.push([w[i] + ' die', DIE]); } return o; }
  function coins(n){ var o = []; for (var i = 0; i < n; i++) { o.push(['toss ' + (i + 1), COIN]); } return o; }
  MK.CONTRACTS = [
    { id: 'sum2', name: 'Sum of two dice', rule: 'Two fair six-sided dice are rolled. The contract pays £1 for each point on the total.',
      parts: dice(2), pay: function(v){ return v[0] + v[1]; }, reveal: [0], maxW: 4 },
    { id: 'diecoin', name: 'A die times a coin', rule: 'A fair die is rolled and a fair coin is tossed. Heads counts as 1 and tails as 0, and the contract pays the die times the coin: the number rolled if heads, nothing if tails.',
      parts: [['die', DIE], ['coin', COIN]], pay: function(v){ return v[0] * v[1]; }, reveal: [1], maxW: 3 },
    { id: 'max3', name: 'Highest of three dice', rule: 'Three fair dice are rolled. The contract pays £1 for each point on the highest die.',
      parts: dice(3), pay: function(v){ return Math.max(v[0], v[1], v[2]); }, reveal: [0], maxW: 2 },
    { id: 'prod2', name: 'Product of two dice', rule: 'Two fair dice are rolled. The contract pays the first number times the second, in pounds.',
      parts: dice(2), pay: function(v){ return v[0] * v[1]; }, reveal: [0], maxW: 10 },
    { id: 'sum3', name: 'Sum of three dice', rule: 'Three fair dice are rolled. The contract pays £1 for each point on the total.',
      parts: dice(3), pay: function(v){ return v[0] + v[1] + v[2]; }, reveal: [0], maxW: 5 },
    { id: 'heads8', name: 'Heads in eight coin tosses', rule: 'A fair coin is tossed eight times. The contract pays £1 for each head.',
      parts: coins(8), pay: function(v){ return v.reduce(function(a, b){ return a + b; }, 0); }, reveal: [0, 1, 2, 3], maxW: 3 }
  ];
  MK.ROUNDS = 4; MK.PER_ROUND = 5; MK.P_INFORMED = 0.3; MK.P_NOISE_TRADES = 0.8;

  // Every outcome is equally likely, so fair value is a plain average over them.
  MK.dist = function(c, known){
    var n = c.parts.length, cur = new Array(n), s = 0, s2 = 0, k = 0, lo = Infinity, hi = -Infinity;
    (function go(i){
      if (i === n) { var x = c.pay(cur); s += x; s2 += x * x; k++; if (x < lo) { lo = x; } if (x > hi) { hi = x; } return; }
      var vs = known && known[i] != null ? [known[i]] : c.parts[i][1].v;
      for (var j = 0; j < vs.length; j++) { cur[i] = vs[j]; go(i + 1); }
    })(0);
    var ev = s / k; return { ev: ev, sd: Math.sqrt(Math.max(0, s2 / k - ev * ev)), lo: lo, hi: hi, n: k };
  };
  MK.revealText = function(g){
    var c = g.c;
    if (c.reveal.length > 1) {
      var hs = c.reveal.map(function(i){ return g.vals[i] ? 'heads' : 'tails'; }), h = c.reveal.reduce(function(a, i){ return a + g.vals[i]; }, 0);
      return 'The first ' + c.reveal.length + ' tosses came up ' + hs.join(', ') + ': ' + h + (h === 1 ? ' head' : ' heads') + ' so far.';
    }
    var i = c.reveal[0], p = c.parts[i];
    return p[1].coin ? 'The coin lands ' + (g.vals[i] ? 'heads.' : 'tails.') : 'The ' + p[0] + ' shows ' + g.vals[i] + '.';
  };
  MK.newGame = function(seed){
    var r = seeded(seed), c = MK.CONTRACTS[Math.floor(r() * MK.CONTRACTS.length)];
    var vals = c.parts.map(function(p){ return p[1].v[Math.floor(r() * p[1].v.length)]; });
    var known = c.parts.map(function(_, i){ return c.reveal.indexOf(i) >= 0 ? vals[i] : null; });
    return { seed: seed, r: r, c: c, vals: vals, X: c.pay(vals), stage: 1, round: 0, quotes: [], trades: [], inv: 0, cash: 0,
             limit: 10, cp: 0, quote: null, prior: MK.dist(c, null), post: MK.dist(c, known) };
  };
  MK.fair = function(g){ return g.stage >= 2 ? g.post : g.prior; };
  MK.validate = function(g, bid, ask){
    if (!isFinite(bid) || !isFinite(ask)) { return 'Enter a number for both the bid and the offer.'; }
    if (ask <= bid) { return 'The offer must be above the bid.'; }
    if (ask - bid > g.c.maxW + 1e-9) { return 'Keep the width (offer minus bid) to ' + g.c.maxW + ' or less.'; }
    if (bid < g.prior.lo - g.c.maxW || ask > g.prior.hi + g.c.maxW) { return 'Quote near the range the contract can pay, ' + g.prior.lo + ' to ' + g.prior.hi + '.'; }
    return '';
  };
  MK.setQuote = function(g, bid, ask){
    var err = MK.validate(g, bid, ask); if (err) { return { err: err }; }
    bid = rd(bid, 2); ask = rd(ask, 2);
    var f = MK.fair(g), q = { stage: g.stage, round: g.round, bid: bid, ask: ask, mid: (bid + ask) / 2, width: ask - bid, ev: f.ev, sd: f.sd, inv: g.inv };
    g.quote = q; g.quotes.push(q); return { q: q };
  };
  // One round: informed counterparties know the outcome and trade only when the quote is wrong;
  // the rest trade at random. One contract each. Trades that would break the limit are declined.
  MK.tradeRound = function(g){
    g.round++; var q = g.quote, out = [];
    for (var i = 0; i < MK.PER_ROUND; i++) {
      g.cp++; var informed = g.r() < MK.P_INFORMED, side = null;
      if (informed) { side = g.X > q.ask ? 'buy' : g.X < q.bid ? 'sell' : null; }
      else if (g.r() < MK.P_NOISE_TRADES) { side = g.r() < 0.5 ? 'buy' : 'sell'; }
      var t = { round: g.round, cp: g.cp, informed: informed, side: side, price: side === 'buy' ? q.ask : side === 'sell' ? q.bid : null, ev: q.ev, declined: false };
      if (side) {
        var d = side === 'buy' ? -1 : 1;   // a counterparty buying means you sell
        if (Math.abs(g.inv + d) > g.limit) { t.declined = true; } else { g.inv += d; g.cash -= d * t.price; }
      }
      t.inv = g.inv; out.push(t); g.trades.push(t);
    }
    return out;
  };

  MK.feedback = function(g){
    function sdx(q){ return Math.max(q.sd, 0.25); }
    var q1 = g.quotes.filter(function(q){ return q.stage === 1; }).pop(), q2 = g.quotes.filter(function(q){ return q.stage === 2; }).pop();
    var q4 = g.quotes.filter(function(q){ return q.stage === 4; }), all = g.quotes, out = [];
    // 1. centring
    var c1 = Math.abs(q1.mid - q1.ev) / sdx(q1), c2 = Math.abs(q2.mid - q2.ev) / sdx(q2), c = (c1 + c2) / 2;
    out.push({ key: 'centre', aspect: 'Centring on fair value', verdict: c <= 0.2 ? 'Well centred' : c <= 0.5 ? 'Close' : 'Off-centre',
      detail: 'First quote: mid ' + f2(q1.mid) + ' against a fair value of ' + f2(q1.ev) + ' (' + f2(Math.abs(q1.mid - q1.ev)) + ' away). After the news: mid ' + f2(q2.mid) +
        ' against ' + f2(q2.ev) + ' (' + f2(Math.abs(q2.mid - q2.ev)) + ' away). Before you hold a position, the middle of your quote should sit on the average payout.' });
    // 2. width
    var ratios = all.map(function(q){ return q.width / sdx(q); }), tight = ratios.filter(function(r){ return r < 0.3; }).length,
        wide = ratios.filter(function(r){ return r > 1.3; }).length, n = ratios.length;
    var wv = tight * 2 > n ? 'Tight for the uncertainty' : wide * 2 > n ? 'Wide for the uncertainty' : tight + wide === 0 ? 'Sensible for the uncertainty' : 'Mostly sensible';
    var wd = 'Your widths ran from ' + f2(Math.min.apply(null, all.map(function(q){ return q.width; }))) + ' to ' + f2(Math.max.apply(null, all.map(function(q){ return q.width; }))) +
      ', against a standard deviation of ' + f2(q1.sd) + ' before the news and ' + f2(q2.sd) + ' after. Roughly a third to just over one standard deviation is a sensible range here: much tighter and better-informed traders pick you off; much wider and, in a real market, other dealers would quote inside you and take the business (here the width limit stands in for that). ';
    if (q2.sd < q1.sd * 0.9) { wd += q2.width < q1.width - 1e-9 ? 'You narrowed your quote when the news cut the uncertainty, which is right.' : 'The news cut the uncertainty, but your quote did not get narrower.'; }
    else if (q2.sd > q1.sd * 1.1) { wd += q2.width > q1.width + 1e-9 ? 'The news made the outcome less certain and you widened, which is right.' : 'The news made the outcome less certain; a wider quote would have been reasonable.'; }
    out.push({ key: 'width', aspect: 'Width against uncertainty', verdict: wv, detail: wd });
    // 3. inventory
    var peak = g.trades.reduce(function(m, t){ return Math.max(m, Math.abs(t.inv)); }, 0), declined = g.trades.filter(function(t){ return t.declined; }).length;
    var need = q4.filter(function(q){ return Math.abs(q.inv) >= 2; }), good = need.filter(function(q){ return (q.mid - q.ev) * q.inv < 0 && Math.abs(q.mid - q.ev) >= 0.05; });
    var iv = !need.length ? 'Little to manage' : good.length === need.length ? 'Skewed well' : good.length ? 'Partly skewed' : 'Not skewed';
    out.push({ key: 'inventory', aspect: 'Managing inventory', verdict: iv,
      detail: 'Your position peaked at ' + peak + (peak === 1 ? ' contract' : ' contracts') + ' and finished at ' + inv(g.inv) + '. ' +
        (need.length ? 'You quoted ' + need.length + (need.length === 1 ? ' time' : ' times') + ' holding two or more contracts, and leaned against the position ' + good.length + ' of those times. ' : '') +
        'When long, moving your mid below fair value makes buyers likelier and sellers less likely, which brings the position back; when short, move it above.' +
        (declined ? ' ' + declined + (declined === 1 ? ' trade was' : ' trades were') + ' declined because you were at your limit of ' + g.limit + '.' : '') });
    // 4. reaction to news
    var move = q2.ev - q1.ev, yours = q2.mid - q1.mid, near = 0.25 * sdx(q2), rv, extra = '';
    if (Math.abs(q2.mid - q2.ev) <= near) { rv = Math.abs(move) < 0.01 && Math.abs(yours) < 0.01 ? 'Rightly held' : 'Reacted well'; }
    else if (Math.abs(move) < 0.01) { rv = Math.abs(yours) < 0.01 ? 'Rightly held' : 'Moved without reason'; }
    else if (Math.abs(yours) < 0.01) { rv = 'Did not react'; }
    else if (yours * move < 0) { rv = 'Moved the wrong way'; }
    else if (Math.abs(yours - move) <= near) { rv = 'Moved by the right amount';
      extra = ' Your first quote was off-centre, though, so the new one is too: aim for the new fair value, not just the change.'; }
    else { rv = Math.abs(yours) < Math.abs(move) ? 'Right way, not far enough' : 'Right way, too far'; }
    out.push({ key: 'news', aspect: 'Reacting to information', verdict: rv,
      detail: MK.revealText(g) + (Math.abs(move) < 0.005 ? ' That left fair value unchanged at ' + f2(q2.ev) : ' That moved fair value from ' + f2(q1.ev) + ' to ' + f2(q2.ev)) +
        '; your mid moved from ' + f2(q1.mid) + ' to ' + f2(q2.mid) + '.' + extra });
    return out;
  };
  MK.settle = function(g){
    var X = g.X, inf = { n: 0, pnl: 0, edge: 0 }, un = { n: 0, pnl: 0, edge: 0 };
    g.trades.forEach(function(t){
      if (!t.side || t.declined) { return; }
      var you = t.side === 'buy' ? -1 : 1, e = you * (t.ev - t.price), real = you * (X - t.price), b = t.informed ? inf : un;
      b.n++; b.pnl += real; b.edge += e;
    });
    var realised = g.cash + g.inv * X;
    return { X: X, realised: realised, edge: inf.edge + un.edge, adverse: inf.pnl - inf.edge, chance: un.pnl - un.edge,
             informed: inf, uninformed: un, feedback: MK.feedback(g) };
  };

  // ---------- the page ----------
  var $ = function(id){ return document.getElementById(id); };
  if (!$('mk-app')) { return; }
  var g = null, form = $('mk-form'), bidIn = $('mk-bid'), askIn = $('mk-ask'), act = null;
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(s){
    s = String(s || '').replace(/[−–]/g, '-').replace(/[\s,£]/g, '');
    return /^-?(\d+\.?\d*|\.\d+)$/.test(s) ? Number(s) : NaN;
  }
  function steps(){
    Array.prototype.forEach.call($('mk-steps').children, function(li, i){
      var s = i + 1; li.className = s < g.stage ? 'is-done' : '';
      if (s === g.stage) { li.setAttribute('aria-current', 'step'); } else { li.removeAttribute('aria-current'); }
    });
  }
  function side(){
    $('mk-inv').textContent = inv(g.inv);
    $('mk-cash').textContent = money(g.cash);
    $('mk-fv').textContent = g.fvShown ? f2(MK.fair(g).ev) : '–';
    $('mk-qf').textContent = g.quote && g.stage >= 3 ? f2(g.quote.bid) + ' / ' + f2(g.quote.ask) : '–';
    var fills = g.trades.filter(function(t){ return t.side && !t.declined; }).length;
    $('mk-fills').textContent = String(fills);
    var lines = g.trades.slice().reverse().map(function(t){
      var tag = g.stage === 5 ? ' <span class="mk-tag">' + (t.informed ? 'Informed' : 'Uninformed') + '</span>' : '';
      var txt = !t.side ? 'Did not trade' : t.declined ? 'Wanted to ' + (t.side === 'buy' ? 'buy' : 'sell') + '; declined, you were at your limit'
        : (t.side === 'buy' ? 'Bought 1 from you at ' : 'Sold 1 to you at ') + f2(t.price);
      return '<li' + (!t.side || t.declined ? ' class="is-pass"' : '') + '><span class="mk-r">Round ' + t.round + ' · Counterparty ' + t.cp + tag + '</span>' + txt + '</li>';
    });
    $('mk-log').innerHTML = lines.join('');
    $('mk-log-empty').hidden = !!lines.length;
  }
  function stageText(h, p){ $('mk-stage-h').textContent = h; $('mk-stage-p').textContent = p; }
  function setForm(on, label){
    bidIn.readOnly = askIn.readOnly = !on; $('mk-submit').disabled = !on; $('mk-submit').hidden = !on;
    if (label) { $('mk-submit').textContent = label; }
  }
  function setAct(label, fn){ var b = $('mk-act'); act = fn; b.hidden = !fn; if (label) { b.textContent = label; } }
  function fb(html){ $('mk-fb').innerHTML = html; }

  function start(seed){
    g = MK.newGame(seed); g.fvShown = false;
    if (window.vpTrack) { vpTrack('mm_start', { game: g.c.name }); }
    $('mk-seed').textContent = String(seed);
    $('mk-name').textContent = g.c.name; $('mk-rule').textContent = g.c.rule;
    $('mk-info').hidden = true; $('mk-result').hidden = true; $('mk-result').innerHTML = '';
    $('mk-rules').textContent = 'Rules: the offer must be above the bid, and no more than ' + g.c.maxW + ' above it. One contract per trade; position limit ±' + g.limit + '.';
    bidIn.value = ''; askIn.value = ''; $('mk-err').textContent = ''; fb('');
    stageText('Stage 1: make a market', 'Quote a bid (the price you would buy at) and an offer (the price you would sell at). Think about the average payout and how uncertain it is.');
    setForm(true, 'Submit quote'); setAct(null, null); steps(); side();
  }
  function describeQuote(q, f){
    var off = q.mid - f.ev;
    return 'Your mid, ' + f2(q.mid) + ', is ' + (Math.abs(off) < 0.005 ? 'exactly on fair value' : f2(Math.abs(off)) + (off > 0 ? ' above' : ' below') + ' fair value') +
      (f.sd < 1e-9 ? '; your width is ' + f2(q.width) + ', and the payout is now certain, so a narrow quote around it carries no risk.'
        : '; your width, ' + f2(q.width) + ', is ' + f2(q.width / f.sd) + ' standard deviations.');
  }
  function summary(ts){
    var b = ts.filter(function(t){ return t.side === 'buy' && !t.declined; }), s = ts.filter(function(t){ return t.side === 'sell' && !t.declined; });
    var d = ts.filter(function(t){ return t.declined; }).length;
    if (!b.length && !s.length) { return 'Nobody traded this round' + (d ? ' (' + d + ' declined at your limit)' : '') + '. Your position is ' + inv(g.inv) + '.'; }
    return (b.length ? b.length + ' bought from you at ' + f2(g.quote.ask) : '') + (b.length && s.length ? '; ' : '') +
      (s.length ? s.length + ' sold to you at ' + f2(g.quote.bid) : '') + (d ? '; ' + d + ' declined at your limit' : '') + '. Your position is now ' + inv(g.inv) + '.';
  }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    if (!g || $('mk-submit').disabled) { return; }
    var r = MK.setQuote(g, num(bidIn.value), num(askIn.value));
    $('mk-err').textContent = r.err || '';
    bidIn.setAttribute('aria-invalid', r.err ? 'true' : 'false'); askIn.setAttribute('aria-invalid', r.err ? 'true' : 'false');
    if (r.err) { return; }
    var q = r.q, f = MK.fair(g);
    if (g.stage === 1) {
      g.fvShown = true;
      fb('<p>Fair value is <b>' + f2(f.ev) + '</b>: the average payout over every equally likely outcome. It can pay from ' + f.lo + ' to ' + f.hi +
        ', with a standard deviation of ' + f2(f.sd) + '.</p><p>' + describeQuote(q, f) + '</p>');
      setForm(false); setAct('Reveal information', toStage2);
    } else if (g.stage === 2) {
      var p = g.prior;
      fb('<p>Fair value is now <b>' + f2(f.ev) + '</b> (it was ' + f2(p.ev) + '), and the standard deviation is ' + f2(f.sd) + ' (it was ' + f2(p.sd) + '). Your mid moved from ' +
        f2(g.quotes[0].mid) + ' to ' + f2(q.mid) + '.</p><p>' + describeQuote(q, f) + '</p>');
      setForm(false); setAct('Open trading', toStage3);
    } else if (g.stage === 4) {
      var ts = MK.tradeRound(g);
      fb('<p>Round ' + g.round + ' at ' + f2(q.bid) + ' / ' + f2(q.ask) + ': ' + summary(ts) + '</p>');
      if (g.round >= MK.ROUNDS) { setForm(false); setAct('Settle the contract', toStage5); }
      else { stageText('Stage 4: manage your position (round ' + (g.round + 1) + ' of ' + MK.ROUNDS + ')', $('mk-stage-p').textContent); setForm(true, 'Quote and trade round ' + (g.round + 1)); }
    }
    side();
    if (!$('mk-act').hidden) { $('mk-act').focus(); }
  });
  function toStage2(){
    g.stage = 2; $('mk-info').textContent = MK.revealText(g); $('mk-info').hidden = false; fb('');
    stageText('Stage 2: new information', 'Part of the outcome is now known. Update your quote for what you know now.');
    setForm(true, 'Update quote'); setAct(null, null); steps(); side(); bidIn.focus();
  }
  function toStage3(){
    g.stage = 3; fb('');
    stageText('Stage 3: counterparties trade', MK.PER_ROUND + ' counterparties see your quote. Some trade at random; some already know the outcome and trade only when your quote is wrong. You cannot tell which is which.');
    setForm(false); setAct('Trade round 1', function(){
      var ts = MK.tradeRound(g);
      fb('<p>Round 1 at ' + f2(g.quote.bid) + ' / ' + f2(g.quote.ask) + ': ' + summary(ts) + '</p>');
      setAct('Manage your position', toStage4); side(); $('mk-act').focus();
    });
    steps(); side(); $('mk-act').focus();
  }
  function toStage4(){
    g.stage = 4; fb('');
    stageText('Stage 4: manage your position (round 2 of ' + MK.ROUNDS + ')', 'Adjust your quote before each round. Holding a long position, a lower quote attracts buyers and deters sellers; holding a short one, a higher quote does the opposite. Watch for prices that only the informed want to trade at.');
    setForm(true, 'Quote and trade round 2'); setAct(null, null); steps(); side(); bidIn.focus();
  }
  function toStage5(){
    g.stage = 5; var r = MK.settle(g); setForm(false); fb('');
    if (window.vpTrack) { vpTrack('mm_done', { game: g.c.name, rounds: g.round }); }
    stageText('Stage 5: settlement', 'The contract pays ' + r.X + '. ' + g.c.rule.split('.')[0] + ': the outcome was ' + g.vals.map(function(v, i){ return g.c.parts[i][1].coin ? (v ? 'H' : 'T') : v; }).join(', ') + '.');
    var rows = g.quotes.map(function(q){
      return '<tr><td>' + (q.stage === 1 ? 'First quote' : q.stage === 2 ? 'After the news' : 'Round ' + (q.round + 1)) + '</td><td class="n">' + f2(q.bid) + ' / ' + f2(q.ask) +
        '</td><td class="n">' + f2(q.ev) + '</td><td class="n">' + inv(q.inv) + '</td></tr>'; }).join('');
    var h = '<h3>Profit and loss</h3><dl class="dr-kpis">' +
      '<div><dt>Realised P&amp;L</dt><dd id="mk-pnl">' + money(r.realised) + '</dd></div>' +
      '<div><dt>Edge at fair value</dt><dd>' + money(r.edge) + '</dd></div>' +
      '<div><dt>Cost of informed flow</dt><dd>' + money(r.adverse) + '</dd></div>' +
      '<div><dt>Luck on random flow</dt><dd>' + money(r.chance) + '</dd></div></dl>' +
      '<p class="dr-note">Edge is what your trades were worth at the fair value you knew when you made them. Informed counterparties traded ' + r.informed.n +
      ' times with you, and those trades ' + (r.adverse > 0.005
        ? 'came out ' + money(r.adverse).slice(1) + ' better than that edge, which can happen only when your offer was below fair value or your bid above it; normally informed flow costs you money, and that cost is adverse selection.'
        : 'cost you ' + money(-r.adverse).replace('+', '') + ' against that edge: that is adverse selection.') + ' The rest is the luck of the final outcome on ' +
      r.uninformed.n + ' random trades. The three add up to your realised P&amp;L.</p>' +
      '<p class="mk-luck">A well-reasoned quote can lose money by chance, and a poor one can make money. Judge this game by the four checks below rather than by the P&amp;L alone.</p>' +
      '<h3>Your quotes</h3><dl class="mk-fbk">' + r.feedback.map(function(x){
        return '<div data-k="' + x.key + '"><dt>' + esc(x.aspect) + ': <span>' + esc(x.verdict) + '</span></dt><dd>' + esc(x.detail) + '</dd></div>'; }).join('') + '</dl>' +
      '<div class="dr-tbl-wrap" tabindex="0" role="region" aria-label="Every quote you made"><table class="dr-tbl"><caption>Every quote you made</caption><thead><tr><th scope="col">When</th><th scope="col" class="n">Bid / offer</th>' +
      '<th scope="col" class="n">Fair</th><th scope="col" class="n">Held</th></tr></thead><tbody>' + rows + '</tbody></table></div>';
    var box = $('mk-result'); box.innerHTML = h; box.hidden = false;
    setAct('Play a new game', newGame); steps(); side(); box.focus();
  }
  function newGame(){ start(1 + Math.floor(Math.random() * 999999)); bidIn.focus(); }
  $('mk-act').addEventListener('click', function(){ if (act) { act(); } });
  $('mk-new').addEventListener('click', newGame);
  var m = /[?&]seed=(\d+)/.exec(location.search);
  start(m ? +m[1] : 1 + Math.floor(Math.random() * 999999));
})();
"""


def body(esc, site):
    o = []
    o.append(f'  <p class="crumb"><a href="{site}/">ViewPrep</a> / Market-making practice</p>')
    o.append("  <h1>Market-making practice</h1>")
    o.append('  <p class="lede">Make a two-way price on a simple dice or coin contract, update it when you learn something, '
             "and trade with counterparties who may know more than you. An introductory, fictional simulator: it teaches "
             "the reasoning, not any real market.</p>")
    o.append('  <section class="dr-panel dr-wide" id="mk-app" aria-labelledby="mk-name">')
    o.append('    <div class="mk-head"><p class="mk-game">Game <span id="mk-seed"></span></p>'
             '<button class="btn-text" type="button" id="mk-new">New game</button></div>')
    o.append('    <ol class="mk-steps" id="mk-steps" aria-label="Stages">'
             + "".join(f"<li><b>{i}</b>{name}</li>" for i, name in
                       enumerate(["Quote", "Reveal", "Trade", "Manage", "Settle"], 1)) + "</ol>")
    o.append('    <div class="mk-grid">')
    o.append('      <div class="mk-main">')
    o.append('        <h2 class="mk-name" id="mk-name">Contract</h2>')
    o.append('        <p class="mk-rule" id="mk-rule"></p>')
    o.append('        <p class="mk-info" id="mk-info" hidden></p>')
    o.append('        <h3 class="mk-stage" id="mk-stage-h"></h3>')
    o.append('        <p class="dr-note" id="mk-stage-p"></p>')
    o.append('        <form class="mk-form" id="mk-form" novalidate autocomplete="off">'
             '<div class="dr-field"><label for="mk-bid">Bid <small>you buy</small></label>'
             '<input class="dr-input" id="mk-bid" type="text" inputmode="decimal" autocomplete="off" spellcheck="false" aria-describedby="mk-rules mk-err"></div>'
             '<div class="dr-field"><label for="mk-ask">Offer <small>you sell</small></label>'
             '<input class="dr-input" id="mk-ask" type="text" inputmode="decimal" autocomplete="off" spellcheck="false" aria-describedby="mk-rules mk-err"></div>'
             '<button class="btn" type="submit" id="mk-submit">Submit quote</button></form>')
    o.append('        <p class="mk-rules" id="mk-rules"></p>')
    o.append('        <p class="dr-err" id="mk-err" role="alert"></p>')
    o.append('        <div class="mk-fb" id="mk-fb" aria-live="polite"></div>')
    o.append('        <div class="dr-actions"><button class="btn" type="button" id="mk-act" hidden>Continue</button></div>')
    o.append('        <div class="mk-result" id="mk-result" tabindex="-1" hidden></div>')
    o.append("      </div>")
    o.append('      <aside class="mk-side" aria-labelledby="mk-pos-h">')
    o.append('        <h3 id="mk-pos-h">Your position</h3>')
    o.append('        <dl class="mk-pos">'
             '<div><dt>Inventory</dt><dd id="mk-inv">0</dd></div>'
             '<div><dt>Cash</dt><dd id="mk-cash">&pound;0.00</dd></div>'
             '<div><dt>Fair value</dt><dd id="mk-fv">&ndash;</dd></div>'
             '<div><dt>Quote in force</dt><dd id="mk-qf">&ndash;</dd></div>'
             '<div><dt>Trades</dt><dd id="mk-fills">0</dd></div></dl>')
    o.append('        <h3>Trade log</h3>')
    o.append('        <p class="mk-empty" id="mk-log-empty">No trades yet.</p>')
    o.append('        <ol class="mk-log" id="mk-log"></ol>')
    o.append("      </aside>")
    o.append("    </div>")
    o.append("  </section>")
    o.append('  <div class="dr-prose">')
    o.append("  <h2>How the simulation works</h2>")
    o.append("  <ul>")
    o.append("    <li><b>Fair value</b> is the average payout over every equally likely outcome. "
             "The standard deviation measures how far the payout typically lands from it.</li>")
    o.append("    <li><b>Your quote</b> is a bid, where you buy, and an offer, where you sell. "
             "The gap between them is your width; the point halfway is your mid.</li>")
    o.append("    <li><b>Counterparties</b> arrive five a round for four rounds. About three in ten are informed: they "
             "already know the outcome and trade only when your price is wrong. The rest trade at random. "
             "Each trade is one contract.</li>")
    o.append("    <li><b>Settlement</b>: the contract pays its outcome. Your P&amp;L is the cash from your trades plus "
             "your final position times the payout.</li>")
    o.append("  </ul>")
    o.append("  <h2>What a good quote looks like</h2>")
    o.append("  <p>Centre on fair value before you hold a position. Make the width reflect how uncertain the payout is, and "
             "narrow it when news removes uncertainty. When you have built up a position, lean your quote against it so the "
             "next trade is more likely to reduce it. And when news arrives, move your whole quote at once rather than nudging it.</p>")
    o.append("  <p>Losing money on a single game does not mean you quoted badly: one roll of the dice can swamp a "
             "small edge. That is why the feedback looks at the quotes themselves. For quick arithmetic practice, try the "
             f'<a href="{site}/mental-maths.html">mental maths trainer</a>.</p>')
    o.append("  </div>")
    o.append('  <script src="/assets/vplog.js" defer></script>')
    o.append("  <script>" + JS + "</script>")
    return "\n".join(o)
