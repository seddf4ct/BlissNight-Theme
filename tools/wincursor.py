"""Read Windows .cur / .ani files: load(path) -> [(ms, {size: (image, hot_x, hot_y)})]"""
import io, struct
from pathlib import Path
from PIL import Image

def cur(b):
    _, kind, n = struct.unpack_from('<3H', b)
    assert kind in (1, 2), 'not a cursor'
    out = {}
    for i in range(n):
        w, h, c, r, hx, hy, size, off = struct.unpack_from('<4B2H2I', b, 6 + 16 * i)
        # one-image .ico with real planes/bpp, so Pillow does the pixel decoding
        ico = struct.pack('<3H4B2H2I', 0, 1, 1, w, h, c, r, 1, 32, size, 22) + b[off:off + size]
        im = Image.open(io.BytesIO(ico)).convert('RGBA')
        assert im.size == (w or 256, h or 256) and hx < im.width and hy < im.height
        out[im.width] = (im, hx, hy)
    return out

def chunks(b, pos, end):
    while pos + 8 <= end:
        tag, n = struct.unpack_from('<4sI', b, pos)
        yield tag, b[pos + 8:pos + 8 + n]
        pos += 8 + n + (n & 1)

def load(path):
    b = Path(path).read_bytes()
    if b[:4] != b'RIFF': return [(0, cur(b))]
    frames, rate, seq = [], None, None
    for tag, d in chunks(b, 12, len(b)):
        if tag == b'anih': _, nframes, steps, *_, jif, _ = struct.unpack_from('<9I', d)
        elif tag == b'rate': rate = struct.unpack(f'<{len(d) // 4}I', d)
        elif tag == b'seq ': seq = struct.unpack(f'<{len(d) // 4}I', d)
        elif tag == b'LIST' and d[:4] == b'fram': frames = [cur(x) for t, x in chunks(d, 4, len(d)) if t == b'icon']
    assert len(frames) == nframes
    seq, rate = seq or range(steps), rate or [jif] * steps
    return [(round(r * 1000 / 60), frames[s]) for s, r in zip(seq, rate)]  # 1 jiffy = 1/60 s
