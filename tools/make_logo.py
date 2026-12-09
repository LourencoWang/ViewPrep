"""Draw the ViewPrep logo and write it to the site.

The mark is two flashcards fanned from one point so they make a V: the front
card and the back card, the two faces of a flashcard, on an ink tile. The
wordmark is "viewprep." set in Geist at weight 760 and turned into outlines,
so it looks the same whether or not the web font has loaded: "view" in ink,
"prep" in grey, and a square full stop, the same full stop as the homepage
headline.

Writes:
  assets/logo.svg  the header lockup, coloured by CSS classes so it follows the
                   light and dark themes; build_pages.py inlines it everywhere
  favicon.svg      the mark alone, fixed colours

Needs fontTools and uharfbuzz (pip) and Geist-Variable.ttf (npm package
"geist"; set GEIST_VF to its path). The site build itself needs none of this.
Run from the repository root: python3 tools/make_logo.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textpath as t

# --- the mark, in a 64-unit square ----------------------------------------------
CARD_W, CARD_H, CARD_R = 15, 40, 3.5     # a card
PIVOT = (32, 51)                          # where the two cards meet
ANGLE = 24                                # how far each card leans
TILE_R = 14

def card(cls, angle, fill=None):
    px, py = PIVOT
    f = f' fill="{fill}"' if fill else ''
    return (f'<rect class="{cls}" x="{px - CARD_W / 2:g}" y="{py - CARD_H:g}" width="{CARD_W}" height="{CARD_H}" '
            f'rx="{CARD_R}" transform="rotate({angle} {px} {py})"{f}/>')

def mark(tile=None, front=None, back=None, classes=True):
    c = (lambda n: n) if classes else (lambda n: '')
    tf = f' fill="{tile}"' if tile else ''
    return (f'<rect class="{c("lg-tile")}" width="64" height="64" rx="{TILE_R}"{tf}/>'
            + card(c('lg-card lg-back'), -ANGLE, back) + card(c('lg-card lg-front'), ANGLE, front)).replace(' class=""', '')

# --- the wordmark ---------------------------------------------------------------
FS, WGHT, TRACK = 50, 760, -0.045         # font size in mark units, weight, tracking (em)
GAP = 24                                  # space between mark and word
X_CENTRE = 33                             # the x-height sits centred on the tile, a touch low
STOP = 0.19                               # the square full stop, as a share of the font size

def wordmark(x0):
    base = X_CENTRE + 0.265 * FS
    d1, a1, _ = t.text_path('view', WGHT, FS, x0, base, TRACK)
    x = x0 + a1 + TRACK * FS
    d2, a2, _ = t.text_path('prep', WGHT, FS, x, base, TRACK)
    x += a2 + 0.03 * FS
    s = STOP * FS
    stop = f'<rect class="lg-stop" x="{x:.2f}" y="{base - s:.2f}" width="{s:.2f}" height="{s:.2f}" rx="{s * 0.12:.2f}"/>'
    return (f'<path class="lg-view" d="{d1}"/><path class="lg-prep" d="{d2}"/>' + stop), x + s

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    word, right = wordmark(64 + GAP)
    w = round(right + 1, 1)
    lockup = (f'<svg class="vp-logo" viewBox="0 0 {w:g} 64" width="{w * 26 / 64:.0f}" height="26" '
              f'aria-hidden="true" focusable="false">{mark()}{word}</svg>')
    open(os.path.join(root, 'assets', 'logo.svg'), 'w').write(lockup + '\n')
    fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="ViewPrep">'
           + mark('#0A0A0A', '#FFFFFF', '#8F8F8F', classes=False) + '</svg>\n')
    open(os.path.join(root, 'favicon.svg'), 'w').write(fav)
    print('logo.svg', len(lockup), 'bytes; viewBox width', w)

if __name__ == '__main__':
    main()
