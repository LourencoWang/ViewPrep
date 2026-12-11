"""The mental maths trainer: timed arithmetic and finance drills.

Imported by build_pages.py, which wraps the body in the shared head() and
footer(), exactly as it does for calculators.py. Everything runs in the
browser. Questions come from parameterised templates, so no two sessions are
the same; each generator returns {text, answer, tolerance, category, method}
plus the raw parameters (p) it was built from, so a test can recompute it.

Marking: an answer is right when |typed - answer| <= tolerance. Exact questions
have a tolerance of zero; "to N dp" questions accept half a unit in the last
place (0.005 for 2 dp); estimation questions say "within X%" in the question.

Timing uses Date.now() deadlines, never a tick count, so a background tab can
neither pause nor stretch a run. History lives under one new localStorage key,
vp-mm-history-v1; nothing else in storage is read or written.

market_making.py imports BASE_CSS from here so the two practice pages share
their controls.
"""

SLUG = "mental-maths.html"
TITLE = "Mental maths trainer for finance interviews | ViewPrep"
DESC = ("Free mental maths practice for finance interviews: timed arithmetic and finance drills "
        "(basis points, pips, FX crosses, DV01, expected value) with worked methods and an 80-question practice format.")
HISTORY_KEY = "vp-mm-history-v1"

# Shared by both practice pages: panels, option buttons, figures, tables.
BASE_CSS = """
  .page > .dr-wide:not(.site-header):not(.site-footer){max-width:66rem;}
  .dr-panel{border:1px solid var(--line);border-radius:var(--r-2);background:var(--surface);
    padding:var(--s-5) var(--s-6) var(--s-6);margin:0 0 var(--s-6);min-width:0;}
  .dr-panel h2{font-family:var(--display);font-weight:650;font-size:1.375rem;letter-spacing:-.02em;margin:0 0 var(--s-2);color:var(--ink-strong);}
  .dr-panel h3{font-size:var(--fs-md);font-weight:650;letter-spacing:-.01em;margin:var(--s-5) 0 var(--s-2);color:var(--ink-strong);}
  .dr-intro{color:var(--ink-soft);font-size:var(--fs-md);line-height:1.6;margin:0 0 var(--s-5);max-width:62ch;}
  .dr-fs{border:0;margin:0 0 var(--s-5);padding:0;min-width:0;}
  .dr-fs legend{padding:0;margin:0 0 var(--s-2);font-size:var(--fs-sm);font-weight:600;color:var(--ink-strong);}
  .dr-opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(10rem,100%),1fr));gap:var(--s-2);}
  .dr-opt{position:relative;display:block;min-width:0;}
  .dr-opt input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer;}
  .dr-opt span{display:flex;flex-direction:column;justify-content:center;gap:2px;height:100%;min-height:var(--control-h);
    padding:var(--s-2) var(--s-3);border:1px solid var(--line);border-radius:var(--r-1);background:var(--bg);
    font-size:var(--fs-sm);font-weight:600;color:var(--ink-strong);line-height:1.3;transition:border-color var(--t-fast),background-color var(--t-fast);}
  .dr-opt small{font-size:var(--fs-xs);font-weight:400;color:var(--ink-soft);line-height:1.4;}
  .dr-opt input:hover + span{border-color:var(--ink-soft);}
  .dr-opt input:checked + span{border-color:var(--ink-strong);box-shadow:inset 0 0 0 1px var(--ink-strong);background:var(--selected);}
  .dr-opt input:focus-visible + span{outline:2px solid var(--focus);outline-offset:2px;}
  .dr-check{display:flex;align-items:flex-start;gap:var(--s-3);font-size:var(--fs-sm);line-height:1.45;color:var(--ink);cursor:pointer;}
  .dr-check input{width:1.125rem;height:1.125rem;margin:.1rem 0 0;flex:0 0 auto;accent-color:var(--ink-strong);}
  .dr-actions{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-3);}
  .dr-actions .btn,.dr-actions .btn-ghost{flex:0 1 auto;}
  .dr-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(8.5rem,100%),1fr));gap:var(--s-4) var(--s-5);margin:0 0 var(--s-5);}
  .dr-kpis dt{font-size:var(--fs-sm);font-weight:500;color:var(--ink-soft);margin:0 0 var(--s-1);line-height:1.35;}
  .dr-kpis dd{margin:0;font-family:var(--mono);font-weight:500;font-size:clamp(1.25rem,1.05rem + .8vw,1.625rem);
    letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:var(--ink-strong);overflow-wrap:anywhere;}
  .dr-tbl-wrap{overflow-x:auto;margin:0 0 var(--s-5);}
  .dr-tbl{width:100%;border-collapse:collapse;font-size:var(--fs-sm);font-variant-numeric:tabular-nums;}
  .dr-tbl caption{text-align:left;font-size:var(--fs-sm);font-weight:600;color:var(--ink-strong);padding:0 0 var(--s-2);}
  .dr-tbl th,.dr-tbl td{padding:var(--s-2) var(--s-2);border-bottom:1px solid var(--line-soft);text-align:left;vertical-align:top;}
  .dr-tbl th{color:var(--ink-soft);font-weight:500;}
  .dr-tbl td.n,.dr-tbl th.n{text-align:right;font-family:var(--mono);white-space:nowrap;}
  .dr-tbl tr > :first-child{padding-left:0;}
  .dr-tbl tr > :last-child{padding-right:0;}
  .dr-note{font-size:var(--fs-sm);color:var(--ink-soft);line-height:1.6;margin:0 0 var(--s-4);max-width:66ch;}
  .dr-err{color:var(--red);font-size:var(--fs-sm);line-height:1.5;margin:var(--s-2) 0 0;min-height:1.3em;}
  .dr-prose{max-width:48rem;}
  .dr-prose h2{font-family:var(--display);font-weight:700;font-size:var(--fs-lg);letter-spacing:var(--tr-heading);
    margin:var(--s-7) 0 var(--s-3);padding-top:var(--s-4);border-top:var(--rule);}
  .dr-prose p,.dr-prose li{font-size:var(--fs-md);line-height:1.7;color:var(--ink);max-width:66ch;}
  .dr-prose p{margin:0 0 var(--s-4);}
  .dr-prose ul{margin:0 0 var(--s-5);padding-left:1.15rem;}
  .dr-prose li{margin:0 0 var(--s-2);}
  .dr-prose a{color:var(--link);text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px;}
  .dr-prose a:hover{text-decoration-color:currentColor;}
  .dr-field{display:flex;flex-direction:column;gap:var(--s-1);min-width:0;}
  .dr-field label{font-size:var(--fs-sm);font-weight:600;color:var(--ink-strong);}
  .dr-input{width:100%;min-width:0;min-height:var(--control-h);padding:0 var(--s-3);border:1px solid var(--line);border-radius:var(--r-input);
    background:var(--bg);color:var(--ink);font-family:var(--mono);font-size:1.125rem;font-variant-numeric:tabular-nums;}
  .dr-input:focus{outline:2px solid var(--focus);outline-offset:1px;border-color:var(--focus);}
  .dr-input[aria-invalid="true"]{border-color:var(--red);}
  .dr-input[readonly]{background:var(--surface-2);color:var(--ink-soft);}
  .btn[disabled],.btn-ghost[disabled]{opacity:.45;cursor:default;}
  @media (max-width:640px){
    .dr-panel{padding:var(--s-4) var(--s-4) var(--s-5);}
    .dr-actions .btn,.dr-actions .btn-ghost{flex:1 1 auto;}
  }
"""

CSS = BASE_CSS + """
  .mm-bar{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:var(--s-1) var(--s-4);margin:0 0 var(--s-2);}
  .mm-what{font-size:var(--fs-sm);color:var(--ink-soft);}
  .mm-timer{font-family:var(--mono);font-size:1.5rem;font-weight:500;font-variant-numeric:tabular-nums;color:var(--ink-strong);letter-spacing:-.02em;}
  .mm-track{height:3px;background:var(--line-soft);border-radius:2px;overflow:hidden;margin:0 0 var(--s-5);}
  .mm-track span{display:block;height:100%;width:100%;background:var(--acc);transform-origin:left center;}
  .mm-count{font-size:var(--fs-sm);color:var(--ink-faint);margin:0 0 var(--s-2);font-variant-numeric:tabular-nums;}
  .mm-q{font-family:var(--display);font-weight:650;font-size:var(--fs-xl);line-height:1.35;letter-spacing:-.02em;color:var(--ink-strong);
    margin:0 0 var(--s-5);min-height:2.7em;overflow-wrap:anywhere;font-variant-numeric:tabular-nums;}
  .mm-form{display:grid;grid-template-columns:minmax(0,1fr) auto auto auto;gap:var(--s-2);align-items:end;max-width:36rem;}
  .mm-form .dr-field{grid-column:1;}
  .mm-sign{all:unset;box-sizing:border-box;cursor:pointer;display:inline-grid;place-items:center;min-width:var(--control-h);min-height:var(--control-h);
    border:1px solid var(--line);border-radius:var(--r-1);font-family:var(--mono);font-weight:600;color:var(--ink-strong);background:var(--bg);}
  .mm-sign:hover{border-color:var(--ink-soft);}
  .mm-sign:focus-visible{outline:2px solid var(--focus);outline-offset:2px;}
  @media (max-width:520px){
    .mm-form{grid-template-columns:auto minmax(0,1fr) auto;}
    .mm-form .dr-field{grid-column:1 / -1;}
    .mm-form .btn{grid-column:2;grid-row:2;}
    .mm-form .mm-sign{grid-column:1;grid-row:2;}
    .mm-form .btn-ghost{grid-column:3;grid-row:2;}
  }
  .mm-msg{font-size:var(--fs-sm);color:var(--ink-soft);margin:var(--s-2) 0 0;min-height:1.4em;}
  .mm-learn{margin:var(--s-5) 0 0;padding:var(--s-4) 0 0;border-top:1px solid var(--line-soft);}
  .mm-verdict{font-weight:650;color:var(--ink-strong);margin:0 0 var(--s-2);}
  .mm-verdict.is-right{color:var(--green);}
  .mm-verdict.is-wrong{color:var(--red);}
  .mm-method{font-size:var(--fs-md);line-height:1.6;color:var(--ink);margin:0 0 var(--s-4);font-variant-numeric:tabular-nums;max-width:62ch;}
  .mm-end{margin-top:var(--s-5);}
  .mm-review{list-style:none;margin:0 0 var(--s-5);padding:0;border-top:1px solid var(--line-soft);}
  .mm-review li{padding:var(--s-3) 0;border-bottom:1px solid var(--line-soft);font-size:var(--fs-sm);line-height:1.55;}
  .mm-review .mm-rq{display:block;font-weight:600;color:var(--ink-strong);font-size:var(--fs-md);margin:0 0 var(--s-1);overflow-wrap:anywhere;}
  .mm-review .mm-ra{display:block;color:var(--ink);font-variant-numeric:tabular-nums;}
  .mm-review .mm-rm{display:block;color:var(--ink-soft);margin-top:var(--s-1);font-variant-numeric:tabular-nums;}
  .mm-results-h:focus{outline:none;}
  .mm-pb{font-size:var(--fs-md);color:var(--ink);margin:0 0 var(--s-4);}
  .mm-pb b{font-family:var(--mono);font-weight:500;}
"""

JS = r"""
(function(){
  'use strict';
  var MM = window.VPMM = {};
  var HKEY = '__HKEY__';

  // ---------- random numbers: Math.random, or seeded for tests ----------
  var rnd = Math.random;
  MM.seed = function(s){
    if (s == null) { rnd = Math.random; return; }
    var a = s >>> 0;
    rnd = function(){ a = (a + 0x6D2B79F5) | 0; var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  };
  function ri(a, b){ return a + Math.floor(rnd() * (b - a + 1)); }
  function pick(xs){ return xs[Math.floor(rnd() * xs.length)]; }
  function coin(){ return rnd() < 0.5; }
  function nz(a, b){ var x = 0; while (x === 0) { x = ri(a, b); } return x; }
  function gcd(a, b){ a = Math.abs(a); b = Math.abs(b); while (b) { var t = b; b = a % b; a = t; } return a; }
  // True when x sits on a rounding half at dp places (0.975 to 2 dp): such questions are ambiguous, so they are redrawn.
  function tie(x, dp){ var y = Math.abs(x) * Math.pow(10, dp); return Math.abs(y - Math.floor(y) - 0.5) < 1e-6; }
  function rd(x, dp){ var f = Math.pow(10, dp), y = Math.round(Math.abs(x) * f + 1e-7) / f; return x < 0 ? -y : y; }
  MM.round = rd;

  // ---------- formatting ----------
  function fmt(x, dp){
    var o = dp == null ? { maximumFractionDigits: 6 } : { minimumFractionDigits: dp, maximumFractionDigits: dp };
    var s = Math.abs(x).toLocaleString('en-GB', o);
    return (x < 0 && /[1-9]/.test(s) ? '−' : '') + s;
  }
  function isInt(x){ return Math.abs(x - Math.round(x)) < 1e-9; }
  function dpOf(x){ return isInt(x) ? 0 : 2; }
  function cur(sym, x, dp){ if (dp == null) { dp = dpOf(x); } return (x < 0 ? '−' : '') + sym + fmt(Math.abs(x), dp); }
  function gbp(x, dp){ return cur('£', x, dp); }
  function signed(sym, x){ return (x > 0 ? '+' : '') + cur(sym, x); }
  function pc(x){ return fmt(x) + '%'; }
  MM.fmt = fmt;

  // A question. tol is the accepted distance from answer; disp is how the answer is shown.
  function Q(kind, category, text, answer, tol, method, p, disp){
    return { kind: kind, category: category, text: text, answer: answer, tolerance: tol, method: method, p: p,
             disp: disp != null ? disp : fmt(answer) };
  }
  var LOSS = ' Use a minus sign for a loss.';
  function splitTop(n){ // 347 -> [300, 47]
    var a = Math.abs(n); if (a < 10) { return [a, 0]; }
    var P = Math.pow(10, String(a).length - 1), top = Math.floor(a / P) * P; return [top, a - top];
  }

  // ---------- arithmetic ----------
  var G = {};
  G.add = function(d){
    var R = [[10, 99], [100, 999], [1000, 9999]][d], a = ri(R[0], R[1]), b = ri(R[0], R[1]), s = splitTop(b), x = a + s[0];
    return Q('add', 'Addition', fmt(a) + ' + ' + fmt(b), a + b, 0,
      s[1] ? fmt(a) + ' + ' + fmt(s[0]) + ' = ' + fmt(x) + ', then + ' + fmt(s[1]) + ' = ' + fmt(a + b) + '.' : fmt(a) + ' + ' + fmt(b) + ' = ' + fmt(a + b) + '.',
      { a: a, b: b });
  };
  G.sub = function(d){
    var R = [[10, 99], [100, 999], [1000, 9999]][d], a = ri(R[0], R[1]), b = ri(R[0], R[1]);
    if (d < 2 && b > a) { var t = a; a = b; b = t; }
    if (a === b) { a += 1; }
    var s = splitTop(b), x = a - s[0];
    return Q('sub', 'Subtraction', fmt(a) + ' − ' + fmt(b), a - b, 0,
      'Take off ' + fmt(s[0]) + ' first: ' + fmt(a) + ' − ' + fmt(s[0]) + ' = ' + fmt(x) +
      (s[1] ? ', then − ' + fmt(s[1]) + ' = ' + fmt(a - b) : '') + '.' + (a - b < 0 ? ' The second number is bigger, so the answer is negative.' : ''),
      { a: a, b: b });
  };
  G.mul = function(d){
    var a, b;
    if (d === 0) { if (coin()) { a = ri(3, 12); b = ri(3, 12); } else { a = ri(13, 49); b = ri(2, 9); } }
    else if (d === 1) { if (coin()) { a = ri(13, 99); b = ri(3, 9); } else { a = ri(11, 30); b = ri(11, 30); } }
    else { if (coin()) { a = ri(13, 99); b = ri(13, 99); } else { a = ri(101, 999); b = ri(3, 9); } }
    var ans = a * b, big = Math.max(a, b), small = Math.min(a, b), m;
    if (big < 10) { m = 'Times table: ' + a + ' × ' + b + ' = ' + fmt(ans) + '.'; }
    else if (small < 10 && big % 10 === 0) { m = fmt(big / 10) + ' \u00d7 ' + small + ' = ' + fmt(big / 10 * small) + ', then \u00d7 10: ' + fmt(ans) + '.'; }
    else if (small < 10) { var s = splitTop(big); m = 'Split ' + fmt(big) + ' into ' + fmt(s[0]) + ' + ' + s[1] + ': ' + fmt(s[0]) + ' × ' + small + ' = ' + fmt(s[0] * small) +
      (s[1] ? ', ' + s[1] + ' × ' + small + ' = ' + fmt(s[1] * small) + ', total ' + fmt(ans) : '') + '.'; }
    else if (small % 10 === 0) { m = big + ' \u00d7 ' + (small / 10) + ' = ' + fmt(big * small / 10) + ', then \u00d7 10: ' + fmt(ans) + '.'; }
    else { var t = splitTop(small); m = 'Split ' + small + ' into ' + t[0] + ' + ' + t[1] + ': ' + big + ' × ' + t[0] + ' = ' + fmt(big * t[0]) +
      (t[1] ? ', ' + big + ' × ' + t[1] + ' = ' + fmt(big * t[1]) + ', total ' + fmt(ans) : '') + '.'; }
    return Q('mul', 'Multiplication', fmt(a) + ' × ' + fmt(b), ans, 0, m, { a: a, b: b });
  };
  G.div = function(d){
    var dv, q;
    if (d === 0) { dv = ri(2, 12); q = ri(2, 12); }
    else if (d === 1) { if (coin()) { dv = ri(3, 12); q = ri(13, 99); } else { dv = ri(13, 25); q = ri(3, 12); } }
    else { if (coin()) { dv = ri(13, 49); q = ri(13, 99); } else { dv = ri(3, 9); q = ri(101, 999); } }
    var n = dv * q, s = splitTop(q), m;
    if (q < 10 || !s[1]) { m = 'Check by multiplying: ' + dv + ' × ' + fmt(q) + ' = ' + fmt(n) + '.'; }
    else { m = 'Chunk it: ' + dv + ' × ' + fmt(s[0]) + ' = ' + fmt(dv * s[0]) + ', leaving ' + fmt(n - dv * s[0]) + '; ' + fmt(n - dv * s[0]) + ' ÷ ' + dv +
      ' = ' + s[1] + '. So ' + fmt(s[0]) + ' + ' + s[1] + ' = ' + fmt(q) + '.'; }
    return Q('div', 'Division', fmt(n) + ' ÷ ' + dv, q, 0, m, { n: n, d: dv });
  };
  G.dec = function(d){
    var v = d === 0 ? pick(['+', '-']) : d === 1 ? pick(['*1', '+2']) : pick(['*', '/']), A, B, sa, sb, op, ans, m;
    if (v === '+' || v === '-' || v === '+2') {
      sa = sb = v === '+2' ? 2 : 1; var lo = sa === 1 ? 11 : 101, hi = sa === 1 ? 99 : 999;
      A = ri(lo, hi); B = ri(lo, hi); op = v === '-' ? '-' : '+';
      if (op === '-' && B > A) { var t = A; A = B; B = t; }
      var f = Math.pow(10, sa), C = op === '+' ? A + B : A - B; ans = C / f;
      m = 'Work in ' + (sa === 1 ? 'tenths' : 'hundredths') + ': ' + A + ' ' + (op === '+' ? '+' : '−') + ' ' + B + ' = ' + C + ', so ' + fmt(ans) + '.';
    } else if (v === '*1') {
      A = ri(11, 99); sa = 1; B = ri(3, 9); sb = 0; op = '*'; ans = A * B / 10;
      m = 'Ignore the decimal point: ' + A + ' × ' + B + ' = ' + (A * B) + ', then put back one decimal place: ' + fmt(ans) + '.';
    } else if (v === '*') {
      A = ri(2, 99); B = ri(2, 99); sa = sb = 1; op = '*'; ans = A * B / 100;
      m = 'Ignore the decimal points: ' + A + ' × ' + B + ' = ' + fmt(A * B) + ', then put back two decimal places: ' + fmt(ans) + '.';
    } else {
      var q = ri(2, 99); B = ri(2, 99); sb = 2; A = q * B; sa = 2; op = '/'; ans = q;
      m = 'Multiply both by 100 so the divisor is whole: ' + fmt(A) + ' ÷ ' + B + ' = ' + q + '.';
    }
    var x = A / Math.pow(10, sa), y = B / Math.pow(10, sb), sym = { '+': ' + ', '-': ' − ', '*': ' × ', '/': ' ÷ ' }[op];
    return Q('dec', 'Decimals', fmt(x) + sym + fmt(y), ans, 0, m, { op: op, A: A, B: B, sa: sa, sb: sb });
  };
  function unitFrac(dd){ var u = 1 / dd; return isInt(u * 1e6) ? fmt(u) : u.toFixed(6) + '…'; }
  G.frac = function(d){
    var dd, n, dp = null;
    if (d === 0) { dd = pick([2, 4, 5, 8, 10]); }
    else if (d === 1) { dd = pick([8, 16, 20, 25, 40, 32]); }
    else { dd = pick([3, 6, 7, 9, 11, 12, 15]); dp = 3; }
    do { n = d === 1 && dd <= 16 && coin() ? ri(dd + 1, 2 * dd - 1) : ri(1, dd - 1); } while (gcd(n, dd) !== 1);
    var exact = n / dd, ans = dp ? rd(exact, dp) : exact, tol = dp ? 0.0005 : 0;
    var m = '1/' + dd + ' = ' + unitFrac(dd) + ', so ' + n + '/' + dd + ' = ' + n + ' × ' + unitFrac(dd) + ' = ' +
      (dp ? exact.toFixed(6) + '… ≈ ' + ans.toFixed(3) : fmt(ans)) + '.';
    return Q('frac', 'Fractions to decimals', 'Write ' + n + '/' + dd + ' as a decimal' + (dp ? ' (to 3 dp)' : ''), ans, tol, m,
      { n: n, d: dd, dp: dp }, dp ? ans.toFixed(3) : fmt(ans));
  };
  var PIECES = { 50: 'a half', 25: 'a quarter', 12.5: 'an eighth', 37.5: 'three eighths', 62.5: 'five eighths', 87.5: 'seven eighths',
    20: 'a fifth', 10: 'a tenth', 5: 'half of 10%', 1: 'a hundredth', 2.5: 'a quarter of 10%' };
  G.pct = function(d){
    var p, y;
    if (d === 0) { p = pick([5, 10, 20, 25, 50]); y = ri(2, 50) * 20; }
    else if (d === 1) { p = ri(2, 95); y = ri(2, 90) * 10; }
    else { p = pick([12.5, 17.5, 37.5, 62.5, 87.5, 2.5, 7.5, 0.5, 125, 150, 0.25]); y = ri(2, 99) * 8; }
    var ans = rd(p * y / 100, 6);
    var m = PIECES[p] ? p + '% is ' + PIECES[p] + ': ' + fmt(y) + ' × ' + p + '/100 = ' + fmt(ans) + '.'
      : '1% of ' + fmt(y) + ' is ' + fmt(y / 100) + ', so ' + p + '% is ' + p + ' × ' + fmt(y / 100) + ' = ' + fmt(ans) + '.';
    return Q('pct', 'Percentages', 'What is ' + pc(p) + ' of ' + fmt(y) + '?', ans, 0, m, { p: p, y: y });
  };
  G.revpct = function(d){
    var p, o, up;
    if (d === 0) { p = pick([10, 20, 25, 50]); o = ri(2, 40) * 20; up = true; }
    else if (d === 1) { p = pick([5, 10, 15, 20, 25, 30, 40]); o = ri(2, 50) * 20; up = coin(); }
    else { p = pick([2.5, 7.5, 12.5, 17.5, 22.5, 37.5]); o = ri(2, 60) * 40; up = coin(); }
    var nv = up ? o + o * p / 100 : o - o * p / 100, f = up ? 100 + p : 100 - p;
    return Q('revpct', 'Reverse percentages',
      'After a ' + pc(p) + (up ? ' rise' : ' fall') + ', a value is ' + fmt(nv) + '. What was it before?', o, 0,
      fmt(nv) + ' is ' + pc(f) + ' of the original, so the original is ' + fmt(nv) + ' ÷ ' + fmt(f / 100) + ' = ' + fmt(o) + '.',
      { p: p, up: up, v: nv });
  };
  G.sq = function(d){
    var R = [[11, 25], [26, 75], [76, 125]][d], n = ri(R[0], R[1]), ans = n * n, m;
    if (n % 10 === 5) { var k = (n - 5) / 10; m = 'Numbers ending in 5: ' + k + ' × ' + (k + 1) + ' = ' + (k * (k + 1)) + ', then write 25 after it: ' + fmt(ans) + '.'; }
    else { var b = Math.round(n / 10) * 10, e = n - b, ae = Math.abs(e);
      m = '(' + b + (e < 0 ? ' − ' : ' + ') + ae + ')² = ' + fmt(b * b) + (e < 0 ? ' − ' : ' + ') + fmt(2 * b * ae) + ' + ' + (e * e) + ' = ' + fmt(ans) + '.'; }
    return Q('sq', 'Squares', n + '²', ans, 0, m, { n: n });
  };

  // ---------- finance ----------
  G.bp = function(d){
    var bp, mm;
    if (d === 2 && coin()) {
      bp = ri(2, 80); mm = ri(5, 200); var inc = bp * mm * 100;
      return Q('bp', 'Basis points', 'An income of ' + gbp(inc) + ' a year on ' + gbp(mm) + 'm is how many basis points?', bp, 0,
        '1bp of ' + gbp(mm) + 'm is ' + gbp(mm * 100) + ', so ' + gbp(inc) + ' ÷ ' + gbp(mm * 100) + ' = ' + bp + 'bp.', { bp: bp, m: mm, rev: true }, bp + 'bp');
    }
    var amt;
    if (d === 0) { bp = pick([1, 5, 10, 25, 50, 100]); mm = pick([1, 2, 4, 5, 10, 20, 50, 100]); amt = gbp(mm) + 'm'; }
    else if (d === 1) { bp = ri(1, 150); mm = ri(1, 500); amt = gbp(mm) + 'm'; }
    else { bp = ri(1, 300) + (coin() ? 0.5 : 0); mm = ri(5, 50) * 100; amt = gbp(mm / 1000) + 'bn'; }
    var ans = bp * mm * 100;
    return Q('bp', 'Basis points', 'What is ' + fmt(bp) + 'bp of ' + amt + '? Answer in £.', ans, 0,
      '1bp = 0.01% = 1/10,000. 1bp of ' + amt + ' is ' + gbp(mm * 100) + ', so ' + fmt(bp) + 'bp is ' + fmt(bp) + ' × ' + gbp(mm * 100) + ' = ' + gbp(ans) + '.',
      { bp: bp, m: mm, rev: false }, gbp(ans));
  };
  var PAIRS = [{ n: 'EUR/USD', b: 'EUR', q: 'USD', lo: 10500, hi: 11500 }, { n: 'GBP/USD', b: 'GBP', q: 'USD', lo: 12000, hi: 13500 },
    { n: 'AUD/USD', b: 'AUD', q: 'USD', lo: 6400, hi: 7000 }, { n: 'USD/JPY', b: 'USD', q: 'JPY', lo: 14000, hi: 15500, jpy: true }];
  G.pip = function(d){
    var pr = d === 2 ? pick(PAIRS) : pick(PAIRS.slice(0, 3)), sc = pr.jpy ? 100 : 10000, dp = pr.jpy ? 2 : 4;
    var e = ri(pr.lo, pr.hi), mv = d === 0 ? ri(1, 50) : nz(-80, 80), long = d === 0 ? true : coin();
    var nt = d === 0 ? 1000000 : d === 1 ? ri(1, 10) * 1000000 : ri(10, 100) * 100000;
    var x = e + mv, perPip = nt / sc, ans = (long ? 1 : -1) * mv * perPip;
    var ntS = pr.b + ' ' + fmt(nt / 1e6) + 'm', eS = fmt(e / sc, dp), xS = fmt(x / sc, dp);
    var text = long ? 'You buy ' + ntS + ' of ' + pr.n + ' at ' + eS + ' and sell at ' + xS + '. What is your P&L in ' + pr.q + '?'
      : 'You sell ' + ntS + ' of ' + pr.n + ' at ' + eS + ' and buy back at ' + xS + '. What is your P&L in ' + pr.q + '?';
    return Q('pip', 'Pip P&L', text + LOSS, ans, 0,
      'The rate moved ' + (mv > 0 ? '+' : '−') + Math.abs(mv) + ' pips (a pip is ' + (pr.jpy ? '0.01' : '0.0001') + '). One pip on ' + ntS + ' is worth ' + pr.q + ' ' + fmt(perPip) +
      '. ' + Math.abs(mv) + ' × ' + fmt(perPip) + ' = ' + fmt(Math.abs(ans)) + '; you were ' + (long ? 'long' : 'short') + ' and the rate ' + (mv > 0 ? 'rose' : 'fell') +
      ', so ' + (ans >= 0 ? 'a profit' : 'a loss') + ': ' + signed('', ans) + ' ' + pr.q + '.',
      { pips: mv, nt: nt, jpy: !!pr.jpy, long: long }, fmt(ans) + ' ' + pr.q);
  };
  G.fx = function(d){
    var mul = d === 0 ? true : coin(), a, b, dp, ans, tol, text, m, ad = d < 2 ? 2 : 4, bd;
    if (mul) {
      if (d < 2) { a = ri(105, 125) / 100; b = ri(100, 160); dp = null; bd = 0; }
      else { do { a = ri(10500, 12500) / 10000; b = ri(14000, 16000) / 100; } while (tie(a * b, 1)); dp = 1; bd = 2; }
      var ex = a * b; ans = dp == null ? rd(ex, 6) : rd(ex, dp); tol = dp == null ? 0 : 0.05;
      text = 'EUR/USD is ' + fmt(a, ad) + ' and USD/JPY is ' + fmt(b, bd) + '. What is EUR/JPY' + (dp ? ' (to 1 dp)' : '') + '?';
      m = 'EUR/JPY = EUR/USD × USD/JPY (the dollars cancel): ' + fmt(a, ad) + ' × ' + fmt(b, bd) + ' = ' + fmt(rd(ex, 4)) + (dp ? ' ≈ ' + fmt(ans, 1) : '') + '.';
    } else {
      dp = d === 1 ? 2 : 3; tol = d === 1 ? 0.005 : 0.0005;
      do { if (d === 1) { a = ri(105, 125) / 100; b = ri(120, 135) / 100; } else { a = ri(10500, 12500) / 10000; b = ri(12000, 13500) / 10000; } } while (tie(a / b, dp));
      ans = rd(a / b, dp);
      text = 'EUR/USD is ' + fmt(a, ad) + ' and GBP/USD is ' + fmt(b, ad) + '. What is EUR/GBP (to ' + dp + ' dp)?';
      m = 'EUR/GBP = EUR/USD ÷ GBP/USD (the dollars cancel): ' + fmt(a, ad) + ' ÷ ' + fmt(b, ad) + ' = ' + (a / b).toFixed(5) + '… ≈ ' + ans.toFixed(dp) + '.';
    }
    return Q('fx', 'FX crosses', text, ans, tol, m, { mul: mul, a: a, b: b, dp: dp }, dp ? ans.toFixed(dp) : fmt(ans));
  };
  G.pos = function(d){
    var legs, x, text, m;
    if (d === 0) {
      var q = ri(1, 20) * 100, e = ri(5, 50) * 100; x = e + nz(-4, 5) * 100; legs = [{ q: q, e: e, s: 1 }];
      text = 'You buy ' + fmt(q) + ' shares at ' + gbp(e / 100) + ' and sell them at ' + gbp(x / 100) + '. What is your P&L in £?';
    } else if (d === 1) {
      var q1 = ri(1, 50) * 100, e1 = ri(500, 5000), s1 = coin() ? 1 : -1; x = e1 + nz(-150, 150); legs = [{ q: q1, e: e1, s: s1 }];
      text = s1 > 0 ? 'You buy ' + fmt(q1) + ' shares at ' + gbp(e1 / 100, 2) + '. The price moves to ' + gbp(x / 100, 2) + '. What is your P&L in £?'
        : 'You short ' + fmt(q1) + ' shares at ' + gbp(e1 / 100, 2) + '. The price moves to ' + gbp(x / 100, 2) + '. What is your P&L in £?';
    } else {
      var qa = ri(1, 20) * 100, qb = ri(1, 20) * 100, ea = ri(500, 5000), eb = ea + nz(-100, 100), s = coin() ? 1 : -1; x = ea + nz(-200, 200);
      legs = [{ q: qa, e: ea, s: s }, { q: qb, e: eb, s: s }];
      text = s > 0 ? 'You buy ' + fmt(qa) + ' shares at ' + gbp(ea / 100, 2) + ' and another ' + fmt(qb) + ' at ' + gbp(eb / 100, 2) + ', then sell all ' + fmt(qa + qb) + ' at ' + gbp(x / 100, 2) + '. What is your P&L in £?'
        : 'You short ' + fmt(qa) + ' shares at ' + gbp(ea / 100, 2) + ' and another ' + fmt(qb) + ' at ' + gbp(eb / 100, 2) + ', then buy back all ' + fmt(qa + qb) + ' at ' + gbp(x / 100, 2) + '. What is your P&L in £?';
    }
    var ans = 0, parts = [];
    legs.forEach(function(L){ var v = L.s * L.q * (x - L.e) / 100; ans += v;
      parts.push((L.s > 0 ? '' : '−') + fmt(L.q) + ' × (' + gbp(x / 100, 2) + ' − ' + gbp(L.e / 100, 2) + ') = ' + gbp(v)); });
    m = (legs[0].s < 0 ? 'A short position gains when the price falls. ' : 'A long position gains when the price rises. ') + parts.join('; ') +
      (legs.length > 1 ? '; total ' + gbp(ans) : '') + '.';
    return Q('pos', 'Position P&L', text + LOSS, ans, 0, m, { legs: legs, x: x }, gbp(ans));
  };
  G.dv01 = function(d){
    var dv, per = 0, nm = 0, bp = d === 0 ? ri(1, 10) : d === 1 ? ri(1, 25) : ri(1, 30), long = d === 0 ? true : coin(), fall = coin(), text;
    var move = 'Yields ' + (fall ? 'fall' : 'rise') + ' ' + bp + 'bp.';
    if (d < 2) { dv = d === 0 ? pick([1000, 2000, 2500, 5000]) : ri(5, 95) * 100;
      text = 'You are ' + (long ? 'long' : 'short') + ' a bond position with a DV01 of ' + gbp(dv) + '. ' + move + ' What is your P&L in £?'; }
    else { per = ri(5, 95) * 10; nm = ri(5, 100); dv = per * nm;
      text = 'You are ' + (long ? 'long' : 'short') + ' ' + gbp(nm) + 'm of a bond with a DV01 of ' + gbp(per) + ' per £1m. ' + move + ' What is your P&L in £?'; }
    var sg = (long ? 1 : -1) * (fall ? 1 : -1), ans = sg * dv * bp;
    return Q('dv01', 'DV01', text + LOSS, ans, 0,
      (nm ? 'Position DV01 = ' + gbp(per) + ' × ' + nm + ' = ' + gbp(dv) + '. ' : '') +
      'Bond prices move opposite to yields, so a ' + (long ? 'long' : 'short') + ' position ' + (sg > 0 ? 'gains' : 'loses') + ' when yields ' + (fall ? 'fall' : 'rise') +
      '. ' + gbp(dv) + ' × ' + bp + ' = ' + gbp(Math.abs(ans)) + ', so ' + gbp(ans) + '.',
      { dv: dv, per: per, nm: nm, bp: bp, long: long, fall: fall }, gbp(ans));
  };
  G.si = function(d){
    var P, r, mo, total = false;
    if (d === 0) { P = ri(1, 50) * 100; r = ri(1, 10); mo = ri(1, 5) * 12; }
    else if (d === 1) { P = ri(1, 200) * 500; r = ri(2, 20) / 2; mo = ri(1, 6) * 12; total = coin(); }
    else { P = ri(1, 100) * 1200; r = ri(2, 20) / 2; mo = ri(1, 11); }
    var I = P * r * mo / 1200, ans = total ? P + I : I, per = mo % 12 === 0 ? (mo / 12) + (mo === 12 ? ' year' : ' years') : mo + (mo === 1 ? ' month' : ' months');
    var tf = mo % 12 === 0 ? String(mo / 12) : mo + '/12';
    return Q('si', 'Simple interest', gbp(P) + ' earns ' + pc(r) + ' a year simple interest for ' + per + '. What is the ' + (total ? 'total amount at the end' : 'interest') + ' in £?',
      ans, 0, 'Interest = principal × rate × time = ' + gbp(P) + ' × ' + pc(r) + ' × ' + tf + ' = ' + gbp(I) + (total ? '; add the ' + gbp(P) + ' principal: ' + gbp(ans) : '') + '.',
      { P: P, r: r, mo: mo, total: total }, gbp(ans));
  };
  G.cmp = function(d){
    var v = d === 0 ? 'dbl' : d === 1 ? 'fv' : pick(['fv', 'rate']), r, n, P, ans, tol, text, m, pct;
    if (v === 'dbl') {
      r = ri(3, 12); var ex = Math.log(2) / Math.log(1 + r / 100); ans = rd(ex, 2); pct = 5; tol = rd(ans * 0.05, 4);
      text = 'At ' + r + '% a year, compounded, roughly how many years does money take to double? (within 5%)';
      m = 'Rule of 72: 72 ÷ ' + r + ' = ' + fmt(rd(72 / r, 2)) + ' years. The exact answer is ' + fmt(ans) + '.';
      return Q('cmp', 'Compounding', text, ans, tol, m, { v: v, r: r, pct: pct }, fmt(ans) + ' years');
    }
    if (v === 'rate') {
      n = ri(5, 18); var exr = (Math.pow(2, 1 / n) - 1) * 100; ans = rd(exr, 2); pct = 5; tol = rd(ans * 0.05, 4);
      text = 'Roughly what annual rate, compounded, doubles money in ' + n + ' years? Answer in %. (within 5% of the exact rate)';
      m = 'Rule of 72: 72 ÷ ' + n + ' = ' + fmt(rd(72 / n, 2)) + '%. The exact answer is ' + fmt(ans) + '%.';
      return Q('cmp', 'Compounding', text, ans, tol, m, { v: v, n: n, pct: pct }, fmt(ans) + '%');
    }
    r = d === 1 ? ri(2, 10) : ri(1, 12); n = d === 1 ? ri(2, 5) : ri(5, 10); P = ri(1, 20) * 1000; pct = d === 1 ? 1 : 2;
    var mult = Math.pow(1 + r / 100, n), fv = P * mult; ans = rd(fv, 2); tol = rd(fv * pct / 100, 4);
    var i = r / 100, approx = 1 + n * i + n * (n - 1) / 2 * i * i + n * (n - 1) * (n - 2) / 6 * i * i * i;
    text = gbp(P) + ' grows at ' + r + '% a year, compounded annually, for ' + n + ' years. Roughly what is it worth in £? (within ' + pct + '%)';
    m = '(1 + r)ⁿ ≈ 1 + nr + n(n−1)/2·r² + n(n−1)(n−2)/6·r³ = ' + approx.toFixed(4) + ' (exact ' + mult.toFixed(4) + '), so about ' + gbp(P) + ' × ' + mult.toFixed(4) + ' = ' + gbp(ans, 2) + '.';
    return Q('cmp', 'Compounding', text, ans, tol, m, { v: v, P: P, r: r, n: n, pct: pct }, gbp(ans, 2));
  };
  G.ev = function(d){
    var text, ans, m, tol = 0, p, disp;
    if (d === 0) {
      var pr = ri(1, 9) * 10, a = ri(1, 20) * 10; ans = pr * a / 100;
      text = 'A bet pays ' + gbp(a) + ' with a ' + pr + '% chance and nothing otherwise. What is its expected value in £?';
      m = 'EV = ' + pr + '% × ' + gbp(a) + ' = ' + gbp(ans) + '.'; p = { v: 'simple', pr: pr, a: a };
    } else if (d === 1) {
      var q = ri(1, 19) * 5, w = ri(1, 20) * 10, l = ri(1, 20) * 10; ans = (q * w - (100 - q) * l) / 100;
      text = 'You win ' + gbp(w) + ' with probability ' + q + '% and lose ' + gbp(l) + ' otherwise. What is the expected value in £?' + LOSS;
      m = 'EV = ' + q + '% × ' + gbp(w) + ' − ' + (100 - q) + '% × ' + gbp(l) + ' = ' + gbp(q * w / 100) + ' − ' + gbp((100 - q) * l / 100) + ' = ' + gbp(ans) + '.';
      p = { v: 'winlose', q: q, w: w, l: l };
    } else if (coin()) {
      var k = ri(1, 10), c = ri(1, 10) * 2; ans = (k * 12 - 3 * c) / 6;
      text = 'Roll a fair die. If it shows an even number you receive ' + gbp(k) + ' times the number; if odd you pay ' + gbp(c) + '. What is the expected value in £?' + LOSS;
      m = 'Even: (2 + 4 + 6) × ' + gbp(k) + ' ÷ 6 = ' + gbp(2 * k) + '. Odd: half the time you pay ' + gbp(c) + ', so −' + gbp(c / 2) + '. EV = ' + gbp(ans) + '.';
      p = { v: 'die', k: k, c: c };
    } else {
      var T = ri(4, 11), W = ri(1, 20) * 5, L = ri(1, 10) * 5, cnt = 0;
      for (var x = 1; x <= 6; x++) { for (var y = 1; y <= 6; y++) { if (x + y >= T) { cnt++; } } }
      var ex = (cnt * W - (36 - cnt) * L) / 36; ans = rd(ex, 2); tol = 0.005; disp = gbp(ans, 2);
      text = 'Roll two fair dice. If the total is ' + T + ' or more you win ' + gbp(W) + '; otherwise you lose ' + gbp(L) + '. What is the expected value in £ (to 2 dp)?' + LOSS;
      m = cnt + ' of the 36 outcomes total ' + T + ' or more. EV = (' + cnt + ' × ' + gbp(W) + ' − ' + (36 - cnt) + ' × ' + gbp(L) + ') ÷ 36 = ' + gbp(ans, 2) + '.';
      p = { v: 'dice', T: T, W: W, L: L };
    }
    return Q('ev', 'Expected value', text, ans, tol, m, p, disp || gbp(ans));
  };

  MM.SETS = {
    arithmetic: ['add', 'sub', 'mul', 'div', 'dec', 'frac', 'pct', 'revpct', 'sq'],
    finance: ['bp', 'pip', 'fx', 'pos', 'dv01', 'si', 'cmp', 'ev']
  };
  MM.SETS.mixed = MM.SETS.arithmetic.concat(MM.SETS.finance);
  MM.LEVELS = { beginner: 0, intermediate: 1, advanced: 2 };
  MM.gen = function(set, level, kind){
    var d = MM.LEVELS[level] != null ? MM.LEVELS[level] : 0, k = kind || pick(MM.SETS[set] || MM.SETS.arithmetic);
    var q = G[k](d); q.answer = q.answer === 0 ? 0 : q.answer; return q;
  };

  // ---------- reading an answer ----------
  // Accepts 1200, -1,200, −1200, 1200.0, .4375, 7/16, (1,200), £1,200, 15bp, 12.5%.
  MM.parse = function(raw){
    if (raw == null) { return NaN; }
    var s = String(raw).replace(/[−‒–—﹣－]/g, '-').replace(/[\s   ]/g, '');
    var neg = false;
    if (/^\(.+\)$/.test(s)) { neg = true; s = s.slice(1, -1); }
    var sign = '';
    if (/^[+-]/.test(s)) { sign = s[0]; s = s.slice(1); }
    s = s.replace(/^(£|\$|€|¥|gbp|usd|eur|jpy)/i, '');
    if (!sign && /^[+-]/.test(s)) { sign = s[0]; s = s.slice(1); }
    s = s.replace(/(%|bps|bp)$/i, '');
    if (neg && sign) { return NaN; }
    var k = (sign === '-' || neg) ? -1 : 1, v;
    var fr = /^(\d+(?:\.\d*)?|\.\d+)\/(\d+(?:\.\d*)?|\.\d+)$/.exec(s);
    if (fr) { var den = Number(fr[2]); if (!(den > 0)) { return NaN; } return k * Number(fr[1]) / den; }
    if (s.indexOf(',') >= 0) { if (!/^\d{1,3}(,\d{3})+(\.\d*)?$/.test(s)) { return NaN; } s = s.replace(/,/g, ''); }
    if (!/^(\d+\.?\d*|\.\d+)$/.test(s)) { return NaN; }
    v = Number(s);
    return isFinite(v) ? k * v : NaN;
  };
  MM.check = function(q, v){ return isFinite(v) && Math.abs(v - q.answer) <= q.tolerance + 1e-9 * Math.max(1, Math.abs(q.answer)); };

  // ---------- statistics ----------
  MM.stats = function(log, ms, neg){
    var s = { correct: 0, wrong: 0, skipped: 0, attempted: 0, byCat: {} };
    log.forEach(function(e){
      var c = s.byCat[e.q.category] || (s.byCat[e.q.category] = { correct: 0, attempted: 0, skipped: 0 });
      if (e.skipped) { s.skipped++; c.skipped++; return; }
      s.attempted++; c.attempted++;
      if (e.ok) { s.correct++; c.correct++; } else { s.wrong++; }
    });
    s.accuracy = s.attempted ? s.correct / s.attempted : 0;
    s.perMin = ms > 0 ? s.correct / (ms / 60000) : 0;
    s.net = neg ? s.correct - s.wrong : s.correct;
    s.ms = ms;
    return s;
  };

  // ---------- a session ----------
  MM.now = function(){ return Date.now(); };
  MM.MODES = { learn: { name: 'Learn', ms: 0, limit: 0 }, speed: { name: 'Speed drill', ms: 60000, limit: 0 },
               mixed: { name: 'Mixed practice', ms: 120000, limit: 0 }, assess: { name: 'Assessment simulation', ms: 480000, limit: 80 } };
  function Session(o){
    var mode = MM.MODES[o.mode] ? o.mode : 'learn';
    this.mode = mode; this.set = o.set || 'arithmetic'; this.level = o.level || 'beginner';
    this.len = mode === 'mixed' ? (o.len === 5 ? 5 : 2) : 0;
    this.ms = mode === 'mixed' ? this.len * 60000 : MM.MODES[mode].ms;
    this.limit = MM.MODES[mode].limit; this.neg = mode === 'assess' && !!o.neg;
    this._now = o.now || function(){ return MM.now(); };
    this.log = []; this.seq = 0; this.q = null; this.state = 'idle'; this.lateRejected = 0;
  }
  Session.prototype.start = function(){
    this.t0 = this._now(); this.deadline = this.ms ? this.t0 + this.ms : null; this.state = 'running'; this.next(); return this;
  };
  Session.prototype.next = function(){
    if (this.state !== 'running') { return null; }
    this.seq++; this.q = MM.gen(this.set, this.level); this.q.id = this.seq; this.q.done = false; this.shownAt = this._now(); return this.q;
  };
  Session.prototype.expired = function(){ return this.deadline != null && this._now() >= this.deadline; };
  Session.prototype.remaining = function(){ return this.deadline == null ? null : Math.max(0, this.deadline - this._now()); };
  Session.prototype._take = function(id){
    if (this.state !== 'running') { return { status: 'closed' }; }
    if (this.expired()) { this.lateRejected++; this.finish(); return { status: 'expired' }; }
    if (!this.q || id !== this.q.id || this.q.done) { return { status: 'stale' }; }
    return null;
  };
  Session.prototype._after = function(){
    if (this.limit && this.log.length >= this.limit) { this.finish(); return; }
    if (this.mode !== 'learn') { this.next(); }
  };
  Session.prototype.answer = function(raw, id){
    var bad = this._take(id); if (bad) { return bad; }
    var v = MM.parse(raw); if (!isFinite(v)) { return { status: 'invalid' }; }
    var q = this.q, ok = MM.check(q, v); q.done = true;
    this.log.push({ q: q, given: String(raw).trim(), value: v, ok: ok, skipped: false, ms: this._now() - this.shownAt });
    this._after(); return { status: 'recorded', ok: ok, q: q };
  };
  Session.prototype.skip = function(id){
    var bad = this._take(id); if (bad) { return bad; }
    var q = this.q; q.done = true;
    this.log.push({ q: q, given: '', value: NaN, ok: false, skipped: true, ms: this._now() - this.shownAt });
    this._after(); return { status: 'skipped', q: q };
  };
  Session.prototype.finish = function(){
    if (this.state === 'done') { return; }
    this.state = 'done'; var t = this._now(); this.t1 = this.deadline != null ? Math.min(t, this.deadline) : t;
  };
  Session.prototype.elapsed = function(){ return (this.state === 'done' ? this.t1 : this._now()) - this.t0; };
  Session.prototype.stats = function(){ return MM.stats(this.log, this.elapsed(), this.neg); };
  MM.Session = Session;

  // ---------- history: one key, our own ----------
  MM.HKEY = HKEY;
  MM.bucket = function(r){ return r.mode + (r.mode === 'mixed' ? r.len : '') + '|' + r.set + '|' + r.level + (r.neg ? '|neg' : ''); };
  MM.loadHistory = function(){
    try { var h = JSON.parse(localStorage.getItem(HKEY) || '[]'); return Array.isArray(h) ? h.filter(function(r){ return r && r.mode; }) : []; }
    catch (e) { return []; }
  };
  MM.saveSession = function(s){
    var st = s.stats(); if (!s.log.length) { return null; }
    var rec = { at: Date.now(), mode: s.mode, len: s.len, set: s.set, level: s.level, neg: s.neg, correct: st.correct, wrong: st.wrong,
      skipped: st.skipped, attempted: st.attempted, ms: Math.round(st.ms), acc: rd(st.accuracy, 4), cpm: rd(st.perMin, 2), net: st.net };
    var h = MM.loadHistory(); h.push(rec); if (h.length > 200) { h = h.slice(h.length - 200); }
    try { localStorage.setItem(HKEY, JSON.stringify(h)); } catch (e) {}
    return rec;
  };
  MM.best = function(h, key){
    var b = null;
    h.forEach(function(r){ if (MM.bucket(r) !== key) { return; }
      if (!b || r.net > b.net || (r.net === b.net && r.acc > b.acc)) { b = r; } });
    return b;
  };

  // ---------- the page ----------
  var $ = function(id){ return document.getElementById(id); };
  var app = $('mm-app'); if (!app) { return; }
  var setup = $('mm-setup'), run = $('mm-run'), res = $('mm-results'), form = $('mm-form'), inp = $('mm-in');
  var S = null, timer = null, lastAccept = 0, learnShownAt = 0;
  MM.current = function(){ return S; };   // read-only handle for tests
  var SETN = { arithmetic: 'Arithmetic', finance: 'Finance', mixed: 'Mixed' }, LVN = { beginner: 'Beginner', intermediate: 'Intermediate', advanced: 'Advanced' };
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function val(name){ var el = setup.querySelector('input[name="' + name + '"]:checked'); return el ? el.value : null; }
  function opts(){ return { mode: val('mode'), set: val('set'), level: val('level'), len: +(val('len') || 2), neg: $('mm-neg').checked }; }
  function modeName(r){ return r.mode === 'mixed' ? 'Mixed practice, ' + r.len + ' min' : MM.MODES[r.mode].name + (r.neg ? ', negative marking' : ''); }
  function describe(r){ return modeName(r) + ' · ' + SETN[r.set] + ' · ' + LVN[r.level]; }
  function syncSetup(){
    var m = val('mode');
    $('mm-len-fs').hidden = m !== 'mixed';
    $('mm-neg-row').hidden = m !== 'assess';
    renderRecord();
  }
  function clock(ms){ var s = Math.ceil(ms / 1000); return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); }
  function show(el){ [setup, run, res].forEach(function(x){ x.hidden = x !== el; });
    $('mm-h').textContent = el === setup ? 'Set up a session' : el === run ? 'Session in progress' : 'Results'; }

  function start(o){
    S = new Session(o || opts()).start();
    if (window.vpTrack) { vpTrack('drill_start', { mode: S.mode, set: S.set, level: S.level }); }
    $('mm-what').textContent = describe(S);
    $('mm-timer').hidden = !S.deadline; $('mm-track').hidden = !S.deadline;
    $('mm-learn').hidden = true; $('mm-msg').textContent = ''; $('mm-late').hidden = true;
    show(run); renderQ(); inp.focus();
    clearInterval(timer); if (S.deadline) { timer = setInterval(tick, 200); tick(); }
  }
  function tick(){
    if (!S || S.state !== 'running') { clearInterval(timer); return; }
    var r = S.remaining();
    $('mm-timer').textContent = clock(r);
    $('mm-track').firstElementChild.style.transform = 'scaleX(' + (r / S.ms).toFixed(4) + ')';
    if (r <= 0) { end(); }
  }
  function renderQ(){
    var q = S.q;
    $('mm-q').textContent = q.text;
    var n = S.log.length + 1;
    $('mm-count').textContent = S.limit ? 'Question ' + n + ' of ' + S.limit : 'Question ' + n + (S.log.length ? ' · ' + S.log.length + ' done' : '');
    inp.value = ''; inp.readOnly = false; inp.removeAttribute('aria-invalid'); inp.dataset.qid = q.id;
    $('mm-submit').disabled = false; $('mm-skip').disabled = false; $('mm-sign').disabled = false;
  }
  function showLearn(r, given){
    var q = r.q, ok = r.ok, v = $('mm-verdict');
    v.className = 'mm-verdict ' + (r.status === 'skipped' ? '' : ok ? 'is-right' : 'is-wrong');
    v.textContent = r.status === 'skipped' ? 'Skipped. The answer is ' + q.disp + '.' : ok ? 'Correct: ' + q.disp + '.' : 'Not quite. You entered ' + given + '; the answer is ' + q.disp + '.';
    $('mm-method').textContent = q.method;
    $('mm-learn').hidden = false; inp.readOnly = true;
    $('mm-submit').disabled = true; $('mm-skip').disabled = true; $('mm-sign').disabled = true;
    learnShownAt = Date.now(); $('mm-next').focus();
  }
  function handle(r, given){
    if (r.status === 'expired' || r.status === 'closed') { if (r.status === 'expired') { $('mm-late').hidden = false; } end(); return; }
    if (r.status === 'stale') { return; }
    if (r.status === 'invalid') { $('mm-msg').textContent = 'Enter a number, such as −1,200, 0.4375 or 7/16.'; inp.setAttribute('aria-invalid', 'true'); inp.focus(); return; }
    lastAccept = Date.now(); $('mm-msg').textContent = '';
    if (S.state === 'done') { end(); return; }
    if (S.mode === 'learn') { showLearn(r, given); return; }
    renderQ();
  }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    if (!S || S.state !== 'running' || inp.readOnly) { if (S && S.mode === 'learn' && !$('mm-learn').hidden) { nextLearn(); } return; }
    var given = inp.value;
    // A second Enter straight after an answer lands on the fresh, empty box: ignore it quietly.
    // (A repeat on the same question is refused by the session itself, by question id.)
    if (!given.trim() && Date.now() - lastAccept < 400) { return; }
    handle(S.answer(given, +inp.dataset.qid), given);
  });
  $('mm-skip').addEventListener('click', function(){
    if (!S || S.state !== 'running' || inp.readOnly) { return; }
    handle(S.skip(+inp.dataset.qid), ''); if (S && S.mode !== 'learn' && S.state === 'running') { inp.focus(); }
  });
  $('mm-sign').addEventListener('click', function(){
    if (inp.readOnly) { return; }
    var v = inp.value.trim(); inp.value = /^[-−]/.test(v) ? v.replace(/^[-−]\s*/, '') : '−' + v; inp.focus();
  });
  inp.addEventListener('keydown', function(e){
    if (e.key === 'Enter' && e.repeat) { e.preventDefault(); }
    if (e.key === 'Escape' && !inp.readOnly) { e.preventDefault(); $('mm-skip').click(); }
  });
  function nextLearn(){
    if (Date.now() - learnShownAt < 400) { return; }   // do not let a double Enter skip past the method
    $('mm-learn').hidden = true; S.next(); renderQ(); inp.focus();
  }
  $('mm-next').addEventListener('click', nextLearn);
  $('mm-stop').addEventListener('click', function(){ if (S && S.state === 'running') { S.finish(); end(); } });

  function end(){
    clearInterval(timer);
    if (!S) { return; }
    S.finish();
    var st = S.stats(), rec = MM.saveSession(S), h = MM.loadHistory();
    if (window.vpTrack) { vpTrack('drill_done', { mode: S.mode, set: S.set, level: S.level, attempted: st.attempted, correct: st.correct, net: st.net }); }
    $('mm-res-what').textContent = describe(S);
    var k = [['Correct', st.correct], ['Attempted', st.attempted], ['Accuracy', st.attempted ? Math.round(st.accuracy * 100) + '%' : '–'],
             ['Correct per minute', fmt(rd(st.perMin, 1), 1)], ['Skipped', st.skipped]];
    if (S.neg) { k.splice(1, 0, ['Net score', fmt(st.net)]); }
    $('mm-kpis').innerHTML = k.map(function(x){ return '<div><dt>' + x[0] + '</dt><dd>' + x[1] + '</dd></div>'; }).join('');
    var cats = Object.keys(st.byCat).sort();
    $('mm-cats').innerHTML = cats.length ? '<table class="dr-tbl"><caption>Accuracy by question type</caption><thead><tr><th scope="col">Type</th><th scope="col" class="n">Right</th><th scope="col" class="n">Tried</th><th scope="col" class="n">Accuracy</th></tr></thead><tbody>' +
      cats.map(function(c){ var x = st.byCat[c]; return '<tr><th scope="row">' + esc(c) + '</th><td class="n">' + x.correct + '</td><td class="n">' + x.attempted + '</td><td class="n">' +
        (x.attempted ? Math.round(x.correct / x.attempted * 100) + '%' : '–') + '</td></tr>'; }).join('') + '</tbody></table>' : '';
    var miss = S.log.filter(function(e){ return !e.ok; });
    $('mm-review').innerHTML = miss.length ? miss.map(function(e){
      return '<li><span class="mm-rq">' + esc(e.q.text) + '</span><span class="mm-ra">' + (e.skipped ? 'Skipped' : 'You entered ' + esc(e.given)) +
        ' · Answer: ' + esc(e.q.disp) + '</span><span class="mm-rm">' + esc(e.q.method) + '</span></li>'; }).join('') : '<li>No mistakes to review.</li>';
    $('mm-review-h').textContent = miss.length ? 'Review: ' + miss.length + (miss.length === 1 ? ' question' : ' questions') + ' to look at' : 'Review';
    var b = rec ? MM.best(h, MM.bucket(rec)) : null;
    $('mm-res-pb').innerHTML = !rec ? 'Nothing was answered, so this session was not saved.'
      : (b && b.at === rec.at ? 'A personal best for this format: <b>' + scoreOf(rec) + '</b>.' : 'Your best for this format: <b>' + scoreOf(b) + '</b>.');
    show(res); renderRecord(); $('mm-results-h').focus();
  }
  function scoreOf(r){ return r.neg ? r.net + ' net (' + r.correct + ' right)' : r.correct + ' correct of ' + r.attempted + (r.attempted ? ', ' + Math.round(r.acc * 100) + '%' : ''); }
  $('mm-again').addEventListener('click', function(){ start({ mode: S.mode, set: S.set, level: S.level, len: S.len, neg: S.neg }); });
  $('mm-change').addEventListener('click', function(){ show(setup); syncSetup(); $('mm-start').focus(); });
  $('mm-start').addEventListener('click', function(){ start(); });
  setup.addEventListener('change', syncSetup);

  function renderRecord(){
    var h = MM.loadHistory(), o = opts(), cur = { mode: o.mode, len: o.mode === 'mixed' ? o.len : 0, set: o.set, level: o.level, neg: o.mode === 'assess' && o.neg };
    var b = MM.best(h, MM.bucket(cur));
    $('mm-rec-pb').innerHTML = 'Best for ' + esc(describe(cur)) + ': ' + (b ? '<b>' + scoreOf(b) + '</b>' : 'no sessions yet') + '.';
    var recent = h.slice(-8).reverse();
    $('mm-rec-list').innerHTML = recent.length ? '<table class="dr-tbl"><caption>Recent sessions</caption><thead><tr><th scope="col">Session</th><th scope="col" class="n">Score</th><th scope="col" class="n">Per min</th></tr></thead><tbody>' +
      recent.map(function(r){ var d = new Date(r.at);
        return '<tr><td>' + esc(describe(r)) + '<br><span class="mm-count">' + d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) + ', ' +
          d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }) + '</span></td><td class="n">' + r.correct + '/' + r.attempted +
          (r.neg ? '<br>net ' + r.net : '') + '</td><td class="n">' + fmt(r.cpm, 1) + '</td></tr>'; }).join('') + '</tbody></table>'
      : '<p class="dr-note">Your sessions will appear here. They are saved in this browser only.</p>';
    $('mm-clear').hidden = !h.length;
  }
  $('mm-clear').addEventListener('click', function(){
    if (!window.confirm('Delete your mental maths history from this browser? Your flashcard progress is not affected.')) { return; }
    try { localStorage.removeItem(HKEY); } catch (e) {}
    renderRecord();
  });
  document.addEventListener('visibilitychange', function(){ if (S && S.state === 'running' && S.deadline) { tick(); } });
  syncSetup();
})();
""".replace("__HKEY__", HISTORY_KEY)


def _opt(name, value, label, sub="", checked=False):
    small = f"<small>{sub}</small>" if sub else ""
    return (f'<label class="dr-opt"><input type="radio" name="{name}" value="{value}"{" checked" if checked else ""}>'
            f'<span>{label}{small}</span></label>')


def body(esc, site):
    o = []
    o.append(f'  <p class="crumb"><a href="{site}/">ViewPrep</a> / Mental maths</p>')
    o.append("  <h1>Mental maths trainer</h1>")
    o.append('  <p class="lede">Quick arithmetic and the finance sums that come up in trading and markets interviews: '
             "basis points, pips, crosses, DV01 and expected value. Learn the methods untimed, then practise against the clock.</p>")
    o.append('  <section class="dr-panel" id="mm-app" aria-labelledby="mm-h">')
    o.append('    <h2 id="mm-h">Set up a session</h2>')
    # setup
    o.append('    <div id="mm-setup">')
    o.append('      <fieldset class="dr-fs"><legend>Mode</legend><div class="dr-opts">'
             + _opt("mode", "learn", "Learn", "Untimed, with the method after each answer", True)
             + _opt("mode", "speed", "Speed drill", "60 seconds, as many as you can")
             + _opt("mode", "mixed", "Mixed practice", "2 or 5 minutes at a steady pace")
             + _opt("mode", "assess", "Assessment simulation", "80 questions in 8 minutes")
             + "</div></fieldset>")
    o.append('      <fieldset class="dr-fs" id="mm-len-fs" hidden><legend>Length</legend><div class="dr-opts">'
             + _opt("len", "2", "2 minutes", "", True) + _opt("len", "5", "5 minutes") + "</div></fieldset>")
    o.append('      <fieldset class="dr-fs"><legend>Questions</legend><div class="dr-opts">'
             + _opt("set", "arithmetic", "Arithmetic", "The four operations, decimals, fractions, percentages, squares", True)
             + _opt("set", "finance", "Finance", "Basis points, pips, FX crosses, P&amp;L, DV01, interest, expected value")
             + _opt("set", "mixed", "Mixed", "Both, shuffled")
             + "</div></fieldset>")
    o.append('      <fieldset class="dr-fs"><legend>Level</legend><div class="dr-opts">'
             + _opt("level", "beginner", "Beginner", "", True) + _opt("level", "intermediate", "Intermediate")
             + _opt("level", "advanced", "Advanced") + "</div></fieldset>")
    o.append('      <div class="dr-fs" id="mm-neg-row" hidden><label class="dr-check"><input type="checkbox" id="mm-neg">'
             "<span>Negative marking: each wrong answer costs a mark; skipped questions cost nothing. "
             "Eighty questions in eight minutes is a common format used for practice; it does not copy any employer&rsquo;s test.</span></label></div>")
    o.append('      <div class="dr-actions"><button class="btn" type="button" id="mm-start">Start</button></div>')
    o.append("    </div>")
    # run
    o.append('    <div id="mm-run" hidden>')
    o.append('      <div class="mm-bar"><span class="mm-what" id="mm-what"></span>'
             '<span class="mm-timer" id="mm-timer" role="timer" aria-label="Time left">0:00</span></div>')
    o.append('      <div class="mm-track" id="mm-track" aria-hidden="true"><span></span></div>')
    o.append('      <p class="mm-count" id="mm-count"></p>')
    o.append('      <p class="mm-q" id="mm-q" aria-live="polite"></p>')
    o.append('      <form class="mm-form" id="mm-form" novalidate autocomplete="off">'
             '<div class="dr-field"><label for="mm-in">Your answer</label>'
             '<input class="dr-input" id="mm-in" type="text" inputmode="decimal" enterkeyhint="go" autocomplete="off" '
             'autocapitalize="off" spellcheck="false" aria-describedby="mm-msg"></div>'
             '<button class="mm-sign" type="button" id="mm-sign" aria-label="Switch between positive and negative">&plusmn;</button>'
             '<button class="btn" type="submit" id="mm-submit">Submit</button>'
             '<button class="btn-ghost" type="button" id="mm-skip">Skip</button></form>')
    o.append('      <p class="mm-msg" id="mm-msg" role="status">Press Enter to submit, Escape to skip.</p>')
    o.append('      <div class="mm-learn" id="mm-learn" hidden><p class="mm-verdict" id="mm-verdict" role="status"></p>'
             '<p class="mm-method" id="mm-method"></p>'
             '<button class="btn" type="button" id="mm-next">Next question</button></div>')
    o.append('      <div class="mm-end"><button class="btn-text" type="button" id="mm-stop">End session and see results</button></div>')
    o.append("    </div>")
    # results
    o.append('    <div id="mm-results" hidden>')
    o.append('      <h3 class="mm-results-h" id="mm-results-h" tabindex="-1">Session complete</h3>')
    o.append('      <p class="dr-note" id="mm-res-what"></p>')
    o.append('      <p class="dr-note" id="mm-late" hidden>Time ran out before your last answer arrived, so it was not counted.</p>')
    o.append('      <dl class="dr-kpis" id="mm-kpis"></dl>')
    o.append('      <p class="mm-pb" id="mm-res-pb"></p>')
    o.append('      <div class="dr-tbl-wrap" id="mm-cats" tabindex="0" role="region" aria-label="Accuracy by question type"></div>')
    o.append('      <h3 id="mm-review-h">Review</h3>')
    o.append('      <ol class="mm-review" id="mm-review"></ol>')
    o.append('      <div class="dr-actions"><button class="btn" type="button" id="mm-again">Go again</button>'
             '<button class="btn-ghost" type="button" id="mm-change">Change settings</button></div>')
    o.append("    </div>")
    o.append("  </section>")
    # record
    o.append('  <section class="dr-panel" aria-labelledby="mm-rec-h">')
    o.append('    <h2 id="mm-rec-h">Your record</h2>')
    o.append('    <p class="mm-pb" id="mm-rec-pb"></p>')
    o.append('    <div class="dr-tbl-wrap" id="mm-rec-list" tabindex="0" role="region" aria-label="Recent sessions"></div>')
    o.append('    <button class="btn-text" type="button" id="mm-clear" hidden>Delete my mental maths history</button>')
    o.append("  </section>")
    # notes
    o.append('  <div class="dr-prose">')
    o.append("  <h2>How answers are marked</h2>")
    o.append("  <ul>")
    o.append("    <li>Most answers are exact: type the number, with or without commas. &minus;1,200, &minus;1200 and 1200.0 all work, "
             "as do .4375 and fractions such as 7/16.</li>")
    o.append("    <li>When a question says <b>to 2 dp</b>, anything within half a unit of the last place is accepted (&plusmn;0.005 for 2 dp).</li>")
    o.append("    <li>Estimates say how close you need to be, for example <b>within 1%</b>.</li>")
    o.append("    <li>P&amp;L and expected value can be negative: use a minus sign, or the &plusmn; button on a phone keypad.</li>")
    o.append("    <li>The timer runs on the clock, not on the page, so switching tabs does not pause it. "
             "An answer that arrives after time is up is not counted.</li>")
    o.append("    <li>In timed modes you see no marking until the end, then a review of every mistake with its method.</li>")
    o.append("  </ul>")
    o.append("  <h2>Getting faster</h2>")
    o.append("  <p>Speed comes from a few habits: split numbers at a round value (47 &times; 6 is 40 &times; 6 plus 7 &times; 6), "
             "know the eighths and sixteenths as decimals, and turn percentages into fractions where you can. For the finance sums, "
             "anchor on one unit first: one basis point of the amount, one pip on the notional, or the DV01, which is already the P&amp;L for a one basis point move. "
             f'For the full formulas behind the bigger questions, see the <a href="{site}/calculators.html">calculators</a>, and for '
             f'pricing under uncertainty try <a href="{site}/market-making.html">market-making practice</a>.</p>')
    o.append("  <p>Your history is saved in this browser only. It does not touch your flashcard progress.</p>")
    o.append("  </div>")
    o.append('  <script src="/assets/vplog.js" defer></script>')
    o.append("  <script>" + JS + "</script>")
    return "\n".join(o)
