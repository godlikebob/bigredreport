"""Artwork named Big Red Racing.

The logo is the 1995 one, from the title screen in your copy of the game (ALWAYS.WAP, BRS2.RAW: 320x200,
smoothed here to print large); the painting behind it is the same cover art, from the game's title.jpg.
"""
import struct
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONTS = ('C:/Windows/Fonts/FRAHV.TTF', 'C:/Windows/Fonts/ariblk.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
PAINTING = (408, 243, 968, 662)   # in title.jpg


def lzss(src, size, pb):
    n = 1 << (8 + pb)
    buf, out, r, i = bytearray(n), bytearray(), 1, 0
    while len(out) < size and i < len(src):
        flags = src[i]; i += 1
        for bit in range(8):
            if len(out) >= size or i >= len(src):
                break
            if flags >> bit & 1:
                run = [src[i]]; i += 1
                for c in run:
                    out.append(c); buf[r] = c; r = (r + 1) % n
            else:
                a, b = src[i], src[i + 1] if i + 1 < len(src) else 0; i += 2
                pos = a | (b & ((1 << pb) - 1)) << 8
                for k in range((b >> pb) + 2):
                    c = buf[(pos + k) % n]; out.append(c); buf[r] = c; r = (r + 1) % n
    return bytes(out[:size])


def member(archive, name):
    d, p = Path(archive).read_bytes(), 0
    while p < len(d):
        z = d.index(0, p)
        csize, usize = struct.unpack_from('<II', d, z + 1)
        method, blob = d[z + 9], d[z + 10:z + 10 + csize]
        if d[p:z].decode('latin-1').upper() == name:
            if method < 2:
                raise ValueError('unexpected packing')
            return lzss(blob, usize, 6 - method)
        p = z + 10 + csize
    raise KeyError(name)


def logo(archive, width):
    """The BIG RED RACING lettering of the title screen, as an RGBA picture."""
    raw = member(archive, 'BRS2.RAW')
    im = Image.frombytes('P', (320, 200), raw[768:64768])
    im.putpalette([min(255, (x & 63) * 255 // 63) for x in raw[:768]])
    im = im.convert('RGB').crop((0, 0, 190, 106))
    px, w, h = im.load(), im.width, im.height
    red = {(x, y) for y in range(h) for x in range(w) if 140 < px[x, y][0] < 200 and max(px[x, y][1:]) < 12}
    # letters only: the jeep has a few reds of its own
    keep, left = set(), set(red)
    while left:
        todo, part = [left.pop()], set()
        while todo:
            q = todo.pop(); part.add(q)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (q[0] + dx, q[1] + dy)
                    if n in left:
                        left.remove(n); todo.append(n)
        if len(part) > 60:
            keep |= part
    m = Image.new('L', (w + 12, h + 12))
    for x, y in keep:
        m.putpixel((x + 6, y + 6), 255)
    k = 16
    big = m.resize((m.width * k, round(m.height * k * 1.2)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * 0.62))
    face = big.point(lambda v: 255 if v > 122 else 0)
    edge = face.filter(ImageFilter.GaussianBlur(k * 0.7)).point(lambda v: 255 if v > 8 else 0)
    out = Image.new('RGBA', face.size)
    out.paste((255, 214, 40, 255), (0, 0), edge)
    out.paste((190, 6, 6, 255), (0, 0), face)
    out = out.crop(out.getbbox())
    return out.resize((width, round(out.height * width / out.width)), Image.LANCZOS)


def icon(title, archive, size=512):
    k = 3
    art = cover(title).crop(PAINTING)
    side = art.height
    x = 486 - PAINTING[0]
    im = art.crop((x, 0, x + side, side)).resize((size * k, size * k), Image.LANCZOS).convert('RGBA')
    lg = logo(archive, round(size * k * 0.66))
    at = (round(size * k * 0.025), round(size * k * 0.03))
    shadow = Image.new('RGBA', im.size)
    shadow.paste((0, 0, 0, 150), (at[0] + 10, at[1] + 12), lg.getchannel('A'))
    im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(9)))
    im.alpha_composite(lg, at)
    return im.convert('RGB').resize((size, size), Image.LANCZOS)


def cover(title):
    """title.jpg with 'racing' where the port's name has 'report'."""
    im = Image.open(title).convert('RGB')
    top = im.crop((380, 78, 1000, 243))
    r, g, b = top.split()
    red = ImageChops.subtract(r, ImageChops.lighter(g, b)).point(lambda v: 255 if v > 26 else 0).filter(ImageFilter.MaxFilter(7))
    keep = red.copy()
    ImageDraw.Draw(keep).rectangle((330, 136 - 78 + 0, 620, 165), fill=255)   # the TM mark and the letters' dark edges
    ImageDraw.Draw(keep).rectangle((0, 146 - 78, 620, 165), fill=255)
    top.paste((255, 255, 255), (0, 0), keep)
    im.paste(top, (380, 78))
    x0, x1 = 596, 655   # the p went a little into the painting
    im.paste((255, 255, 255), (x0, 238, x1, 242))
    im.paste(im.crop((x0, 251, x1, 260)), (x0, 242))
    font = next(f for f in FONTS if Path(f).exists())
    k = 4
    t = Image.new('L', (900 * k, 260 * k))
    ImageDraw.Draw(t).text((40, 0), 'racing', font=ImageFont.truetype(font, 150 * k), fill=255)
    t = t.crop(t.getbbox())
    t = t.resize((528, 122), Image.LANCZOS)
    name = Image.open(title).convert('RGB').crop((380, 78, 1000, 146))   # 'Big Red' stays in front
    im.paste((226, 6, 10), (424, 119), t)
    rr, gg, bb = name.split()
    dark = ImageChops.lighter(rr, ImageChops.lighter(gg, bb)).point(lambda v: 255 if v < 150 else 0)
    notred = ImageChops.subtract(rr, gg).point(lambda v: 0 if v > 26 else 255)
    im.paste(name, (380, 78), ImageChops.multiply(dark, notred).filter(ImageFilter.GaussianBlur(0.6)))
    return im
