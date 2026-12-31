"""Tworzy czcionki, grafiki, watchface.xml i podgląd. Użycie: build.py <node_modules>"""
import math, os, re, subprocess, sys
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
NM = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = f'{ROOT}/watchface/src/main/res'
DR = f'{RES}/drawable-nodpi'
FD = os.path.expanduser('~/.fonts'); os.makedirs(FD, exist_ok=True)
GREEN, AMBER, NEEDLE, RED = '#1fe06a', '#ffa63d', '#ff6a20', '#ff3a26'
WIN, GHOST, TCOL = '#371a08', '#54280b', '#ffb650'

# --- czcionki -------------------------------------------------------------
f = TTFont(f'{NM}/dseg/fonts/DSEG7-Classic/DSEG7Classic-BoldItalic.ttf')  # licznik kroków
f['OS/2'].usWinDescent = 0; f['hhea'].descent = 0; f['OS/2'].sTypoAscender = 1000
f['OS/2'].sTypoDescender = 0; f['OS/2'].sTypoLineGap = 0
for r in f['name'].names:
    if r.nameID in (1, 3, 4, 6, 16): r.string = 'Zegary7'
    if r.nameID in (2, 17): r.string = 'Regular'
f['OS/2'].fsSelection = 0x40; f['head'].macStyle = 0; f['OS/2'].usWeightClass = 400
f.save(f'{RES}/font/zegary7.ttf'); f.save(f'{FD}/zegary7.ttf')
f = TTFont(f'{NM}/@fontsource/cabin/files/cabin-latin-500-normal.woff2'); f.flavor = None
for r in f['name'].names:
    if r.nameID in (1, 4, 16): r.string = 'CabinTarcza'
f['OS/2'].usWeightClass = 400; f.save(f'{FD}/cabintarcza.ttf'); f.save(f'{RES}/font/cabin.ttf')
CAB = (f['hhea'].ascent + f['hhea'].descent) / f['head'].unitsPerEm / 2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel, segment
for d in (f'{RES}/font/segmenty.ttf', f'{FD}/segmenty.ttf'): segment.make(d)
for d in (f'{RES}/font/piksel_wysoki.ttf', f'{FD}/piksel_wysoki.ttf'): pixel.make(d, 1.5, 'TarczaPikselWysoki')
for d in (f'{RES}/font/piksel.ttf', f'{FD}/piksel.ttf'): pixel.make(d)
subprocess.run(['fc-cache', '-f'], check=True)

# --- pomocnicze -----------------------------------------------------------
def png(svg, name, w, h, px=None):
    subprocess.run(['rsvg-convert', '-w', str(px or w), '-o', f'{DR}/{name}.png'], check=True,
        input=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{svg}</svg>'.encode())
def pt(cx, cy, r, a):
    a = math.radians(a); return f'{cx+r*math.cos(a):.2f} {cy+r*math.sin(a):.2f}'
def arc(cx, cy, r, a, b, col, w):
    return f'<path d="M{pt(cx,cy,r,a)}A{r} {r} 0 {int(b-a>180)} 1 {pt(cx,cy,r,b)}" fill="none" stroke="{col}" stroke-width="{w}"/>'
def icon(n, x, y, s, col=GREEN):
    d = open(f'{NM}/@tabler/icons/icons/outline/{n}.svg').read()
    d = re.sub(r'<!--.*?-->', '', d, flags=re.S); d = re.sub(r'</?svg[^>]*>', '', d, flags=re.S)
    return f'<g transform="translate({x} {y}) scale({s/24})" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</g>'
def cabin(x, y, t, s=19, col=GREEN, ls=0):
    return f'<text x="{x}" y="{y}" font-family="CabinTarcza" font-size="{s}" fill="{col}" text-anchor="middle" letter-spacing="{ls}">{t}</text>'
def seg(box, t, size, col, fam='TarczaSegmenty', align='END'):
    x, y, w, h = box
    ax, an = {'END': (x+w, 'end'), 'CENTER': (x+w/2, 'middle'), 'START': (x, 'start')}[align]
    return f'<text x="{ax}" y="{y+h/2+size/2}" font-family="{fam}" font-size="{size}" fill="{col}" text-anchor="{an}">{escape(t)}</text>'

# --- pola: okienko, tekst (x, y, szer., wys.) -----------------------------
W7 = .7
def whole(x, y, w, h):  # format wymaga liczb całkowitych; prawa krawędź wspólna z tłem
    a, b = round(x), round(x+w); return (a, y, b-a, h)
def field(win, size, cells, colon=0):
    x, y, w, h = win; tw = size*(cells*W7+colon*.3); return whole(x+(w-tw)/2, y, tw, h)
WINS = dict(temp=(77,350,73,24), sun=(206,37,76,26), date=(137,69,173,26), time=(77,100,296,94),
            steps=(77,303,92,24), hr=(300,303,62,24), bat=(300,350,62,24), event=(141,403,168,25))
Z_TIME, Z_STEPS = 87, 21  # wielkości cyfr
TEMP, SUN = (81,342,69,40), (208,30,75,40)
TIME, STEPS = field(WINS['time'], Z_TIME, 4, 1), whole(WINS['steps'][0]+(WINS['steps'][2]-5*.816*Z_STEPS)/2, WINS['steps'][1], 5*.816*Z_STEPS, WINS['steps'][3])
HR, BAT, PCT = (304,295,57,40), (304,342,57,40), (343,342,18,40)  # % ma osobne pole za liczbą
DOW, DAY, MON = (140,62,58,40), (203,62,44,40), (252,62,60,40)  # data pikselowo: dzień | numer | miesiąc
STEP_HUB, HR_HUB, T_HUB, BAT_HUB = (120, 269), (314, 268), (195, 362), (255, 362)

def rects(*rs): return ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>' for x, y, w, h, r, c in rs)
def hubdot(h, r): return f'<circle cx="{h[0]}" cy="{h[1]}" r="{r}" fill="#1d2022"/>'

# --- tło ------------------------------------------------------------------
ticks = [122,152,181,216,252,288,324,359,372,385,396,406,414,420]
def tick(a, r, w, col):
    return f'<path d="M{pt(225,225,r,a)}L{pt(225,225,218,a)}" stroke="{col}" stroke-width="{w}"/>'
b = '<rect width="450" height="450" fill="#050607"/>'
for i, a in enumerate(ticks):
    b += tick(a, 203 if i < 8 else 208, 3, GREEN)
    if i < 13: b += tick((a+ticks[i+1])/2, 211, 2.5, '#ff9a1f' if i == 2 else GREEN)
for k, (x, y, w, h) in WINS.items():
    if k != 'event' and k != 'sun':
        b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{WIN}"/>'
b += seg(STEPS, '88888', Z_STEPS, GHOST, 'Zegary7')
q = 230/7
for i in range(6): b += arc(*STEP_HUB, 54, 155+i*q+(.8 if i else 0), 155+(i+1)*q-.8, GREEN, 4)
for i in range(5): b += arc(*STEP_HUB, 54, 353+i*6.8, 357.6+i*6.8, RED, 5)
for i in range(8):
    lx, ly = map(float, pt(*STEP_HUB, 68, 155+i*q).split()); b += cabin(lx, ly+6, i, 17)
b += cabin(314, 296, 'turbo', 17, ls=1)
TC = (313, 321)
def turbo_seg(p0, p1, c):
    g = [p0+(p1-p0)*k/20 for k in range(21)]
    return '<path d="M' + 'L'.join([pt(*TC,100,a) for a in g] + [pt(*TC,98.2-6.5*(a-237)/66,a) for a in g[::-1]]) + f'Z" fill="{c}"/>'
for z in ((237, 264, GREEN), (265.3, 284.3, '#ff9a1f'), (285.6, 303, RED)): b += turbo_seg(*z)
b += icon('heartbeat', 274, 304, 22)
# temperatura i paliwo obok siebie, łukami na zewnątrz
b += arc(*T_HUB, 34, 145, 213, GREEN, 4) + arc(*T_HUB, 34, 133, 141, '#3d8bff', 4) + arc(*T_HUB, 34, 217, 227, RED, 4)
b += arc(*BAT_HUB, 34, -33, 35, GREEN, 4) + arc(*BAT_HUB, 34, -47, -37, GREEN, 4) + arc(*BAT_HUB, 34, 39, 47, RED, 4)
b += cabin(156, 341, 'H', 15) + cabin(160, 396, 'L', 15) + cabin(294, 341, 'F', 15) + cabin(290, 396, 'R', 15)
for h, w in ((STEP_HUB, 13), (HR_HUB, 13), (T_HUB, 8), (BAT_HUB, 8)): b += hubdot(h, w)
png(b, 'tlo', 450, 450)
# tryb nocny jak Night Panel: sama skala do 140 i godzina
NG = '#13a34b'
nb = ''.join(tick(a, 203, 3, NG) + (tick((a+ticks[i+1])/2, 211, 2.5, '#b86f14' if i == 2 else NG) if i < 7 else '') for i, a in enumerate(ticks[:8]))
png(nb, 'noc_skala', 450, 450)

# --- wskazówki (kwadrat, oś na środku, ostrze w prawo) ----------------------
def needle(back, half, length):
    return f'<path d="M-{back}-{half}A{half} {half} 0 0 0-{back} {half}L{length} 1.5V-1.5Z" fill="{NEEDLE}" transform="translate(80 80)"/>'
NEEDLES = dict(wsk_kroki=needle(9,4.5,51), wsk_turbo=needle(9,4,45), wsk_bateria=needle(9,3,30), wsk_temp=needle(9,3,30))
for n, s in NEEDLES.items(): png(s, n, 160, 160, 320)

# --- pogoda: kod warunków -> ikona ----------------------------------------
WX = ['question-mark','sun','cloud','cloud-fog','cloud-rain-heavy','snowflake','cloud-rain','cloud-snow','sun',
      'cloud-storm','cloud-sleet','cloud-snow','cloud-drizzle','mist','cloud-sun','wind']
NIGHT = {1: 'moon', 8: 'moon', 14: 'cloud-moon'}
ren = lambda n: 'w_'+n.replace('-', '_')
for n in set(WX) | set(NIGHT.values()): png(icon(n, 0, 0, 24), ren(n), 24, 24, 56)
# kontrolki deski rozdzielczej: grube, kanciaste symbole; zapalone mają poświatę
LAMPS = dict(silnik='<g stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="M6.4 8.8H8.8L10 7.4H15.4L16.7 8.8H18V10.8H19.4V9.4H21.6V16.8H19.4V15.2H18V17.8H10.6L8.6 15.8H6.4Z"/><path d="M3 9.4V15.2M3 12.3H6.4M9.4 4.6H15.8M12.6 4.6V7.4"/></g>',
             akumulator='<path d="M2.6 7.6H21.4V18.6H2.6Z"/><path d="M5.2 5.4H9M15 5.4H18.8M5.4 13.1H10M13.7 13.1H18.7M16.2 10.6V15.6"/>')
def lampa(n, col, glow=None):
    sym = lambda c: f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="miter">{LAMPS[n]}</g>'
    g = sym(col)
    f = f'<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4"/></filter></defs><g filter="url(#g)">{sym(glow)}</g>' if glow else ''
    return f'<svg x="0" y="0" width="36" height="36" viewBox="-6 -6 36 36">{f}{g}</svg>'
png(lampa('silnik', '#ffb030', '#ff5310'), 'check_engine', 36, 36, 120)
png(lampa('akumulator', GREEN), 'aku_ok', 36, 36, 80)
def info(c): return ''.join(f'<text x="35" y="{y}" font-family="CabinTarcza" font-size="14.5" fill="{c}" stroke="{c}" stroke-width=".5" text-anchor="middle" letter-spacing=".6">{t}</text>' for y, t in ((22, 'INFO'), (36, 'DISPL')))
png('<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.6"/></filter></defs><g filter="url(#g)">' + info('#ff1a10') + '</g>' + info('#ff4a3a'), 'info_displ', 70, 46, 210)
png(icon('sunrise', 0, 0, 24), 'slonce', 24, 24, 56)

# --- XML ------------------------------------------------------------------
def geo(b): return 'x="%g" y="%g" width="%g" height="%g"' % tuple(b)
def text(box, tpl, expr, size, col, fam='segmenty', align='END', ell=False, extra=''):
    ps = ''.join(f'<Parameter expression="{escape(e)}"/>' for e in expr)
    body = f'<Template><![CDATA[{tpl}]]>{ps}</Template>' if expr else tpl
    # zapas po lewej/prawej, żeby pochyłe cyfry i 3-znakowe liczby nie były ucinane
    x, y, w, h = box
    if align == 'END': x, w = x-6, w+6
    elif align == 'CENTER': x, w = x-6, w+12
    e = ' ellipsis="TRUE"' if ell else ''
    return f'<PartText {geo((round(x,2), y, round(w,2), h))}>{extra}<Text align="{align}" maxLines="1"{e}><Font family="{fam}" size="{size}" color="{col}">{body}</Font></Text></PartText>'
def cond(exprs, default):
    ex = ''.join(f'<Expression name="{n}"><![CDATA[{e}]]></Expression>' for n, e, _ in exprs)
    return f'<Condition><Expressions>{ex}</Expressions>' + ''.join(f'<Compare expression="{n}">{c}</Compare>' for n, _, c in exprs) + f'<Default>{default}</Default></Condition>'
def needle_xml(img, hub, expr):
    x, y = hub
    return f'<PartImage {geo((x-80, y-80, 160, 160))} pivotX="0.5" pivotY="0.5"><Transform target="angle" value="{expr}"/><Image resource="{img}"/></PartImage>'
WEATHER_APP = 'com.samsung.android.watch.weather'  # nie ma systemowego skrótu do pogody; działa na zegarkach Samsunga
def tap(box, target):
    return f'<PartDraw {geo(box)}><Launch target="{target}"/><Rectangle x="0" y="0" width="{box[2]}" height="{box[3]}"><Fill color="#00000000"/></Rectangle></PartDraw>'
def group(name, inner, attrs='', first=''):
    return f'<Group name="{name}" x="0" y="0" width="450" height="450"{attrs}>{first}{inner}</Group>'
def pick(src, key, n, box, col):  # nazwy dni i miesięcy z res/values*, zależnie od języka zegarka
    t = lambda k: text(box, f'{key}_{k}', [], 30, col, 'piksel', 'END' if key == 'day' else 'START')
    return cond([(f'{key}{k}', f'[{src}] == {k}', t(k)) for k in range(1, n)], t(n))
def date(col):
    return pick('DAY_OF_WEEK', 'day', 7, DOW, col) + text(DAY, '%s', ['[DAY_Z]'], 30, col, 'piksel', 'CENTER') + pick('MONTH', 'month', 12, MON, col)
LAB = (60, round(297-CAB*17)-12, 120, 24)
PM = (325, 188, 48, 32)  # AM/PM pod prawym rogiem godziny, tylko w formacie 12-godzinnym
def clock(col):
    x, y, w, h = TIME
    return f'<DigitalClock {geo((x-6, y, w+12, h))}><TimeText format="hh:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="0" width="{w+12:g}" height="{h}"><Font family="segmenty" size="{Z_TIME}" color="{col}"/></TimeText></DigitalClock>'

def ampm(col):
    return cond([('format_24', '[IS_24_HOUR_MODE]', EMPTY)], cond([('po_poludniu', '[AMPM_STATE] == 1', text(PM, 'PM', [], 20, col, 'piksel'))], text(PM, 'AM', [], 20, col, 'piksel')))
EMPTY = '<PartDraw x="0" y="0" width="1" height="1"><Rectangle x="0" y="0" width="1" height="1"><Fill color="#00000000"/></Rectangle></PartDraw>'

def bitmap(name, over):
    out = ''
    for i, n in enumerate(WX):
        out += f'<{"Character" if i < 10 else "Word"} name="{i}" resource="{ren(over.get(i, n))}" width="56" height="56"/>'
    return f'<BitmapFont name="{name}">{out}</BitmapFont>'
def wicon(f):
    return f'<PartText x="182" y="372" width="28" height="28"><Text><BitmapFont family="{f}" size="27"><Template><![CDATA[%s]]><Parameter expression="[WEATHER.CONDITION] &lt;= 15 ? [WEATHER.CONDITION] : 0"/></Template></BitmapFont></Text></PartText>'
weather = cond([('pogoda', '[WEATHER.IS_AVAILABLE]',
    cond([('dzien', '[WEATHER.IS_DAY]', wicon('pogoda_dzien'))], wicon('pogoda_noc')) + cond([('dlugie', '[WEATHER.TEMPERATURE] <= -10 || [WEATHER.TEMPERATURE] >= 100', text(TEMP, '%s°', ['[WEATHER.TEMPERATURE]'], 30, AMBER, 'piksel')),
       ('stopnie_f', '[WEATHER.TEMPERATURE_UNIT] == 2', text(TEMP, '%s°F', ['[WEATHER.TEMPERATURE]'], 30, AMBER, 'piksel'))],
      text(TEMP, '%s°C', ['[WEATHER.TEMPERATURE]'], 30, AMBER, 'piksel')))],
    text(TEMP, '--°', [], 30, AMBER, 'piksel') + '<PartImage x="182" y="372" width="27" height="27"><Image resource="w_cloud"/></PartImage>')
def tneedle(lo, hi): return needle_xml('wsk_temp', T_HUB, f'135 + (clamp([WEATHER.TEMPERATURE], {lo}, {hi}) - {lo}) * {90/(hi-lo):g}'.replace('- -', '+ '))
TGAUGE = cond([('jest_temp', '[WEATHER.IS_AVAILABLE]', cond([('fahrenheit', '[WEATHER.TEMPERATURE_UNIT] == 2', tneedle(-4, 104))], tneedle(-20, 40)))],
    f'<PartImage {geo((T_HUB[0]-80, T_HUB[1]-80, 160, 160))} pivotX="0.5" pivotY="0.5" angle="135"><Image resource="wsk_temp"/></PartImage>')
CE, AK = (196, 289, 58), (235, 366, 38)
def lamp(alpha): return cond([('rezerwa', '[BATTERY_PERCENT] < 10', f'<PartImage {geo((CE[0], CE[1], CE[2], CE[2]))} alpha="{alpha}"><Image resource="check_engine"/></PartImage>')],
    f'<PartDraw {geo((CE[0], CE[1], 1, 1))}><Rectangle x="0" y="0" width="1" height="1"><Fill color="#00000000"/></Rectangle></PartDraw>')
AKU = f'<PartImage {geo((*AK, AK[2]))}><Image resource="aku_ok"/></PartImage>'
INFO = (190, 242, 70, 46)
NOTE = cond([('powiadomienia', '[UNREAD_NOTIFICATION_COUNT] > 0', f'<PartImage {geo(INFO)}><Image resource="info_displ"/></PartImage>')],
    f'<PartDraw {geo((INFO[0], INFO[1], 1, 1))}><Rectangle x="0" y="0" width="1" height="1"><Fill color="#00000000"/></Rectangle></PartDraw>')
# logo do wyboru w Dostosuj: (id, plik w tools/logo, szerokość na tarczy, środek y); brak pliku = brak pozycji na liście
def logos():
    from PIL import Image
    import io
    def kolor(a): o = Image.new('RGBA', a.size, (0xb8, 0xb8, 0xb8, 0)); o.putalpha(a); return o
    def szary(g):  # jeden odcień dla wszystkich: jasność przechodzi w krycie, kolor jest stały
        k = Image.new('RGBA', g.size, (0, 0, 0, 255)); k.alpha_composite(g); k = k.convert('L'); q = k.histogram(); m = max(range(100, 256), key=lambda v: q[v])
        return kolor(k.point([0 if v < .35*m else min(255, round(v*255/m)) for v in range(256)]))
    out = []
    if os.path.exists(f'{DR}/moja_grafika.png'):
        szary(Image.open(f'{DR}/moja_grafika.png').convert('RGBA')).save(f'{DR}/logo_95.png', optimize=True); out = [('95', 'logo_95', (206, 199, 36, 36))]
    for i, f, w, cy in (('95_sedan', '95_sedan.png', 46, 215), ('95_sportcombi', '95_sportcombi.png', 90, 209), ('93', '93.png', 36, 215),
                        ('napis', 'napis.svg', 70, 217), ('godlo', 'godlo.svg', 35, 222)):
        p = f'{ROOT}/tools/logo/{f}'
        if not os.path.exists(p): continue
        g = Image.open(io.BytesIO(subprocess.run(['rsvg-convert', '-w', '640', p], check=True, capture_output=True).stdout) if f.endswith('svg') else p).convert('RGBA')
        g = szary(g); g = g.crop(g.getchannel('A').getbbox())
        h = round(w*g.height/g.width); kolor(g.getchannel('A').resize((w*3, h*3), Image.LANCZOS)).save(f'{DR}/logo_{i}.png', optimize=True)
        out.append((i, f'logo_{i}', ((226 if w > 80 else 224)-w//2, cy-h//2, w, h)))
    for i, d, _ in out:  # ikona na liście w Dostosuj
        g = Image.open(f'{DR}/{d}.png').convert('RGBA'); g = g.crop(g.getchannel('A').getbbox()); g.thumbnail((76, 76), Image.LANCZOS)
        k = Image.new('RGBA', (96, 96), (5, 6, 7, 255)); k.alpha_composite(g, ((96-g.width)//2, (96-g.height)//2)); k.save(f'{DR}/ikona_{i}.png', optimize=True)
    subprocess.run(['rsvg-convert', '-o', f'{DR}/ikona_brak.png'], check=True, input=b'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96"><rect width="96" height="96" fill="#050607"/><path d="M32 48h32" stroke="#b0b0b0" stroke-width="5" stroke-linecap="round"/></svg>')
    return out
LOGOS = logos()
OWN = '<ListConfiguration id="logo">' + ''.join(f'<ListOption id="{i}"><PartImage {geo(b)}><Image resource="{d}"/></PartImage></ListOption>' for i, d, b in LOGOS) + f'<ListOption id="brak">{EMPTY}</ListOption></ListConfiguration>'
CONF = f'<UserConfigurations><ListConfiguration id="logo" displayName="conf_logo" defaultValue="{LOGOS[0][0]}">' + ''.join(f'<ListOption id="{i}" displayName="logo_{i}" icon="ikona_{i}"/>' for i, _, _ in LOGOS) + '<ListOption id="brak" displayName="logo_brak" icon="ikona_brak"/></ListConfiguration></UserConfigurations>'
DATA = OWN + lamp(255) + NOTE + AKU + weather + TGAUGE + text(LAB, 'label_steps', [], 17, GREEN, 'cabin', 'CENTER') + date(AMBER) + clock(TCOL) + ampm(AMBER) \
  + needle_xml('wsk_kroki', STEP_HUB, '155 + clamp([STEP_COUNT], 0, 7000) * 0.0328571') \
  + text(STEPS, '%s', ['[STEP_COUNT]'], Z_STEPS, AMBER, 'zegary7') \
  + needle_xml('wsk_turbo', HR_HUB, '197 + (clamp([HEART_RATE], 40, 180) - 40) * 0.9') \
  + cond([('jest_tetno', '[HEART_RATE] > 0', text(HR, '%s', ['[HEART_RATE]'], 30, AMBER, 'piksel'))], text(HR, '--', [], 30, AMBER, 'piksel')) \
  + needle_xml('wsk_bateria', BAT_HUB, '45 - [BATTERY_PERCENT] * 0.9') \
  + cond([('pelna', '[BATTERY_PERCENT] >= 100', text(BAT, '%s', ['[BATTERY_PERCENT]'], 30, AMBER, 'piksel'))],
      text((BAT[0], BAT[1], PCT[0]-BAT[0], 40), '%s', ['[BATTERY_PERCENT]'], 30, AMBER, 'piksel') + text(PCT, '%', [], 30, AMBER, 'piksel')) \
  + tap(WINS['time'], 'ALARM') + tap(WINS['date'], 'CALENDAR') + tap((246, 206, 132, 122), 'HEALTH_HEART_RATE') + tap((226, 332, 122, 68), 'BATTERY_STATUS') + tap((152, 332, 72, 68), WEATHER_APP)

HIDE = '<Variant mode="AMBIENT" target="alpha" value="0"/>'
def win(w, h, x=0, y=0): return f'<PartDraw x="{x}" y="{y}" width="{w}" height="{h}"><RoundRectangle x="0" y="0" width="{w}" height="{h}" cornerRadiusX="3" cornerRadiusY="3"><Fill color="{WIN}"/></RoundRectangle></PartDraw>'
def slot(i, box, label, prov, typ, inner):
    comps = ''.join(f'<Complication type="{t}">{c}</Complication>' for t, c in inner)
    return f'<ComplicationSlot slotId="{i}" {geo(box)} displayName="{label}" isCustomizable="TRUE" supportedTypes="{" ".join(t for t, _ in inner if t != "EMPTY")} EMPTY">{HIDE}<BoundingBox x="0" y="0" width="{box[2]}" height="{box[3]}"/><DefaultProviderPolicy defaultSystemProvider="{prov}" defaultSystemProviderType="{typ}"/>{comps}</ComplicationSlot>'
sx, sy = 170, 32
sunin = f'<PartDraw x="36" y="5" width="76" height="26"><RoundRectangle x="0" y="0" width="76" height="26" cornerRadiusX="3" cornerRadiusY="3"><Fill color="{WIN}"/></RoundRectangle></PartDraw>' \
  + cond([('ma_ikone', '[COMPLICATION.MONOCHROMATIC_IMAGE] != null', f'<PartImage x="0" y="2" width="32" height="32" tintColor="{GREEN}"><Image resource="[COMPLICATION.MONOCHROMATIC_IMAGE]"/></PartImage>')],
         '<PartImage x="0" y="2" width="32" height="32"><Image resource="slonce"/></PartImage>') \
  + cond([('dluzszy', 'textLength([COMPLICATION.TEXT]) > 5', text((39, -2, 70, 40), '%s', ['[COMPLICATION.TEXT]'], 20, AMBER, 'piksel_wysoki', 'CENTER', True))],
         text((SUN[0]-sx, -2, SUN[2], 40), '%s', ['[COMPLICATION.TEXT]'], 30, AMBER, 'piksel'))
ew, eh, ex0, ey0 = 168, 25, 12, 9
def ev(tpl, ex): return text((ex0+8, ey0-6, ew-16, eh+12), tpl, ex, 25, AMBER, 'piksel', 'CENTER', True)
def bez_teraz(default, k):  # wydarzenie, które trwa: zegarek wysyła "Teraz: nazwa" / "Now: nazwa"; zostaje sama nazwa
    T = '[COMPLICATION.TEXT]'
    return cond([(f'dosc_znakow_{k}', f'textLength({T}) > 8', cond([(f'teraz_{k}', f'subText({T}, 0, 6) == "Teraz:"', ev('%s', [f'subText({T}, 7, textLength({T}))'])),
                 (f'now_{k}', f'subText({T}, 0, 4) == "Now:"', ev('%s', [f'subText({T}, 5, textLength({T}))']))], default))], default)
event_long = win(ew, eh, ex0, ey0) + cond([('ma_godzine', '[COMPLICATION.TITLE] != null', ev('%s %s', ['subText([COMPLICATION.TITLE], 0, 5)', '[COMPLICATION.TEXT]']))],
  cond([('dlugi', 'textLength([COMPLICATION.TEXT]) > 16', cond([('brak', 'subText([COMPLICATION.TEXT], 0, 4) == "Brak" || subText([COMPLICATION.TEXT], 0, 4) == "No u"', ev('no_events', []))],
       bez_teraz(ev('%s', ['[COMPLICATION.TEXT]']), 'a')))], bez_teraz(ev('%s', ['[COMPLICATION.TEXT]']), 'b')))
event_short = win(ew, eh, ex0, ey0) + cond([('ma_tytul', '[COMPLICATION.TITLE] != null', ev('%s %s', ['[COMPLICATION.TEXT]', '[COMPLICATION.TITLE]']))], ev('%s', ['[COMPLICATION.TEXT]']))

# --- wymienne wskazania: domyślnie puste (widać oryginał), po wyborze zakrywają go -----
BLK = '#050607'
# nazwa, prostokąt pola, zakrycie, ikona, okienko, cyfry, wskazówka (obraz, oś, kąt od, zakres), etykieta
SWAP = [
 ('pogoda', (77,327,73,48), rects((77,350,73,24,3,WIN)), (104,327,22), (77,350,73,24), 20, None)]
for n, bx, cov, *_ in SWAP:
    png(f'<svg x="0" y="0" width="{bx[2]}" height="{bx[3]}" viewBox="{bx[0]} {bx[1]} {bx[2]} {bx[3]}">{cov}</svg>', 'pole_'+n, bx[2], bx[3])
def swap(i, n, bx, cov, ic, wn, size, nd):
    X, Y, W, H = bx
    base = f'<PartImage x="0" y="0" width="{W}" height="{H}"><Image resource="pole_{n}"/></PartImage>'
    txt = text((wn[0]-X+3, wn[1]-Y-6, wn[2]-6, wn[3]+12), '%s', ['[COMPLICATION.TEXT]'], size, AMBER, 'piksel_wysoki', 'CENTER', True).replace(f'x="{wn[0]-X-3}"', f'x="{wn[0]-X+1}"').replace(f'width="{wn[2]+6}"', f'width="{wn[2]-2}"')
    ico = cond([('ma_ikone', '[COMPLICATION.MONOCHROMATIC_IMAGE] != null', f'<PartImage x="{ic[0]-X}" y="{ic[1]-Y}" width="{ic[2]}" height="{ic[2]}" tintColor="{GREEN}"><Image resource="[COMPLICATION.MONOCHROMATIC_IMAGE]"/></PartImage>')],
               f'<PartDraw x="0" y="0" width="1" height="1"><Rectangle x="0" y="0" width="1" height="1"><Fill color="#00000000"/></Rectangle></PartDraw>')
    # bez ikony: przy pogodzie dublowała tę pod wskaźnikiem; krótki tekst wygląda jak domyślna temperatura
    T = '[COMPLICATION.TEXT]'
    duzy = text((TEMP[0]-X, TEMP[1]-Y, TEMP[2], TEMP[3]), '%s', [T], 30, AMBER, 'piksel')
    out = [('SHORT_TEXT', base + cond([('dlugi_tekst', f'textLength({T}) > 4', txt)], duzy)),
           ('EMPTY', tap((0, 0, W, H), WEATHER_APP))]
    if nd:
        img, hub, a0, sw = nd; c = '[COMPLICATION.%s]'
        def nx(v, lo, hi): return base + ico + needle_xml(img, (hub[0]-X, hub[1]-Y), f'{a0} + (clamp({v}, {lo}, {hi}) - {lo}) / ({hi} - {lo}) * {sw}') + txt
        out = [('RANGED_VALUE', nx(c%'RANGED_VALUE_VALUE', c%'RANGED_VALUE_MIN', c%'RANGED_VALUE_MAX')),
               ('GOAL_PROGRESS', nx(c%'GOAL_PROGRESS_VALUE', '0', c%'GOAL_PROGRESS_TARGET_VALUE'))] + out
    sl = slot(i, bx, 'slot_'+n, 'EMPTY', 'EMPTY', out)
    return sl.replace(f'<BoundingBox x="0" y="0" width="{W}" height="{H}"/>', f'<BoundingBox x="0" y="0" width="{W}" height="112"/>') if n == 'turbo' else sl
# niewidoczne pole na obrotomierzu: dotknięcie otwiera aplikację, która liczy kroki (działa na każdym zegarku)
STEPTAP = f'<ComplicationSlot slotId="4" {geo((56, 204, 136, 122))} displayName="slot_steps" isCustomizable="FALSE" supportedTypes="SHORT_TEXT EMPTY">{HIDE}<BoundingBox x="0" y="0" width="136" height="122"/><DefaultProviderPolicy defaultSystemProvider="STEP_COUNT" defaultSystemProviderType="SHORT_TEXT"/><Complication type="SHORT_TEXT">{EMPTY}</Complication></ComplicationSlot>'
SLOTS = STEPTAP + ''.join(swap(i+3, *a) for i, a in enumerate(SWAP))
xml = f'''<?xml version="1.0" encoding="utf-8"?>
<!-- Plik tworzony przez tools/build.py -->
<WatchFace width="450" height="450" clipShape="CIRCLE">
<Metadata key="CLOCK_TYPE" value="DIGITAL"/>
<Metadata key="PREVIEW_TIME" value="21:44:00"/>
{CONF}
<BitmapFonts>{bitmap('pogoda_dzien', {})}{bitmap('pogoda_noc', NIGHT)}</BitmapFonts>
<Scene backgroundColor="#000000">
{group('dzien', '<PartImage x="0" y="0" width="450" height="450"><Image resource="tlo"/></PartImage>' + DATA, '', HIDE)}
{slot(1, (sx, sy, 114, 36), 'slot_sun', 'SUNRISE_SUNSET', 'SHORT_TEXT', [('SHORT_TEXT', sunin)])}
{slot(2, (141-ex0, 403-ey0, ew+2*ex0, 49), 'slot_event', 'NEXT_EVENT', 'LONG_TEXT', [('LONG_TEXT', event_long), ('SHORT_TEXT', event_short)])}
{SLOTS}
{group('noc', '<PartImage x="0" y="0" width="450" height="450"><Image resource="noc_skala"/></PartImage>' + clock('#b86f14') + ampm('#b86f14') + lamp(190), ' alpha="0"', '<Variant mode="AMBIENT" target="alpha" value="255"/>')}
</Scene>
</WatchFace>
'''
from lxml import etree

root = etree.fromstring(xml.encode(), etree.XMLParser(strip_cdata=False, remove_blank_text=True))
open(f'{RES}/raw/watchface.xml', 'wb').write(etree.tostring(root, pretty_print=True, xml_declaration=True, encoding='utf-8'))

# --- podgląd z tych samych danych ------------------------------------------
import base64
def im(n, x, y, w, a=0):
    d = base64.b64encode(open(f'{DR}/{n}.png', 'rb').read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{w}" href="data:image/png;base64,{d}" transform="rotate({a} {x+w/2} {y+w/2})"/>'
def im2(n, x, y, w, h):
    d = base64.b64encode(open(f'{DR}/{n}.png', 'rb').read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/png;base64,{d}"/>'
def pix(x, t, a='middle', y=92.5): return f'<text x="{x}" y="{y}" font-family="TarczaPiksel" font-size="30" fill="{AMBER}" text-anchor="{a}">{t}</text>'
def face(st=4215, hr=72, bat=82, temp='-3', sun='7:46', ev='14:00 DENTIST', wx='w_cloud', d='TUE', m='DEC', lab='x1000', note=False, pm=''):
    s = im('tlo', 0, 0, 450) + im(wx, 182, 372, 27) + im('slonce', 170, 34, 32)
    for k in ('sun', 'event'):
        x, y, w, h = WINS[k]; s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{WIN}"/>'
    s += pix(150, temp + ('°' if temp == '--' or int(temp) <= -10 else '°C'), 'end', 372.5) + pix(282, sun, 'end', 60.5) + seg(TIME, '21:44', Z_TIME, TCOL)
    s += pix(198, d, 'end') + pix(225, '29') + pix(252, m, 'start') + cabin(120, 297, lab, 17)
    for n, (x, y), a in (('wsk_kroki', STEP_HUB, 155+min(st,7000)*.0328571), ('wsk_turbo', HR_HUB, 197+(max(40,min(hr,180))-40)*.9), ('wsk_bateria', BAT_HUB, 45-bat*.9), ('wsk_temp', T_HUB, 135+(max(-20,min(int(temp) if temp != '--' else -20,40))+20)*1.5)):
        s += im(n, x-80, y-80, 160, a)
    s += seg(STEPS, str(st), Z_STEPS, AMBER, 'Zegary7') + pix(361, str(hr) if hr else '--', 'end', 325.5) + pix(361, str(bat) + ('%' if bat < 100 else ''), 'end', 372.5)
    s += im('aku_ok', *AK)
    if bat < 10: s += im('check_engine', *CE)
    if pm: s += f'<text x="373" y="211" font-family="TarczaPiksel" font-size="20" fill="{AMBER}" text-anchor="end">{pm}</text>'
    if note: s += im2('info_displ', *INFO)
    return s + f'<text x="226" y="424.3" font-family="TarczaPiksel" font-size="25" fill="{AMBER}" text-anchor="middle">{ev}</text>'
CLIP = '<defs><clipPath id="c"><circle cx="225" cy="225" r="225"/></clipPath></defs>'
clip = lambda s: f'{CLIP}<g clip-path="url(#c)">{s}</g>'
logo = lambda n: im2(LOGOS[n][1], *LOGOS[n][2])
png(clip(face() + logo(0)), 'preview', 450, 450)
aod = '<rect width="450" height="450"/>' + nb + seg(TIME, '21:44', Z_TIME, '#b86f14')
PLF = dict(ev='14:00 LEKARZ', d='WTO', m='GRU', lab='x1000')
def sheet(faces, name):
    s = ''.join(f'<g transform="translate({i*470} 0)">{clip(x)}</g>' for i, x in enumerate(faces))
    w = 470*len(faces)-20
    subprocess.run(['rsvg-convert', '-w', str(w*2 if len(faces) == 1 else w), '-o', f'{ROOT}/docs/{name}.png'], check=True, input=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 450">{s}</svg>'.encode())
sheet([face(**PLF)], 'podglad'); sheet([face(**{**PLF, 'temp': '31', 'wx': 'w_sun'})], 'podglad-upal'); sheet([face(), aod], 'podglad-en-noc'); sheet([aod], 'podglad-noc')
sheet([face(12873, 168, 100, '-12', '15:42', '9:30 ŁÓDŹ', 'w_snowflake', pm='PM'), face(0, 0, 4, '--', '7:46', 'BRAK')], 'skrajne')
def swapped():  # przykład: w polu pogody słońce, w polu słońca pogoda
    n, bx, cov, ic, wn, size, nd = SWAP[0]
    s = face(sun='-3', **PLF) + im2('pole_'+n, *bx) + icon('sunrise', *ic) + f'<text x="115" y="372.5" font-family="TarczaPikselWysoki" font-size="20" fill="{AMBER}" text-anchor="middle">7:46</text>'
    return s + '<rect x="169" y="32" width="36" height="37" fill="#050607"/>' + icon('cloud', 170, 34, 32)
sheet([swapped()], 'podglad-zmienione')
sheet([face(**{**PLF, 'bat': 8, 'note': True})], 'podglad-rezerwa')
sheet([face(note=True) + logo(i) for i in range(len(LOGOS))], 'logo')
