"""Sprawdza zasoby, czcionki i zakresy wskazówek."""
import os, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
R = os.path.join(os.path.dirname(__file__), '../watchface/src/main/res')
x = open(f'{R}/raw/watchface.xml', encoding='utf-8').read()
for r in set(re.findall(r'resource="([^"\[]+)"', x)): assert os.path.exists(f'{R}/drawable-nodpi/{r}.png'), r
for r in set(re.findall(r'<Font family="([^"]+)"', x)): assert os.path.exists(f'{R}/font/{r}.ttf'), r
strings = open(f'{R}/values/strings.xml').read()
for r in re.findall(r'displayName="([^"]+)"', x): assert f'name="{r}"' in strings, r
sg = TTFont(f'{R}/font/segmenty.ttf').getBestCmap()
assert all(ord(c) in sg for c in '0123456789:- ')
assert all(ord(c) in TTFont(f'{R}/font/zegary7.ttf').getBestCmap() for c in '0123456789')
px = TTFont(f'{R}/font/piksel.ttf').getBestCmap()
for c in 'aąbcćdeęfghijklłmnńoópqrsśtuvwxyzźżAĄBCĆDEĘFGHIJKLŁMNŃOÓPQRSŚTUVWXYZŹŻ0123456789 :.,-–!?()/…äöüé': assert ord(c) in px, c
clamp = lambda v, a, b: max(a, min(v, b))
ev = lambda e, **k: eval(re.sub(r'\[(\w+)\]', r'\1', e), {'clamp': clamp}, k)
kf, kc, kroki, turbo, bat = re.findall(r'target="angle" value="([^"]+)"', x)
for e, a, b in ((kc, -20, 40), (kf, -4, 104)):
    e = e.replace('WEATHER.', '')
    assert abs(ev(e, TEMPERATURE=a-9)-135) < .1 and abs(ev(e, TEMPERATURE=b+9)-225) < .1
near = lambda a, b: abs(a-b) < .1
assert near(ev(kroki, STEP_COUNT=0), 155) and near(ev(kroki, STEP_COUNT=7000), 385) and near(ev(kroki, STEP_COUNT=25000), 385)
assert near(ev(turbo, HEART_RATE=0), 197) and near(ev(turbo, HEART_RATE=180), 323) and near(ev(turbo, HEART_RATE=220), 323)
assert near(ev(bat, BATTERY_PERCENT=0), 45) and near(ev(bat, BATTERY_PERCENT=100), -45)
assert x.count('<ComplicationSlot ') == 4 and x.count('isCustomizable="TRUE"') == 3
import xml.etree.ElementTree as ET
keys = [{e.get('name'): e.text for e in ET.parse(f'{R}/{d}/strings.xml').getroot()} for d in ('values', 'values-pl')]
assert keys[0].keys() == keys[1].keys()
for k in keys[0]:
    if k.startswith(('day_', 'month_', 'label', 'no_')): assert f'>{k}</Font>' in x or f'[{k}]' in x, k
for t in keys:
    assert all(len(v) <= 3 for k, v in t.items() if k.startswith(('day_', 'month_')))
print('OK')
