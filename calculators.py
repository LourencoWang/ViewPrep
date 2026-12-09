"""The calculators page: six interview formulas you can change and watch move.

Imported by build_pages.py, which wraps the body in the shared head() and
footer(). Each calculator is a short form; the arithmetic runs in the browser
and shows its working line by line, with the numbers substituted, so the page
teaches the method rather than only giving an answer. Defaults match the
worked examples on the cards, so the first thing you see agrees with the deck.
"""

SLUG = "calculators.html"
TITLE = "Finance interview calculators: DCF, WACC, LBO and more | ViewPrep"
DESC = ("Six free calculators for finance interviews: terminal value, WACC, a paper LBO, "
        "accretion and dilution, covenant headroom, and bond price and duration. Each shows its working.")

# (id, title, deck to practise, deck name, one-line intro, inputs)
# inputs: (key, label, default, unit) where unit is "m" (pounds millions), "%", "x", "yrs", "p" (pounds per share), "n" (plain)
CALCS = [
    ("tv", "Terminal value", "ibdcf", "DCF",
     "The value of every year after the forecast, using the perpetuity growth method.",
     [("fcf", "Free cash flow in the final forecast year", 70, "m"),
      ("r", "Discount rate (WACC)", 10, "%"),
      ("g", "Long-term growth rate", 2, "%"),
      ("n", "Years in the forecast", 5, "yrs")]),
    ("wacc", "WACC", "ibdcf", "DCF",
     "The blended return that lenders and shareholders require, weighted by how much of each the business uses.",
     [("e", "Equity value", 800, "m"),
      ("d", "Debt", 200, "m"),
      ("ke", "Cost of equity", 11, "%"),
      ("kd", "Pre-tax cost of debt", 8, "%"),
      ("t", "Tax rate", 25, "%")]),
    ("lbo", "Paper LBO", "pelbo", "LBO",
     "Buy with borrowed money, grow the profits, repay some debt, sell. What does the sponsor make?",
     [("ebitda", "EBITDA at entry", 100, "m"),
      ("em", "Entry multiple", 10, "x"),
      ("lev", "Debt at entry, as a multiple of EBITDA", 6, "x"),
      ("g", "EBITDA growth a year", 5, "%"),
      ("yrs", "Years held", 5, "yrs"),
      ("xm", "Exit multiple", 10, "x"),
      ("repay", "Debt repaid from cash flow over the hold", 200, "m")]),
    ("ad", "Accretion and dilution", "ibmna", "M&A",
     "Does the buyer's earnings per share go up or down after the deal?",
     [("ani", "Buyer's net income", 500, "m"),
      ("ash", "Buyer's shares in issue (millions)", 100, "n"),
      ("px", "Buyer's share price", 60, "p"),
      ("tni", "Target's net income", 60, "m"),
      ("price", "Price paid for the target's equity", 900, "m"),
      ("stock", "Share of the price paid in new shares", 50, "%"),
      ("kd", "Interest rate on new debt (pre-tax)", 6, "%"),
      ("t", "Tax rate", 25, "%"),
      ("syn", "Pre-tax synergies a year", 0, "m")]),
    ("cov", "Covenant headroom", "pccovenants", "Covenants",
     "How far can profits fall before the borrower breaks its loan terms?",
     [("ebitda", "EBITDA", 50, "m"),
      ("nd", "Net debt", 200, "m"),
      ("maxlev", "Maximum leverage allowed", 5, "x"),
      ("int", "Interest paid a year", 16, "m"),
      ("mincov", "Minimum interest cover allowed", 2, "x")]),
    ("bond", "Bond price and duration", "awmfixedincome", "Fixed income",
     "What the bond is worth at today's yield, and how much its price moves when yields move.",
     [("face", "Face value", 100, "p"),
      ("c", "Coupon rate (paid once a year)", 5, "%"),
      ("yrs", "Years to maturity", 5, "yrs"),
      ("y", "Yield to maturity", 6, "%")]),
]

UNIT_PRE = {"m": "&pound;", "p": "&pound;"}
UNIT_POST = {"m": "m", "%": "%", "x": "x", "yrs": "years"}

CSS = """
  .calc-index{display:flex;flex-wrap:wrap;gap:var(--s-2);margin:0 0 var(--s-7);padding:0;list-style:none;}
  .calc-index a{display:inline-flex;align-items:center;min-height:var(--control-h);padding:0 var(--s-4);
    border:1px solid var(--line);border-radius:var(--r-1);color:var(--ink);text-decoration:none;
    font-size:var(--fs-sm);font-weight:600;background:var(--surface);}
  .calc-index a:hover{border-color:var(--ink);}
  .calc{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-2);
    padding:0 var(--s-6) var(--s-6);margin:0 0 var(--s-6);box-shadow:var(--shadow-card);scroll-margin-top:var(--s-6);}
  .calc-head{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:var(--s-2) var(--s-4);
    margin:0 calc(-1 * var(--s-6)) var(--s-5);padding:var(--s-3) var(--s-6);border-bottom:var(--rule);}
  .calc-head h2{font-family:var(--display);font-weight:700;font-size:var(--fs-xl);letter-spacing:var(--tr-heading);margin:0;}
  .calc-head a{font-size:var(--fs-sm);color:var(--link);text-decoration:none;white-space:nowrap;}
  .calc-head a:hover{text-decoration:underline;text-underline-offset:3px;}
  .calc-intro{color:var(--ink-soft);font-size:var(--fs-md);line-height:1.6;margin:0 0 var(--s-5);}
  .calc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(14rem,1fr));gap:var(--s-4);margin:0 0 var(--s-5);}
  .calc-field{display:flex;flex-direction:column;gap:var(--s-1);}
  .calc-field label{font-size:var(--fs-xs);color:var(--ink-soft);line-height:1.35;}
  .calc-in{display:flex;align-items:center;border:1px solid var(--line);border-radius:var(--r-1);background:var(--bg);
    min-height:var(--control-h);padding:0 var(--s-3);gap:var(--s-1);}
  .calc-in:focus-within{outline:2px solid var(--focus);outline-offset:1px;border-color:var(--focus);}
  .calc-in input{flex:1 1 auto;min-width:0;border:0;background:transparent;color:var(--ink);
    font-family:var(--body);font-size:var(--fs-md);font-variant-numeric:tabular-nums;padding:0;outline:none;}
  .calc-u{color:var(--ink-faint);font-size:var(--fs-sm);}
  .calc-out{border-top:var(--rule-strong);padding-top:var(--s-4);}
  .calc-main{display:flex;flex-wrap:wrap;gap:var(--s-4) var(--s-7);margin:0 0 var(--s-4);}
  .calc-kpi dt{font-size:var(--fs-label);font-weight:700;letter-spacing:var(--tr-label);text-transform:uppercase;color:var(--ink-faint);margin:0 0 var(--s-1);}
  .calc-kpi dd{margin:0;font-family:var(--display);font-weight:800;font-size:clamp(1.5rem,1.2rem + 1.2vw,2rem);
    font-variant-numeric:tabular-nums;color:var(--ink);}
  .calc-work{list-style:none;margin:0 0 var(--s-4);padding:0;font-size:var(--fs-sm);line-height:1.6;color:var(--ink-soft);
    font-variant-numeric:tabular-nums;}
  .calc-work li{padding:var(--s-1) 0;border-bottom:var(--rule);}
  .calc-work b{color:var(--ink);font-weight:600;}
  .calc-note{margin:0;padding-left:var(--s-4);border-left:2px solid var(--accent);color:var(--ink);font-size:var(--fs-md);line-height:1.6;}
  .calc-err{color:var(--red);font-size:var(--fs-sm);margin:0 0 var(--s-3);}
  .calc-sens{border-collapse:collapse;margin:0 0 var(--s-4);font-size:var(--fs-sm);font-variant-numeric:tabular-nums;}
  .calc-sens th,.calc-sens td{padding:var(--s-1) var(--s-3);border:var(--rule);text-align:right;}
  .calc-sens th{color:var(--ink-faint);font-weight:600;}
  .calc-sens .is-base{color:var(--ink);font-weight:700;background:var(--hover);}
  .calc-reset{margin-top:var(--s-4);background:none;border:0;padding:0;color:var(--link);font-size:var(--fs-sm);cursor:pointer;}
  .calc-reset:hover{text-decoration:underline;text-underline-offset:3px;}
  @media (max-width:640px){
    .calc{padding:0 var(--s-4) var(--s-5);}
    .calc-head{margin:0 calc(-1 * var(--s-4)) var(--s-4);padding:var(--s-3) var(--s-4);}
  }
"""

JS = r"""
(function(){
  function f1(x){ return (Math.round(x * 10) / 10).toLocaleString('en-GB', {minimumFractionDigits: 1, maximumFractionDigits: 1}); }
  function f2(x){ return (Math.round(x * 100) / 100).toLocaleString('en-GB', {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
  function m(x){ return (x < 0 ? '−£' : '£') + f1(Math.abs(x)) + 'm'; }
  function pc(x, d){ return (d === 2 ? f2(x) : f1(x)) + '%'; }
  function mx(x){ return f2(x) + 'x'; }
  function v(form, k){ var n = parseFloat(form.elements[k].value); return isFinite(n) ? n : NaN; }

  var CALC = {
    tv: function(i){
      var r = i.r / 100, g = i.g / 100;
      if (g >= r) { return { err: 'The growth rate must be below the discount rate, or the formula gives an infinite (or negative) value.' }; }
      var tv = i.fcf * (1 + g) / (r - g), pv = tv / Math.pow(1 + r, i.n);
      var rows = [], gs = [i.g - 1, i.g, i.g + 1], rs = [i.r - 1, i.r, i.r + 1];
      var sens = '<table class="calc-sens"><tr><th>WACC ↓ / growth →</th>' +
        gs.map(function(x){ return '<th>' + pc(x) + '</th>'; }).join('') + '</tr>' +
        rs.map(function(rr){
          return '<tr><th>' + pc(rr) + '</th>' + gs.map(function(gg){
            var val = gg / 100 >= rr / 100 ? 'n/a' : m(i.fcf * (1 + gg / 100) / (rr / 100 - gg / 100));
            return '<td' + (rr === i.r && gg === i.g ? ' class="is-base"' : '') + '>' + val + '</td>';
          }).join('') + '</tr>';
        }).join('') + '</table>';
      var hi = i.fcf * (1 + g + 0.01) / (r - g - 0.01);
      return {
        kpis: [['Terminal value', m(tv)], ['Worth today', m(pv)], ['Implied multiple of final cash flow', mx(tv / i.fcf)]],
        work: [
          'Next year’s cash flow = ' + m(i.fcf) + ' × (1 + ' + pc(i.g) + ') = <b>' + m(i.fcf * (1 + g)) + '</b>',
          'Terminal value = ' + m(i.fcf * (1 + g)) + ' ÷ (' + pc(i.r) + ' − ' + pc(i.g) + ') = <b>' + m(tv) + '</b>',
          'Discounted back ' + i.n + ' years: ' + m(tv) + ' ÷ (1 + ' + pc(i.r) + ')<sup>' + i.n + '</sup> = <b>' + m(pv) + '</b>'
        ],
        extra: sens,
        note: (r - g > 0.011
          ? 'One extra point of growth takes the terminal value from ' + m(tv) + ' to ' + m(hi) + ' (' + (hi >= tv ? '+' : '') + f1((hi / tv - 1) * 100) + '%). '
          : '') + 'The gap between the discount rate and growth drives everything, which is why interviewers ask you to sanity-check the growth rate against long-run inflation.'
      };
    },
    wacc: function(i){
      var tot = i.e + i.d;
      if (tot <= 0) { return { err: 'Enter a positive equity value or debt.' }; }
      var we = i.e / tot, wd = i.d / tot, kdat = i.kd * (1 - i.t / 100), w = we * i.ke + wd * kdat;
      return {
        kpis: [['WACC', pc(w, 2)], ['After-tax cost of debt', pc(kdat, 2)], ['Debt share of funding', pc(wd * 100)]],
        work: [
          'Weights: equity ' + m(i.e) + ' ÷ ' + m(tot) + ' = <b>' + pc(we * 100) + '</b>; debt ' + m(i.d) + ' ÷ ' + m(tot) + ' = <b>' + pc(wd * 100) + '</b>',
          'After-tax cost of debt = ' + pc(i.kd) + ' × (1 − ' + pc(i.t) + ') = <b>' + pc(kdat, 2) + '</b>',
          'WACC = ' + pc(we * 100) + ' × ' + pc(i.ke) + ' + ' + pc(wd * 100) + ' × ' + pc(kdat, 2) + ' = <b>' + pc(w, 2) + '</b>'
        ],
        note: 'Debt is cheaper because interest is tax-deductible and lenders are paid first. But more debt makes the equity riskier, so in practice the cost of equity rises as you add debt: you cannot cut WACC for ever by borrowing.'
      };
    },
    lbo: function(i){
      var ev = i.ebitda * i.em, debt = i.ebitda * i.lev, eq = ev - debt;
      if (eq <= 0) { return { err: 'Debt is larger than the price paid, so the sponsor puts in no equity. Lower the debt multiple.' }; }
      if (i.yrs <= 0) { return { err: 'Enter a holding period of at least one year.' }; }
      var xe = i.ebitda * Math.pow(1 + i.g / 100, i.yrs), xev = xe * i.xm, xd = Math.max(0, debt - i.repay), xeq = xev - xd;
      var moic = xeq / eq, irr = moic > 0 ? (Math.pow(moic, 1 / i.yrs) - 1) * 100 : NaN;
      var b1 = (xe - i.ebitda) * i.em, b2 = (i.xm - i.em) * xe, b3 = debt - xd;
      return {
        kpis: [['Money multiple (MOIC)', mx(moic)], ['IRR', isFinite(irr) ? pc(irr) : 'n/a'], ['Equity in → out', m(eq) + ' → ' + m(xeq)]],
        work: [
          'Entry: ' + m(i.ebitda) + ' × ' + mx(i.em) + ' = <b>' + m(ev) + '</b>, funded by ' + m(debt) + ' of debt and <b>' + m(eq) + '</b> of equity',
          'Exit EBITDA = ' + m(i.ebitda) + ' × (1 + ' + pc(i.g) + ')<sup>' + i.yrs + '</sup> = <b>' + m(xe) + '</b>; exit value × ' + mx(i.xm) + ' = <b>' + m(xev) + '</b>',
          'Debt left = ' + m(debt) + ' − ' + m(Math.min(i.repay, debt)) + ' = ' + m(xd) + ', so equity out = <b>' + m(xeq) + '</b>',
          'MOIC = ' + m(xeq) + ' ÷ ' + m(eq) + ' = <b>' + mx(moic) + '</b>; IRR = ' + mx(moic) + '<sup>1/' + i.yrs + '</sup> − 1 = <b>' + (isFinite(irr) ? pc(irr) : 'n/a') + '</b>',
          'Where the gain came from: EBITDA growth ' + m(b1) + ', change in multiple ' + m(b2) + ', debt repaid ' + m(b3) + ' (total ' + m(b1 + b2 + b3) + ')'
        ],
        note: 'Shortcuts worth knowing: 2x in 5 years is about 15% a year, 2.5x about 20%, 3x about 25%. Notice how the same profit growth gives a bigger multiple on a smaller equity cheque: that is leverage at work, and it cuts both ways.'
      };
    },
    ad: function(i){
      if (i.ash <= 0 || i.px <= 0) { return { err: 'Enter a positive share count and share price.' }; }
      var eps0 = i.ani / i.ash, sv = i.price * i.stock / 100, dv = i.price - sv, ns = sv / i.px;
      var intx = dv * i.kd / 100 * (1 - i.t / 100), syn = i.syn * (1 - i.t / 100);
      var ni = i.ani + i.tni + syn - intx, eps1 = ni / (i.ash + ns), chg = (eps1 / eps0 - 1) * 100;
      var buyYield = eps0 / i.px * 100, tgtYield = i.price > 0 ? i.tni / i.price * 100 : 0;
      var kdat = i.kd * (1 - i.t / 100), costMix = (i.stock / 100) * buyYield + (1 - i.stock / 100) * kdat;
      return {
        kpis: [['Pro forma EPS', '£' + f2(eps1)], ['Standalone EPS', '£' + f2(eps0)],
               [chg >= 0 ? 'Accretive by' : 'Dilutive by', pc(Math.abs(chg), 2)]],
        work: [
          'Paid in shares ' + m(sv) + ' ÷ £' + f2(i.px) + ' = <b>' + f2(ns) + 'm new shares</b>; paid with debt ' + m(dv),
          'Interest after tax = ' + m(dv) + ' × ' + pc(i.kd) + ' × (1 − ' + pc(i.t) + ') = <b>' + m(intx) + '</b>' + (i.syn ? '; synergies after tax = <b>' + m(syn) + '</b>' : ''),
          'Combined net income = ' + m(i.ani) + ' + ' + m(i.tni) + (i.syn ? ' + ' + m(syn) : '') + ' − ' + m(intx) + ' = <b>' + m(ni) + '</b>',
          'Pro forma EPS = ' + m(ni) + ' ÷ ' + f2(i.ash + ns) + 'm shares = <b>£' + f2(eps1) + '</b>',
          'Shortcut: target earnings yield at this price ' + pc(tgtYield, 2) + ' vs blended cost of paying (buyer earnings yield ' + pc(buyYield, 2) + ' on the share part, ' + pc(kdat, 2) + ' after-tax interest on the debt part) = <b>' + pc(costMix, 2) + '</b>'
        ],
        note: 'A deal adds to EPS when the target earns more, at the price paid, than the money used to buy it costs. Accretion on its own does not mean the deal creates value: paying with cheap debt can lift EPS on a poor acquisition.'
      };
    },
    cov: function(i){
      if (i.ebitda <= 0) { return { err: 'Enter a positive EBITDA.' }; }
      var lev = i.nd / i.ebitda, cover = i.int > 0 ? i.ebitda / i.int : Infinity;
      var floorLev = i.maxlev > 0 ? i.nd / i.maxlev : 0, hLev = (1 - floorLev / i.ebitda) * 100;
      var floorCov = i.int * i.mincov, hCov = (1 - floorCov / i.ebitda) * 100;
      var tight = hLev <= hCov ? 'leverage' : 'interest cover', h = Math.min(hLev, hCov);
      var spare = i.maxlev * i.ebitda - i.nd;
      return {
        kpis: [['EBITDA can fall by', h > 0 ? pc(h) : 'In breach'], ['Leverage', mx(lev) + ' vs ' + mx(i.maxlev)],
               ['Interest cover', (isFinite(cover) ? mx(cover) : 'n/a') + ' vs ' + mx(i.mincov)]],
        work: [
          'Leverage = ' + m(i.nd) + ' ÷ ' + m(i.ebitda) + ' = <b>' + mx(lev) + '</b>. It breaches when EBITDA falls to ' + m(i.nd) + ' ÷ ' + mx(i.maxlev) + ' = <b>' + m(floorLev) + '</b>, a fall of ' + pc(hLev),
          'Interest cover = ' + m(i.ebitda) + ' ÷ ' + m(i.int) + ' = <b>' + (isFinite(cover) ? mx(cover) : 'n/a') + '</b>. It breaches when EBITDA falls to ' + m(i.int) + ' × ' + mx(i.mincov) + ' = <b>' + m(floorCov) + '</b>, a fall of ' + pc(hCov),
          'Extra debt before the leverage test breaks: ' + mx(i.maxlev) + ' × ' + m(i.ebitda) + ' − ' + m(i.nd) + ' = <b>' + m(spare) + '</b>'
        ],
        note: 'The ' + tight + ' test bites first, so that is the number a lender watches. Headroom is quoted as how far EBITDA can fall, because profits move far more than debt does in a downturn.'
      };
    },
    bond: function(i){
      if (i.yrs < 1 || i.yrs > 100 || Math.round(i.yrs) !== i.yrs) { return { err: 'Enter a whole number of years from 1 to 100.' }; }
      function price(y){ var p = 0, cpn = i.face * i.c / 100; for (var t = 1; t <= i.yrs; t++){ p += (cpn + (t === i.yrs ? i.face : 0)) / Math.pow(1 + y, t); } return p; }
      var y = i.y / 100, p = price(y), cpn = i.face * i.c / 100, wsum = 0;
      for (var t = 1; t <= i.yrs; t++){ wsum += t * (cpn + (t === i.yrs ? i.face : 0)) / Math.pow(1 + y, t); }
      var mac = wsum / p, mod = mac / (1 + y), est = -mod * 0.01 * p, act = price(y + 0.01) - p;
      var tag = p > i.face + 1e-9 ? 'above face value (a premium), because the coupon is higher than the yield'
        : p < i.face - 1e-9 ? 'below face value (a discount), because the coupon is lower than the yield' : 'at face value, because the coupon equals the yield';
      return {
        kpis: [['Price', '£' + f2(p)], ['Macaulay duration', f2(mac) + ' years'], ['Modified duration', f2(mod)]],
        work: [
          'Price = each payment ÷ (1 + ' + pc(i.y) + ')<sup>year</sup>, added up: ' + i.yrs + ' coupons of £' + f2(cpn) + ' and £' + f2(i.face) + ' back at the end = <b>£' + f2(p) + '</b>',
          'Macaulay duration = the average time to each payment, weighted by its present value = <b>' + f2(mac) + ' years</b>',
          'Modified duration = ' + f2(mac) + ' ÷ (1 + ' + pc(i.y) + ') = <b>' + f2(mod) + '</b>',
          'If yields rise by 1 point: estimate ' + f2(mod) + ' × 1% × £' + f2(p) + ' = <b>−£' + f2(-est) + '</b>; actual change <b>' + (act < 0 ? '−' : '+') + '£' + f2(Math.abs(act)) + '</b>'
        ],
        note: 'The bond trades ' + tag + '. The estimate overstates the fall slightly because the price curve bends (convexity), which works in the holder’s favour in both directions.'
      };
    }
  };

  Array.prototype.forEach.call(document.querySelectorAll('form.calc-form'), function(form){
    var id = form.getAttribute('data-calc'), out = form.querySelector('.calc-out');
    function run(){
      var inp = {}, bad = false;
      Array.prototype.forEach.call(form.querySelectorAll('input'), function(el){
        var n = v(form, el.name); inp[el.name] = n; if (!isFinite(n)) { bad = true; }
      });
      if (bad) { out.innerHTML = '<p class="calc-err">Fill in every box with a number.</p>'; return; }
      var r = CALC[id](inp);
      if (r.err) { out.innerHTML = '<p class="calc-err">' + r.err + '</p>'; return; }
      out.innerHTML = '<dl class="calc-main">' + r.kpis.map(function(k){
          return '<div class="calc-kpi"><dt>' + k[0] + '</dt><dd>' + k[1] + '</dd></div>'; }).join('') + '</dl>' +
        '<ol class="calc-work">' + r.work.map(function(w){ return '<li>' + w + '</li>'; }).join('') + '</ol>' +
        (r.extra || '') + '<p class="calc-note">' + r.note + '</p>';
    }
    form.addEventListener('input', run);
    form.addEventListener('submit', function(e){ e.preventDefault(); run(); });
    form.addEventListener('reset', function(){ setTimeout(run, 0); });
    run();
  });
})();
"""


def _num(x):
    return str(int(x)) if float(x).is_integer() else str(x)


def body(esc, site):
    out = []
    out.append(f'  <p class="crumb"><a href="{site}/">ViewPrep</a> / Calculators</p>')
    out.append("  <h1>Interview calculators</h1>")
    out.append('  <p class="lede">The six formulas interviewers most often ask you to work through out loud. '
               "Change any number and the answer, the working and what to notice all update. The starting "
               "numbers match the worked examples on the cards, so you can check one against the other.</p>")
    out.append('  <ul class="calc-index">' + "".join(
        f'<li><a href="#{cid}">{esc(t)}</a></li>' for cid, t, *_ in CALCS) + "</ul>")
    for cid, title, deck, deck_name, intro, inputs in CALCS:
        out.append(f'  <section class="calc" id="{cid}" aria-labelledby="{cid}-h">')
        out.append(f'    <div class="calc-head"><h2 id="{cid}-h">{esc(title)}</h2>'
                   f'<a href="{site}/?deck={deck}">Practise the {esc(deck_name)} cards &rarr;</a></div>')
        out.append(f'    <p class="calc-intro">{esc(intro)}</p>')
        out.append(f'    <form class="calc-form" data-calc="{cid}" novalidate>')
        out.append('      <div class="calc-grid">')
        for key, label, default, unit in inputs:
            fid = f"{cid}-{key}"
            pre = UNIT_PRE.get(unit, "")
            post = UNIT_POST.get(unit, "")
            step = "any"
            pre_h = f'<span class="calc-u">{pre}</span>' if pre else ""
            post_h = f'<span class="calc-u">{post}</span>' if post else ""
            out.append(f'        <div class="calc-field"><label for="{fid}">{esc(label)}</label>'
                       f'<div class="calc-in">{pre_h}'
                       f'<input id="{fid}" name="{key}" type="number" inputmode="decimal" step="{step}" '
                       f'value="{_num(default)}">{post_h}</div></div>')
        out.append("      </div>")
        out.append('      <div class="calc-out" aria-live="polite"></div>')
        out.append('      <button class="calc-reset" type="reset">Back to the example numbers</button>')
        out.append("    </form>")
        out.append("  </section>")
    out.append("  <script>" + JS + "</script>")
    return "\n".join(out)
