#!/usr/bin/env python3
"""Turn rounded corners in SVG theme files into square ones.

Rewrites path data so that corner-shaped arcs and cubic curves become two
straight lines meeting at the corner, and sets rx/ry on <rect> to 0.
Full circles and other non-corner curves are left alone.

Usage: squarify.py FILE.svg|FILE.svgz [...]   (edits files in place)
"""
import gzip, math, re, sys

TOK = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')
NARGS = dict(M=2, L=2, H=1, V=1, C=6, S=4, Q=4, T=2, A=7, Z=0)


def parse(d):
    toks = TOK.findall(d)
    out, i, cmd = [], 0, None
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in 'Zz':
                out.append((cmd, [])); continue
        n = NARGS[cmd.upper()]
        if i + n > len(toks): break
        args = [float(x) for x in toks[i:i + n]]; i += n
        out.append((cmd, args))
        if cmd == 'M': cmd = 'L'
        elif cmd == 'm': cmd = 'l'
    return out


def to_abs(segs):
    """Absolute M/L/C/Q/A/Z segments with explicit start points."""
    res, cx, cy, sx, sy = [], 0.0, 0.0, 0.0, 0.0
    lastc = None
    for cmd, a in segs:
        U, rel = cmd.upper(), cmd.islower()
        ox, oy = (cx, cy) if rel else (0.0, 0.0)
        if U == 'M':
            cx, cy = a[0] + ox, a[1] + oy; sx, sy = cx, cy
            res.append(('M', [cx, cy])); lastc = None
        elif U == 'L':
            cx, cy = a[0] + ox, a[1] + oy; res.append(('L', [cx, cy])); lastc = None
        elif U == 'H':
            cx = a[0] + (cx if rel else 0); res.append(('L', [cx, cy])); lastc = None
        elif U == 'V':
            cy = a[0] + (cy if rel else 0); res.append(('L', [cx, cy])); lastc = None
        elif U in 'CS':
            if U == 'C':
                x1, y1 = a[0] + ox, a[1] + oy; rest = a[2:]
            else:
                x1, y1 = (2 * cx - lastc[0], 2 * cy - lastc[1]) if lastc else (cx, cy)
                rest = a
            x2, y2, x, y = rest[0] + ox, rest[1] + oy, rest[2] + ox, rest[3] + oy
            res.append(('C', [cx, cy, x1, y1, x2, y2, x, y])); cx, cy = x, y; lastc = (x2, y2)
        elif U in 'QT':
            if U == 'Q':
                x1, y1, x, y = a[0] + ox, a[1] + oy, a[2] + ox, a[3] + oy
            else:
                x1, y1 = (2 * cx - lastc[0], 2 * cy - lastc[1]) if lastc else (cx, cy)
                x, y = a[0] + ox, a[1] + oy
            res.append(('Q', [cx, cy, x1, y1, x, y])); cx, cy = x, y; lastc = (x1, y1)
        elif U == 'A':
            x, y = a[5] + ox, a[6] + oy
            res.append(('A', [cx, cy] + a[:5] + [x, y])); cx, cy = x, y; lastc = None
        elif U == 'Z':
            res.append(('Z', [])); cx, cy = sx, sy; lastc = None
    return res


def isect(p, d1, q, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9: return None
    t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den
    return (p[0] + t * d1[0], p[1] + t * d1[1])


def in_box(c, p0, p1, tol=0.05):
    span = max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]), 1e-9)
    t = tol * span + 1e-6
    return (min(p0[0], p1[0]) - t <= c[0] <= max(p0[0], p1[0]) + t and
            min(p0[1], p1[1]) - t <= c[1] <= max(p0[1], p1[1]) + t)


def corner_of(seg):
    """Corner point replacing a rounded-corner curve, or None to keep it."""
    k, a = seg
    if k == 'A':
        x0, y0, rx, ry, rot, large, sweep, x, y = a
        dx, dy = x - x0, y - y0
        if large or abs(dx) < 1e-6 or abs(dy) < 1e-6: return None
        # quarter-ish arc: radii close to the offsets
        if rx < 0.5 * min(abs(dx), abs(dy)) or rx > 1.6 * max(abs(dx), abs(dy)): return None
        right = (-dy, dx) if sweep else (dy, -dx)
        A, B = (x0 + dx, y0), (x0, y0 + dy)
        mid = (x0 + dx / 2, y0 + dy / 2)
        a_center = (A[0] - mid[0]) * right[0] + (A[1] - mid[1]) * right[1] > 0
        return B if a_center else A
    if k in 'CQ':
        if k == 'C':
            x0, y0, x1, y1, x2, y2, x, y = a
        else:
            x0, y0, x1, y1, x, y = a; x2, y2 = x1, y1
        d1 = (x1 - x0, y1 - y0); d2 = (x2 - x, y2 - y)
        if d1 == (0, 0): d1 = (x2 - x0, y2 - y0)
        if d2 == (0, 0): d2 = (x1 - x, y1 - y)
        c = isect((x0, y0), d1, (x, y), d2)
        if c is None or not in_box(c, (x0, y0), (x, y)): return None
        # must be roughly perpendicular tangents (a corner, not an S-curve)
        n1, n2 = math.hypot(*d1), math.hypot(*d2)
        if n1 == 0 or n2 == 0 or abs((d1[0] * d2[0] + d1[1] * d2[1]) / (n1 * n2)) > 0.35: return None
        return c
    return None


def fmt(v):
    s = f'{v:.4f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def squarify_d(d):
    segs = to_abs(parse(d))
    out, changed = [], 0
    for k, a in segs:
        c = corner_of((k, a)) if k in 'ACQ' else None
        if c is not None:
            out.append(f'L {fmt(c[0])},{fmt(c[1])} L {fmt(a[-2])},{fmt(a[-1])}'); changed += 1
        elif k in 'ML':
            out.append(f'{k} {fmt(a[0])},{fmt(a[1])}')
        elif k == 'C':
            out.append('C ' + ' '.join(f'{fmt(a[i])},{fmt(a[i+1])}' for i in (2, 4, 6)))
        elif k == 'Q':
            out.append('Q ' + ' '.join(f'{fmt(a[i])},{fmt(a[i+1])}' for i in (2, 4)))
        elif k == 'A':
            out.append('A ' + ' '.join(fmt(v) for v in a[2:4]) + f' {fmt(a[4])} {int(a[5])} {int(a[6])} {fmt(a[7])},{fmt(a[8])}')
        else:
            out.append('Z')
    return (' '.join(out), changed) if changed else (d, 0)


PATH_D = re.compile(r'(<path\b[^>]*?\s)d="([^"]*)"', re.S)


def squarify_svg(text):
    total = 0

    def fix_path(m):
        nonlocal total
        tag = m.group(0)
        if 'sodipodi:type="arc"' in tag or 'sodipodi:type="star"' in tag: return tag
        new, n = squarify_d(m.group(2)); total += n
        return f'{m.group(1)}d="{new}"'

    text = PATH_D.sub(fix_path, text)
    # inkscape path effects would regenerate d from original-d on edit; drop them
    text = re.sub(r'\s(?:inkscape:original-d|inkscape:path-effect)="[^"]*"', '', text)
    text, n = re.subn(r'(<rect\b[^>]*?\s)(r[xy])="[^"]*"', r'\1\2="0"', text)
    while n:  # rect may carry both rx and ry
        text, n2 = re.subn(r'(<rect\b[^>]*?\s)(r[xy])="(?!0")[^"]*"', r'\1\2="0"', text); n = n2
    text = re.sub(r'(<rect\b[^>]*style="[^"]*?)r[xy]:[^;"]*;?', r'\1', text)
    return text, total


for fn in sys.argv[1:]:
    gz = fn.endswith('.svgz')
    raw = gzip.open(fn).read() if gz else open(fn, 'rb').read()
    new, n = squarify_svg(raw.decode('utf-8'))
    data = new.encode('utf-8')
    if gz:
        with gzip.open(fn, 'wb') as f: f.write(data)
    else:
        open(fn, 'wb').write(data)
    print(f'{fn}: {n} corners squared')
