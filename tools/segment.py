"""Własne cyfry segmentowe: wąskie, lekko pochylone, zaokrąglone rogi, szpiczaste końce, cienkie nacięcia."""
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from shapely.affinity import affine_transform
W, H, T, MID = 530, 1000, 172, 500
CUT, SHEAR, LSB, ADV, COLON = 17, .078, 34, 700, 300
SEG = {0:'abcdef', 1:'bc', 2:'abged', 3:'abgcd', 4:'fgbc', 5:'afgcd', 6:'afgedc', 7:'abc', 8:'abcdefg', 9:'abcdfg'}
OUT = box(0, 0, W, H).buffer(-.72*T).buffer(.72*T, quad_segs=8)
def digit(s):
    s = set(s); P = []; x = W-T; h = .5*T; g = 9
    up = lambda q: Polygon([(q, H-T), (q+T, H-T), (q+T, MID+h), (q+T/2, MID+g), (q, MID+h)])
    lo = lambda q: Polygon([(q, T), (q+T, T), (q+T, MID-h), (q+T/2, MID-g), (q, MID-h)])
    if 'a' in s: P.append(box(T, H-T, x, H))
    if 'd' in s: P.append(box(T, 0, x, T))
    if 'b' in s: P.append(up(x))
    if 'c' in s: P.append(lo(x))
    if 'f' in s: P.append(up(0))
    if 'e' in s: P.append(lo(0))
    if 'g' in s:
        k = T/2+14; P.append(Polygon([(k, MID), (k+h*.92, MID+h*.94), (W-k-h*.92, MID+h*.94), (W-k, MID), (W-k-h*.92, MID-h*.94), (k+h*.92, MID-h*.94)]))
    c = lambda both, one, two, sq, p1, p2: P.append(sq.intersection(OUT) if one in s and two in s else Polygon(p1) if one in s else Polygon(p2) if two in s else Polygon())
    c(0, 'a', 'f', box(0, H-T, T, H), [(.1*T, H-T), (T, H-T), (T, H), (.6*T, H), (.22*T, H-.3*T)], [(0, H-T), (T, H-T), (.42*T, H), (0, H-.55*T)])
    c(0, 'a', 'b', box(x, H-T, W, H), [(x, H-T), (x, H), (x+.5*T, H)], [(x, H-T), (W, H-T), (W, H-.5*T), (x+.62*T, H)])
    c(0, 'd', 'e', box(0, 0, T, T), [(.1*T, T), (T, T), (T, 0), (.6*T, 0), (.22*T, .3*T)], [(0, T), (T, T), (.42*T, 0), (0, .55*T)])
    c(0, 'd', 'c', box(x, 0, W, T), [(x, 0), (x+.4*T, 0), (x+.92*T, .62*T), (x+.92*T, T), (x, T)], [(x, T), (W, T), (W, .6*T), (x+.55*T, 0)])
    u = unary_union(P)
    cuts = [LineString([(x-14, H-T-14), (x+.6*T, H+14)]), LineString([(T+14, H-T-14), (.45*T, H+14)]), LineString([(-20, H-T-CUT/2), (T+4, H-T-CUT/2)]),
            LineString([(-20, T+CUT/2), (T+4, T+CUT/2)]), LineString([(x-14, T+14), (x+.62*T, -14)]), LineString([(x-4, T+CUT/2), (W+20, T+CUT/2)])]
    if 'f' not in s: cuts.pop(2)
    u = u.difference(unary_union([l.buffer(CUT/2, cap_style='flat') for l in cuts]))
    return u.buffer(-7).buffer(7, quad_segs=3)
def glyph(shape, dx=LSB):
    p = TTGlyphPen(None)
    if shape is not None:
        sh = affine_transform(shape, [1, SHEAR, 0, 1, dx, 0]).simplify(1.2)
        for q in getattr(sh, 'geoms', [sh]):
            if q.is_empty or q.area < 300: continue
            for ring, cw in [(q.exterior, True)] + [(i, False) for i in q.interiors]:
                pts = [(round(a), round(b)) for a, b in ring.coords[:-1]]
                if (ring.is_ccw) == cw: pts = pts[::-1]
                p.moveTo(pts[0]); [p.lineTo(v) for v in pts[1:]]; p.closePath()
    return p.glyph()
def make(path):
    order, cmap, gl, mt = ['.notdef', 'space'], {32: 'space'}, {'.notdef': glyph(None), 'space': glyph(None)}, {'.notdef': (ADV, 0), 'space': (ADV, 0)}
    def add(ch, sh, adv, dx=LSB):
        n = f'u{ord(ch):04X}'; order.append(n); cmap[ord(ch)] = n; gl[n] = glyph(sh, dx); mt[n] = (adv, 0)
    for d, s in SEG.items(): add(str(d), digit(s), ADV)
    add('-', digit('g'), ADV)
    s = 118; dot = lambda y: box(0, y-s/2, s, y+s/2).buffer(-22).buffer(22)
    add(':', unary_union([dot(345), dot(655)]), COLON, (COLON-s)/2-SHEAR*500)
    for n, g in gl.items():  # lewy margines musi zgadzać się z kształtem, inaczej cyfry się przesuwają
        if g.numberOfContours: g.recalcBounds(None); mt[n] = (mt[n][0], g.xMin)
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(gl); fb.setupHorizontalMetrics(mt)
    fb.setupHorizontalHeader(ascent=1000, descent=0); fb.setupNameTable(dict(familyName='TarczaSegmenty', styleName='Regular'))
    fb.setupOS2(sTypoAscender=1000, sTypoDescender=0, sTypoLineGap=0, usWinAscent=1000, usWinDescent=0); fb.setupPost(); fb.save(path)
if __name__ == '__main__':
    import sys; make(sys.argv[1])
