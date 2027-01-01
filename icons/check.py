"""Render every icon of a version, list unreadable, empty or off-color ones. Usage: check.py THEME_DIR #rrggbb"""
import colorsys, sys
from multiprocessing import Pool
from pathlib import Path
import cairo, gi
gi.require_version('Rsvg', '2.0'); from gi.repository import Rsvg
S = 32; root = Path(sys.argv[1]); acc = [int(sys.argv[2][i:i+2], 16) / 255 for i in (1, 3, 5)]; HUE = colorsys.rgb_to_hsv(*acc)[0]

def look(f):
    try:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); r = Rsvg.Rectangle(); r.width = r.height = S
        Rsvg.Handle.new_from_file(str(f)).render_document(cairo.Context(s), r)
    except Exception as x: return 'broken', str(f), str(x)[:50]
    d = bytes(s.get_data()); off = seen = 0
    for i in range(0, len(d), 4):
        b, g, r_, a = d[i:i+4]
        if a < 128: continue
        seen += 1; h, sat, v = colorsys.rgb_to_hsv(r_ / a, g / a, b / a) if max(r_, g, b) <= a else (0, 0, 1)
        off += sat < .5 or min(abs(h - HUE), 1 - abs(h - HUE)) > .05
    if not any(d): return 'empty', str(f), ''
    return ('off-color', str(f), f'{off}/{seen}') if off > 10 else None

if __name__ == '__main__':
    fs = [f for f in root.rglob('*.svg') if not f.is_symlink()]
    dead = [str(f) for f in root.rglob('*') if f.is_symlink() and not f.exists()]
    with Pool() as p: bad = [x for x in p.map(look, fs, 50) if x]
    print(f'{len(fs)} icons, {len(bad)} to look at, {len(dead)} dead links')
    for x in sorted(bad): print(*x)
