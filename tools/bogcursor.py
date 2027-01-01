#!/usr/bin/env python3
"""Build the KDE cursor theme "Bogs-cursor" from the unpacked Windows pack. Usage: bogcursor.py PACK_DIR"""
import shutil, struct, subprocess, sys, tempfile
from pathlib import Path
from wincursor import load

SRC, BREEZE = Path(sys.argv[1]), Path('/usr/share/icons/breeze_cursors/cursors')
DST = Path.home() / '.icons/Bogs-cursor'
# pack file -> cursor names; anything not listed (text beam, copy, zoom...) comes from Breeze
ROLES = {
    'Arrow.cur': 'default left_ptr',
    'Help.cur': 'help',
    'Working in bg.ani': 'progress',
    'Busy.ani': 'wait',
    'Cross.cur': 'crosshair fleur all-scroll dnd-move',
    'Forbidden.cur': 'not-allowed no-drop dnd-no-drop',
    'Ver.cur': 'size_ver top_side bottom_side row-resize size-ver',
    'Hor.cur': 'size_hor left_side right_side col-resize size-hor',
    'Diag 1.cur': 'size_fdiag top_left_corner bottom_right_corner size-fdiag',
    'Diag 2.cur': 'size_bdiag top_right_corner bottom_left_corner size-bdiag',
    'Hand.cur': 'pointer openhand',
    'Pen.cur': 'pencil draft',
    'Alt.cur': 'up-arrow center_ptr',
}
PURPLE, GREEN = (102, 51, 153), (1, 197, 116)  # pack ring color -> BlissNight accent

def greener(im):
    im = im.copy()
    def px(p):
        # edge pixels are purple mixed with black/white: swap only the purple share
        a = max(0, p[2] - p[1]) / (PURPLE[2] - PURPLE[1])
        return (*(min(255, max(0, round(c + a * (g - q)))) for c, q, g in zip(p, PURPLE, GREEN)), p[3])
    im.putdata([px(p) for p in im.getdata()])
    return im

shutil.rmtree(DST, ignore_errors=True)
out = DST / 'cursors'
out.mkdir(parents=True)
owner = {}
for file, names in ROLES.items():
    first, *rest = names.split()
    frames = load(SRC / file)
    if file == 'Hand.cur':  # pack bug: the 128 px click point is in the palm, not on the fingertip
        im, _, _ = frames[0][1][128]
        frames[0][1][128] = (im, 57, 22)
    if file.endswith('.ani'):  # only the two spinners have purple
        frames = [(ms, {s: (greener(im), x, y) for s, (im, x, y) in fr.items()}) for ms, fr in frames]
    with tempfile.TemporaryDirectory() as tmp:
        cfg = []
        for size in sorted(frames[0][1]):
            for i, (ms, sizes) in enumerate(frames):
                im, x, y = sizes[size]
                im.save(f'{tmp}/{size}_{i}.png')
                cfg.append(f'{size} {x} {y} {size}_{i}.png' + (f' {ms}' if ms else ''))
        subprocess.run(['xcursorgen', '-p', tmp, '-', out / first], input='\n'.join(cfg) + '\n', text=True, check=True)
    b = (out / first).read_bytes()
    assert b[:4] == b'Xcur' and struct.unpack_from('<I', b, 12)[0] == len(cfg), file
    owner[first] = first
    for n in rest:
        (out / n).symlink_to(first)
        owner[n] = first
# reuse Breeze's alias list, so old X11 names and hashes hit the pack's cursors too
for a in BREEZE.iterdir():
    if a.is_symlink() and a.name not in owner and a.resolve().name in owner:
        (out / a.name).symlink_to(owner[a.resolve().name])
(DST / 'index.theme').write_text("[Icon Theme]\nName=Bog's cursor\nComment=Converted from the Windows cursor pack\nInherits=breeze_cursors\n")
print(len(list(out.iterdir())), 'names;', 'broken:', [p.name for p in out.iterdir() if not p.exists()])
