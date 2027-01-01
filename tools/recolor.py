#!/usr/bin/env python3
"""Make BlissNight (wallpaper colors) from the JuxTheme / Jux*Square themes. Originals stay."""
import gzip, re, shutil
import xml.dom.minidom as xml
from pathlib import Path

L = Path.home() / '.local/share'
NAME = 'BlissNight'
DEEP, VIEW, WIN, ALT, BTN, LINE = '#060d22', '#050b1e', '#08112a', '#0c1836', '#0e1b3a', '#14284f'
GREEN, TEAL, SEL, MINT = '#01c574', '#01b3a8', '#0a7a4a', '#c8ffe4'

# Jux color -> Bliss color, used in the scheme, the Plasma SVGs and the window frame
MAP = {
    '#1c1c23': VIEW, '#1c1f24': VIEW, '#151515': VIEW, '#0c0e15': VIEW, '#191d13': VIEW,
    '#202326': DEEP, '#202428': DEEP, '#232629': DEEP,
    '#25272f': WIN, '#252630': WIN, '#272c31': WIN, '#252525': WIN, '#31363b': WIN,
    '#26292e': WIN, '#383c4a': WIN, '#262b34': WIN,
    '#292c30': ALT, '#2a2c31': ALT, '#26272a': ALT, '#1b1c22': BTN, '#3a3f4a': BTN, '#2c3244': BTN,
    '#444a57': LINE, '#4d576f': LINE, '#4f4f4f': LINE,
    '#474f71': SEL, '#1e5774': SEL, '#52668e': SEL, '#3f527c': SEL,
    '#3daee9': GREEN, '#3daee6': GREEN, '#3e6fd9': GREEN, '#6084d2': GREEN, '#345db6': GREEN,
    '#1d99f3': GREEN, '#37a4f5': GREEN, '#43ace8': GREEN, '#1755d1': GREEN, '#1e92ff': GREEN,
    '#3498db': GREEN, '#3354a9': GREEN, '#0099e5': GREEN,
    '#6a97ff': TEAL, '#6191e8': TEAL, '#738cc2': TEAL, '#7890c5': TEAL, '#788dbe': TEAL,
    '#414975': TEAL, '#545f98': TEAL, '#6875b7': TEAL,
    '#93cee9': '#7fe3bb', '#c2d5ff': MINT, '#6a7889': '#3f6f86',
    '#888a9a': '#8a9bb9', '#a1a9b1': '#96aac3',
}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
dec = lambda h: ','.join(map(str, rgb(h)))

def recolor_svg(p, cmap=MAP):
    gz = p.suffix == '.svgz'
    t = (gzip.decompress(p.read_bytes()) if gz else p.read_bytes()).decode()
    t = re.sub(r'#[0-9a-fA-F]{6}\b', lambda m: cmap.get(m[0].lower(), m[0]), t)
    xml.parseString(t.encode())
    p.write_bytes(gzip.compress(t.encode()) if gz else t.encode())

def scheme(t):
    byrgb = {dec(k): v for k, v in MAP.items()}
    sec, out = '', []
    for line in t.splitlines():
        if line.startswith('['): sec = line
        k, eq, v = line.partition('=')
        if v in byrgb: v = dec(byrgb[v])
        if sec == '[Colors:Selection]':  # accent text is unreadable on green
            if k in ('ForegroundActive', 'ForegroundInactive', 'ForegroundLink', 'ForegroundVisited',
                     'ForegroundNeutral', 'ForegroundPositive'): v = dec(MINT)
            if k == 'ForegroundNegative': v = '255,214,214'
        if k in ('Name', 'ColorScheme'): v = NAME
        if k != 'ColorSchemeHash': out.append(k + eq + v)
    return '\n'.join(out) + '\n'

def lum(c):
    c = [x / 255 / 12.92 if x / 255 <= .03928 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]

def check(t):
    for s in re.split(r'\n(?=\[)', t):
        d = dict(re.findall(r'^(\w+)=(\d+,\d+,\d+)$', s, re.M))
        for fg in ('ForegroundNormal', 'ForegroundInactive', 'ForegroundLink'):
            if s.startswith('[Colors:'):
                a, b = sorted(lum(tuple(map(int, d[x].split(',')))) for x in (fg, 'BackgroundNormal'))
                assert (b + .05) / (a + .05) >= 4.5, (s.split('\n')[0], fg)

colors = scheme((L / 'color-schemes/JuxTheme.colors').read_text())
check(colors)
(L / f'color-schemes/{NAME}.colors').write_text(colors)
for src, sub in (('JuxPlasmaSquare', 'plasma/desktoptheme'), ('JuxDecoSquare', 'aurorae/themes')):
    dst = L / sub / NAME
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(L / sub / src, dst)
    # title buttons need a brighter blue to show on the dark title bar
    cmap = {**MAP, '#3a3f4a': '#1f5a9e'} if src == 'JuxDecoSquare' else MAP
    for p in [*dst.rglob('*.svg'), *dst.rglob('*.svgz')]: recolor_svg(p, cmap)
    for p in dst.glob('metadata.*'): p.write_text(p.read_text().replace(src, NAME))
    if (dst / 'colors').exists(): (dst / 'colors').write_text(colors)
    if (dst / f'{src}rc').exists(): (dst / f'{src}rc').rename(dst / f'{NAME}rc')

pal = ['#14284f', '#ff6b7a', GREEN, '#e8d774', '#4b8dff', '#c792ea', TEAL, '#dcebf0',
       '#4a6288', '#ff8f9a', '#4be3a0', '#f5e9a0', '#7fb0ff', '#dcb3f5', '#4fd9d0', '#ffffff']
(Path.home() / f'.config/ghostty/themes/{NAME}').write_text(
    ''.join(f'palette = {i}={c}\n' for i, c in enumerate(pal)) +
    f'background = {WIN}\nforeground = #dcebf0\ncursor-color = {GREEN}\ncursor-text = {VIEW}\n'
    f'selection-background = {SEL}\nselection-foreground = #ffffff\n')
print('ok')
