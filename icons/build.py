#!/usr/bin/env python3
"""Make one-color versions of the YAMIS icon theme, with the app icons it lacks added.
  build.py                   every color in COLORS
  build.py Name '#rrggbb'    one color of your own"""
import colorsys, os, re, shutil, sys
from pathlib import Path
from lxml import etree
from glyphs import GLYPHS, LINKS, svg

ICONS = Path.home() / '.local/share/icons'
SRC = ICONS / 'YAMIS'
SVG = '{http://www.w3.org/2000/svg}'
COLORS = {
    'BlissGreen': '#01c574', 'Mint': '#8ff0c0', 'Teal': '#01b3a8', 'Cyan': '#2fd3ee', 'Sky': '#6cb8ff', 'Blue': '#3d82f6',
    'Indigo': '#7c83ff', 'Purple': '#a874f8', 'Magenta': '#e05ce0', 'Pink': '#ff85b8', 'Red': '#f2545b', 'Orange': '#ff8c3b',
    'Amber': '#ffb52e', 'Yellow': '#f5dc4b', 'Lime': '#a5dc3c', 'Brown': '#b98a62', 'Gray': '#96a0b0', 'White': '#f4f6fa', 'Black': '#1b1f27',
}
HEX = re.compile(r'#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])')

def shade(m, accent):
    """A color drawn straight into an icon becomes the same brightness step of the accent."""
    h = m[0][1:]; h = h if len(h) == 6 else ''.join(c * 2 for c in h)
    light = colorsys.rgb_to_hls(*(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)))[1]
    return '#' + ''.join(f'{round(int(accent[i:i+2], 16) * (.3 + .7 * light)):02x}' for i in (1, 3, 5))

MIXED = {'preferences-system-windows-actions', 'preferences-web-browser-adblock'}  # themed, but with full-color KDE art inside

def recolor(raw, accent, flat=False):
    root = etree.fromstring(raw, etree.XMLParser(huge_tree=True, remove_comments=True))
    themed = b'ColorScheme' in raw and not flat
    for e in list(root.iter(etree.Element)):
        if not e.tag.startswith(SVG) or e.tag == SVG + 'metadata':  # editor leftovers
            e.getparent().remove(e); continue
        if e.tag == SVG + 'style' and e.text:
            e.text = re.sub(r'(\.ColorScheme-\w+\s*\{\s*color:\s*)#\w+', rf'\g<1>{accent}', e.text)
        for a in ('style', 'fill', 'stroke', 'stop-color', 'color'):
            v = e.get(a)
            if v: e.set(a, (v if themed else HEX.sub(lambda m: shade(m, accent), v)).replace('currentColor', accent))
    etree.cleanup_namespaces(root)
    return etree.tostring(root)

def build(name, accent):
    if not re.fullmatch(r'[\w-]+', name) or not re.fullmatch(r'#[0-9a-fA-F]{6}', accent): sys.exit("Use: build.py Name '#rrggbb'")
    out = ICONS / f'YAMIS-{name}'; tmp = ICONS / f'.YAMIS-{name}.new'
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(SRC, tmp, symlinks=True)
    for f in tmp.rglob('*.svg'):
        if not f.is_symlink(): f.write_bytes(recolor(f.read_bytes(), accent, f.stem in MIXED))
    apps = tmp / 'apps/scalable'
    for icon, d in GLYPHS.items(): (apps / f'{icon}.svg').write_bytes(recolor(svg(d).encode(), accent))
    for icon, to in LINKS.items():
        target = next((p for p in (tmp / to, apps / to) if p.with_name(p.name + '.svg').exists()), None) or sys.exit(f'no {to} for {icon}')
        link = apps / f'{icon}.svg'
        if not link.exists(): link.symlink_to(os.path.relpath(f'{target}.svg', apps))
    t = (tmp / 'index.theme').read_text()
    t = re.sub(r'(?m)^Name=.*', f'Name=YAMIS {name}', t, count=1)
    t = re.sub(r'(?m)^Comment=.*', f'Comment=YAMIS by dirn, in {accent}, with more app icons', t, count=1)
    (tmp / 'index.theme').write_text(t.replace('FollowsColorScheme=true', 'FollowsColorScheme=false'))  # else KDE paints over the color
    shutil.rmtree(out, ignore_errors=True); tmp.rename(out)
    print(out.name, accent, flush=True)

if __name__ == '__main__':
    if len(sys.argv) == 3: build(*sys.argv[1:])
    elif len(sys.argv) == 1:
        from multiprocessing import Pool
        with Pool() as p: p.starmap(build, COLORS.items())
    else: sys.exit(__doc__)
