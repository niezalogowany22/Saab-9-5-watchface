"""Własna czcionka pikselowa 5x7 (wielkie litery, polskie i zachodnie znaki)."""
import unicodedata
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
G = {'0':'0E11111111110E','1':'040C040404040E','2':'0E11010204081F','3':'1F02040201110E','4':'02060A121F0202','5':'1F101E0101110E',
 '6':'0608101E11110E','7':'1F010204080808','8':'0E11110E11110E','9':'0E11110F01020C','A':'0E1111111F1111','B':'1E11111E11111E',
 'C':'0E11101010110E','D':'1C12111111121C','E':'1F10101E10101F','F':'1F10101E101010','G':'0E11101711110F','H':'1111111F111111',
 'I':'0E04040404040E','J':'0702020202120C','K':'11121418141211','L':'1010101010101F','M':'111B1515111111','N':'11111915131111',
 'O':'0E11111111110E','P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211','S':'0F10100E01011E','T':'1F040404040404',
 'U':'1111111111110E','V':'11111111110A04','W':'1111111515150A','X':'11110A040A1111','Y':'1111110A040404','Z':'1F01020408101F',
 'Ł':'0808 0A0C1808 0F'.replace(' ',''),'-':'0000001F000000','+':'0004041F040400',':':'00000400000400','.':'00000000000004',',':'00000000040408',
 '!':'04040404000004','?':'0E110102040004','/':'00010204081000','(':'02040808080402',')':'08040202020408',"'":'04040800000000',
 '"':'0A0A0000000000','&':'0C12140815120D','%':'18190204081303','#':'0A0A1F0A1F0A0A','@':'0E11010D15150E','°':'0E0A0E00000000','…':'00000000000015','*':'00041504150400','=':'00001F001F0000','_':'0000000000001F'}
ALIAS = {'–':'-','—':'-','−':'-','’':"'",'‘':"'",'”':'"','„':'"','“':'"','ß':'S','Ø':'O','Đ':'D'}
MARK = {'\u0301':[(3,8.6),(2,7.6)],'\u0300':[(1,8.6),(2,7.6)],'\u0307':[(2,8)],'\u0308':[(1,8),(3,8)],'\u0302':[(2,8.6),(1,7.6),(3,7.6)],
        '\u030c':[(1,8.6),(3,8.6),(2,7.6)],'\u0303':[(1,8),(2,8.6),(3,8),(4,8.6)],'\u030a':[(2,8.4)],'\u0328':[(3,-1),(4,-2)],'\u0327':[(2,-1),(1,-2)],'\u030b':[(1,8),(3,8)]}
def rects(code):
    out = []
    for j in range(7):
        b = int(code[j*2:j*2+2], 16); i = 0
        while i < 5:
            if b >> (4-i) & 1:
                k = i
                while k < 5 and b >> (4-k) & 1: k += 1
                out.append((i, 6-j, k-i)); i = k
            else: i += 1
    return out
def make(path, ry=1, name='TarczaPiksel'):  # ry: wysokość piksela względem szerokości
    order, cmap, gl, mt = ['.notdef', 'space'], {32: 'space', 0xa0: 'space', 0x202f: 'space'}, {}, {}
    def glyph(rs, w):
        p = TTGlyphPen(None)
        for x, y, n in rs:
            a, b, h = round(x*100), round(y*100*ry), round(100*ry)+2
            p.moveTo((a, b)); p.lineTo((a, b+h)); p.lineTo((a+n*100, b+h)); p.lineTo((a+n*100, b)); p.closePath()
        return p.glyph(), w
    gl['.notdef'], w = glyph(rects(G['?']), 600); mt['.notdef'] = (w, 0)
    gl['space'], w = glyph([], 400); mt['space'] = (w, 0)
    def add(ch, base, marks=()):
        rs = rects(G[base]); lo = min(r[0] for r in rs); hi = max(r[0]+r[2] for r in rs)
        rs = rs + [(x, y, 1) for m in marks for x, y in MARK[m]]
        lo = min(r[0] for r in rs); hi = max(r[0]+r[2] for r in rs)
        n = f'u{ord(ch):04X}'; order.append(n)
        gl[n], w = glyph([(x-lo, y, k) for x, y, k in rs], (hi-lo+1)*100); mt[n] = (w, 0); cmap[ord(ch)] = n
        l = ch.lower()
        if len(l) == 1: cmap[ord(l)] = n
    for c in G: add(c, c)
    for o in range(0xc0, 0x180):
        c = chr(o)
        if c != c.upper() or c in G: continue
        d = unicodedata.normalize('NFD', c)
        if d[0] in G and len(d) == 2 and d[1] in MARK: add(c, d[0], d[1])
    for a, b in ALIAS.items(): cmap[ord(a)] = cmap[ord(b)]
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(gl); fb.setupHorizontalMetrics(mt)
    fb.setupHorizontalHeader(ascent=round(1000*ry), descent=-round(300*ry))
    fb.setupNameTable(dict(familyName=name, styleName='Regular')); fb.setupOS2(sTypoAscender=round(1000*ry), sTypoDescender=-round(300*ry), sTypoLineGap=0, usWinAscent=round(1000*ry), usWinDescent=round(300*ry)); fb.setupPost()
    fb.save(path)

