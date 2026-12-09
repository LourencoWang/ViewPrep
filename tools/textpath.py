"""Turn text set in Geist into SVG path data (outlines), shaped and kerned by HarfBuzz."""
import functools, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

import os
# Geist (SIL Open Font Licence), from the npm package "geist". Point GEIST_VF at the file.
VF = os.environ.get('GEIST_VF', 'node_modules/geist/dist/fonts/geist-sans/Geist-Variable.ttf')
_blob = hb.Blob.from_file_path(VF)

@functools.lru_cache(None)
def _inst(w):
    return instancer.instantiateVariableFont(TTFont(VF), {'wght': w})

def shape(text, w, features=None):
    face = hb.Face(_blob); font = hb.Font(face); font.set_variations({'wght': w})
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, features or {'kern': True, 'liga': True})
    names = [font.glyph_to_string(i.codepoint) for i in buf.glyph_infos]
    return names, [(p.x_advance, p.x_offset, p.y_offset) for p in buf.glyph_positions]

def text_path(text, w, size, x=0.0, y=0.0, tracking=0.0, upm=1000, glyph_names=None):
    """Return (d, advance_px, per-glyph boxes). y is the baseline. tracking in em."""
    f = _inst(w); gs = f.getGlyphSet()
    names, pos = shape(text, w)
    if glyph_names:  # swap glyphs, e.g. {'i': 'dotlessi'}
        names = [glyph_names.get(n, n) for n in names]
    s = size / upm; pen = SVGPathPen(gs, ntos=lambda v: ('%.2f' % v).rstrip('0').rstrip('.'))
    cx = 0.0; boxes = []
    for n, (adv, xo, yo) in zip(names, pos):
        ox = x + (cx + xo) * s; oy = y - yo * s
        tp = TransformPen(pen, (s, 0, 0, -s, ox, oy)); gs[n].draw(tp)
        bp = BoundsPen(gs); gs[n].draw(bp)
        b = bp.bounds or (0, 0, 0, 0)
        boxes.append((n, ox + b[0] * s, oy - b[3] * s, ox + b[2] * s, oy - b[1] * s, ox, gs[n].width * s))
        cx += adv + tracking * upm
    return pen.getCommands(), (cx - tracking * upm) * s, boxes
