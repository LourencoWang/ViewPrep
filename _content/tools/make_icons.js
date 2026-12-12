// Draws the ViewPrep icon set and the link-preview image from one definition.
// Run from the repo root:  node _content/tools/make_icons.js
// Writes favicon.svg, favicon32.png, favicon192.png, appletouchicon.png and ogimage.png.
// The mark is a high-contrast serif V: thick left arm, hairline right arm, hairline serifs.
// Small sizes use a slightly heavier hairline so it survives at 16-32 px.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const INK = '#0A0A0A', PAPER = '#FFFFFF';
const V_FULL = '<path d="M13.5 14.8 L24.5 14.8 L36.42 38.25 L45.1 14.8 L48.5 14.8 L35.1 51 L31.9 51 Z"/><rect x="10" y="13" width="18" height="1.8"/><rect x="41.5" y="13" width="10.5" height="1.8"/>';
const V_SMALL = '<path d="M13.5 14.8 L24.5 14.8 L35.61 36.66 L43.7 14.8 L48.5 14.8 L35.1 51 L31.9 51 Z"/><rect x="10" y="12.2" width="18" height="2.6"/><rect x="41.5" y="12.2" width="10.5" height="2.6"/>';
const tile = (v) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="ViewPrep"><rect width="64" height="64" fill="${INK}"/><g fill="${PAPER}">${v}</g></svg>`;

const OG = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;700;800&family=Instrument+Serif:ital@1&display=block" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;background:${INK};color:#FAFAFA;font-family:Geist,sans-serif;padding:64px 72px;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:14px;font-weight:750;font-size:30px;letter-spacing:-.035em}
.brand svg{width:40px;height:40px;display:block}
h1{margin-top:auto;font-weight:700;font-size:104px;line-height:.98;letter-spacing:-.045em}
h1 em{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;font-size:1.1em;letter-spacing:-.01em;color:#4B7BF0}
.sub{margin-top:26px;font-size:30px;color:#A3A3A3;letter-spacing:-.015em}
.foot{margin-top:44px;padding-top:22px;border-top:1px solid #2A2A2A;display:flex;justify-content:space-between;font-size:20px;color:#A3A3A3;letter-spacing:-.005em}
.foot b{color:#FAFAFA;font-weight:500}
</style></head><body>
<div class="brand"><svg viewBox="0 0 64 64"><g fill="#FAFAFA">${V_FULL}</g></svg>ViewPrep</div>
<h1>Flip the <em>card.</em><br>Know the <em>numbers.</em></h1>
<p class="sub">Free flashcards for finance interviews.</p>
<div class="foot"><span>Eight finance careers &middot; Free &middot; No account needed</span><b>viewprep.net</b></div>
</body></html>`;

(async () => {
  fs.writeFileSync(path.join(ROOT, 'favicon.svg'), tile(V_SMALL) + '\n');
  const b = await chromium.launch();
  const shot = async (html, w, h, file) => {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await p.setContent(html, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(ROOT, file), clip: { x: 0, y: 0, width: w, height: h } });
    await p.close();
  };
  const page = (svg, px) => `<html><body style="margin:0">${svg.replace('<svg ', `<svg width="${px}" height="${px}" style="display:block" `)}</body></html>`;
  await shot(page(tile(V_SMALL), 32), 32, 32, 'favicon32.png');
  await shot(page(tile(V_FULL), 192), 192, 192, 'favicon192.png');
  await shot(page(tile(V_FULL), 180), 180, 180, 'appletouchicon.png');
  await shot(OG, 1200, 630, 'ogimage.png');
  await b.close();
  console.log('wrote favicon.svg, favicon32.png, favicon192.png, appletouchicon.png, ogimage.png');
})();
