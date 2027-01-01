#!/usr/bin/env python3
"""Build the BlissNight Kvantum app style from KvArcDark: wallpaper colors, square, see-through + blur."""
import re
from pathlib import Path
from lxml import etree
from squarify import squarify_d

OPACITY_CUT = 30  # percent see-through of window backgrounds (0-90); 30 matches 0.7 in the other apps
VIEW, WIN, ALT, BTN, LINE, EDGE = '#050b1e', '#08112a', '#0c1836', '#0e1b3a', '#14284f', '#1c3566'
GREEN, SEL, TEXT, DIM = '#01c574', '#0a7a4a', '#e3e3e3', '#8a9bb9'
SRC = Path('/usr/share/Kvantum/KvArcDark')
DST = Path.home() / '.config/Kvantum/BlissNight'
DST.mkdir(parents=True, exist_ok=True)

MAP = {'#383c4a': WIN, '#404552': BTN, '#414654': BTN, '#3c404e': ALT, '#3c434f': ALT, '#343844': VIEW,
       '#2d303b': VIEW, '#22252e': VIEW, '#111217': VIEW, '#313131': LINE, '#191919': VIEW,
       '#444a58': LINE, '#474d5d': LINE, '#4d5367': EDGE, '#505666': EDGE, '#5f677f': '#27457d', '#92959d': DIM,
       '#2f343f': ALT, '#2b2e39': ALT, '#262933': VIEW, '#2d323d': ALT, '#31353f': BTN, '#323542': BTN,
       '#363c48': BTN, '#22242e': VIEW, '#222224': VIEW, '#474d5b': LINE, '#5a616e': EDGE, '#acb1bc': DIM}
BLUE = {'#5294e2', '#5796e8', '#009dff', '#0582ff', '#3176bf', '#4693e6', '#58acff'}
SQUARE = re.compile(r'^(button|tbutton|common|lineedit|combo|tab|tabframe|tabBarFrame|itemview|menuitem|menu|menubaritem'
                    r'|tooltip|progress|progress-pattern|dock|scrollbarslider|header|focus|slider)-')
FILLED = re.compile(r'^(button|tbutton|combo|itemview|menuitem|menubaritem|tab|header)-')  # white text sits on these

NAMED = re.compile(r'^[a-zA-Z]+(-[a-zA-Z]+)+$')

def owner(el):
    if el.tag.endswith('}g') and not NAMED.match(el.get('id') or ''):  # unnamed group: colors its named children
        el = next((c for c in el.iter(etree.Element) if NAMED.match(c.get('id') or '')), el)
    while el is not None:
        i = el.get('id') or ''
        if NAMED.match(i): return i
        el = el.getparent()
    return ''

tree = etree.parse(str(SRC / 'KvArcDark.svg'))
n = 0
for el in tree.iter(etree.Element):
    own = owner(el)
    def sub(m):
        h = m[0].lower()
        return (SEL if FILLED.match(own) else GREEN) if h in BLUE else MAP.get(h, m[0])
    for a in ('style', 'fill', 'stroke'):
        if el.get(a): el.set(a, re.sub(r'#[0-9a-fA-F]{6}\b', sub, el.get(a)))
    if (el.get('id') or '').startswith('menubar-'): el.set('fill-opacity', '0')  # same tint as the rest of the window
    if SQUARE.match(own):
        if el.get('d'):
            d, k = squarify_d(el.get('d')); el.set('d', d); n += k
        for a in ('rx', 'ry'): el.attrib.pop(a, None)
tree.write(str(DST / 'BlissNight.svg'), encoding='utf-8', xml_declaration=True)

c = (SRC / 'KvArcDark.kvconfig').read_text()
def put(section, key, val):
    global c
    head, body = re.search(rf'(\[{re.escape(section)}\]\n)(.*?)(?=\n\[|\Z)', c, re.S).groups()
    new, k = re.subn(rf'(?m)^{re.escape(key)}=.*$', f'{key}={val}', body)
    c = c.replace(head + body, head + (new if k else f'{key}={val}\n{body}'))
c = re.sub(r'(?m)^frame\.expansion=.*$', 'frame.expansion=0', c)  # expansion is what makes pill shapes
c = re.sub(r'#ffffffc8|#000000b4', TEXT, c)
c = re.sub(r'#5796e8', GREEN, c)
for k, v in dict(author='BlissNight, from KvArcDark by Tsu Jan', comment='Matches the wallpaper',
                 translucent_windows='true', blurring='true', popup_blurring='true',
                 reduce_window_opacity=OPACITY_CUT, reduce_menu_opacity=15).items(): put('%General', k, v)
for k, v in {'window.color': WIN, 'base.color': VIEW, 'alt.base.color': ALT, 'button.color': BTN, 'light.color': EDGE,
             'mid.light.color': LINE, 'mid.color': VIEW, 'highlight.color': SEL, 'inactive.highlight.color': SEL,
             'text.color': TEXT, 'disabled.text.color': '#ffffff73', 'link.color': GREEN,
             'link.visited.color': '#9aa0d0'}.items(): put('GeneralColors', k, v)
put('Hacks', 'transparent_dolphin_view', 'true')
put('Hacks', 'blur_translucent', 'true')
(DST / 'BlissNight.kvconfig').write_text(c)
(DST.parent / 'kvantum.kvconfig').write_text('[General]\ntheme=BlissNight\n')
left = {h.lower() for h in re.findall(r'#[0-9a-fA-F]{6}\b', (DST / 'BlissNight.svg').read_text())}
print(n, 'corners;', 'blue left:', left & BLUE, 'other:', sorted(left)[:60])
