#!/usr/bin/env python3
"""A legendary breakfast from a single egg, drawn one pixel at a time.

Entry for the make.fun bounty
``u-mfnakmal-one-egg-one-legendary-breakfast-92906f22``.

The brief asks for a picture, not a paragraph: one program that writes
exactly one image to ``/output/entry.png`` -- a photograph-style plate
built from a single egg plus whatever the kitchen already holds. A
judging model then compares plates pairwise on appetite appeal, clever
use of the one egg, the idea behind the plate, and the craft of both
the plating and the shot.

What this script paints, with nothing but the Python standard library
(``zlib`` does the PNG encoding): a sunny-side-up egg with a glossy
yolk, buttered sourdough triangles, two bacon strips, a fan of avocado
and tomato halves on a white plate, steam curling up, and the name of
the dish lettered underneath in a tiny built-in 5x7 bitmap font. There
is no network access, no file read at run time, and no font on disk.

Where the picture lands: ``$MAKEFUN_OUTPUT_DIR/entry.png`` (falling
back to ``/output/entry.png``). Before the script reports success it
re-reads the file it just wrote and applies the RULES.txt gate: the
file must be a complete PNG, no bigger than 1 MiB, and no larger than
1024 by 1024 pixels. Anything failing that gate makes the script exit
with status 1 and no claim of success.
"""

import math
import os
import struct
import sys
import zlib

SIDE = 1024
OUTPUT_FILENAME = "entry.png"
SIZE_LIMIT = 1_048_576  # one mebibyte, the RULES.txt ceiling
PLATE_CX = 512
PLATE_CY = 540
EGG_CX = 560
EGG_CY = 560
YOLK_CX = 578
YOLK_CY = 566

# ------------------------------------------------------------- colours
# Warm linen backdrop, white plate, golden yolk: the whole plate is
# built from this one table of RGB triples.
LINEN_TOP = (249, 239, 219)
LINEN_BOTTOM = (236, 217, 172)
PLATE_WHITE = (251, 250, 244)
PLATE_CENTRE = (255, 253, 246)
PLATE_EDGE = (216, 210, 192)
SOFT_SHADOW = (90, 60, 30)
WHITE = (255, 254, 248)
WHITE_RIM = (243, 234, 210)
YOLK_MIDDLE = (247, 183, 51)
YOLK_RIM = (226, 122, 10)
TOAST_CRUMB = (242, 192, 120)
TOAST_CRUST = (168, 100, 31)
MELTED_BUTTER = (250, 220, 130)
BACON_MEAT = (158, 59, 38)
BACON_FAT = (229, 154, 114)
AVOCADO_DARK = (125, 160, 92)
AVOCADO_PALE = (168, 191, 122)
TOMATO_SKIN = (217, 79, 48)
TOMATO_FLESH = (232, 112, 79)
LEAF_GREEN = (77, 122, 58)
CAPTION_INK = (91, 58, 28)
STEAM_WHITE = (255, 255, 255)

# ------------------------------------------------------------- 5x7 type
# One glyph per key: seven rows, five cells each, '#' for ink.
GLYPHS = {
    'A': (' ### ', '#   #', '#   #', '#####', '#   #', '#   #', '#   #'),
    'B': ('#### ', '#   #', '#   #', '#### ', '#   #', '#   #', '#### '),
    'C': (' ####', '#    ', '#    ', '#    ', '#    ', '#    ', ' ####'),
    'D': ('#### ', '#   #', '#   #', '#   #', '#   #', '#   #', '#### '),
    'E': ('#####', '#    ', '#    ', '#### ', '#    ', '#    ', '#####'),
    'F': ('#####', '#    ', '#    ', '#### ', '#    ', '#    ', '#    '),
    'G': (' ####', '#    ', '#    ', '# ###', '#   #', '#   #', ' ### '),
    'H': ('#   #', '#   #', '#   #', '#####', '#   #', '#   #', '#   #'),
    'I': ('#####', '  #  ', '  #  ', '  #  ', '  #  ', '  #  ', '#####'),
    'J': ('  ###', '   # ', '   # ', '   # ', '   # ', '#  # ', ' ##  '),
    'K': ('#   #', '#  # ', '# #  ', '##   ', '# #  ', '#  # ', '#   #'),
    'L': ('#    ', '#    ', '#    ', '#    ', '#    ', '#    ', '#####'),
    'M': ('#   #', '## ##', '# # #', '# # #', '#   #', '#   #', '#   #'),
    'N': ('#   #', '##  #', '##  #', '# # #', '#  ##', '#  ##', '#   #'),
    'O': (' ### ', '#   #', '#   #', '#   #', '#   #', '#   #', ' ### '),
    'P': ('#### ', '#   #', '#   #', '#### ', '#    ', '#    ', '#    '),
    'Q': (' ### ', '#   #', '#   #', '#   #', '# # #', '#  # ', ' ## #'),
    'R': ('#### ', '#   #', '#   #', '#### ', '# #  ', '#  # ', '#   #'),
    'S': (' ####', '#    ', '#    ', ' ### ', '    #', '    #', '#### '),
    'T': ('#####', '  #  ', '  #  ', '  #  ', '  #  ', '  #  ', '  #  '),
    'U': ('#   #', '#   #', '#   #', '#   #', '#   #', '#   #', ' ### '),
    'V': ('#   #', '#   #', '#   #', '#   #', '#   #', ' # # ', '  #  '),
    'W': ('#   #', '#   #', '#   #', '# # #', '# # #', '## ##', '#   #'),
    'X': ('#   #', '#   #', ' # # ', '  #  ', ' # # ', '#   #', '#   #'),
    'Y': ('#   #', '#   #', ' # # ', '  #  ', '  #  ', '  #  ', '  #  '),
    'Z': ('#####', '    #', '   # ', '  #  ', ' #   ', '#    ', '#####'),
    '0': (' ### ', '#  ##', '# # #', '##  #', '#   #', '#   #', ' ### '),
    '1': ('  #  ', ' ##  ', '  #  ', '  #  ', '  #  ', '  #  ', ' ### '),
    '2': (' ### ', '#   #', '    #', '   # ', '  #  ', ' #   ', '#####'),
    '3': ('#### ', '    #', '    #', ' ### ', '    #', '    #', '#### '),
    '4': ('   # ', '  ## ', ' # # ', '#  # ', '#####', '   # ', '   # '),
    '5': ('#####', '#    ', '#### ', '    #', '    #', '#   #', ' ### '),
    '6': (' ### ', '#    ', '#    ', '#### ', '#   #', '#   #', ' ### '),
    '7': ('#####', '    #', '   # ', '   # ', '  #  ', '  #  ', '  #  '),
    '8': (' ### ', '#   #', '#   #', ' ### ', '#   #', '#   #', ' ### '),
    '9': (' ### ', '#   #', '#   #', ' ####', '    #', '    #', ' ### '),
    ',': ('     ', '     ', '     ', '     ', ' ##  ', ' ##  ', ' #   '),
    '.': ('     ', '     ', '     ', '     ', '     ', ' ##  ', ' ##  '),
    '-': ('     ', '     ', '     ', ' ### ', '     ', '     ', '     '),
    "'": ('  #  ', '  #  ', ' #   ', '     ', '     ', '     ', '     '),
    ':': ('     ', ' ##  ', ' ##  ', '     ', ' ##  ', ' ##  ', '     '),
    '!': ('  #  ', '  #  ', '  #  ', '  #  ', '  #  ', '     ', '  #  '),
    '·': ('     ', '     ', ' ##  ', ' ##  ', '     ', '     ', '     '),
    ' ': ('     ', '     ', '     ', '     ', '     ', '     ', '     '),
}


def measure_text(message, scale):
    """Pixel width of a caption line at the given glyph scale."""
    return len(message) * 6 * scale - scale


# ------------------------------------------------------------- raster
class Raster:
    """A plain RGB pixel buffer with alpha-aware plotting."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.buf = bytearray(width * height * 3)

    def put(self, x, y, rgb, opacity=1.0):
        """Plot one pixel, blending over what is already there."""
        if opacity <= 0.0:
            return
        if x < 0 or y < 0 or x >= self.width or y >= self.height:
            return
        offset = (y * self.width + x) * 3
        if opacity >= 1.0:
            self.buf[offset] = rgb[0]
            self.buf[offset + 1] = rgb[1]
            self.buf[offset + 2] = rgb[2]
            return
        rest = 1.0 - opacity
        self.buf[offset] = int(rgb[0] * opacity + self.buf[offset] * rest)
        self.buf[offset + 1] = int(rgb[1] * opacity
                                   + self.buf[offset + 1] * rest)
        self.buf[offset + 2] = int(rgb[2] * opacity
                                   + self.buf[offset + 2] * rest)

    def paint_row(self, y, rgb):
        """Fill one whole scanline with a single colour."""
        start = y * self.width * 3
        self.buf[start:start + self.width * 3] = bytes(rgb) * self.width


def interp(first, second, fraction):
    return first + (second - first) * fraction


def blend_rgb(first, second, fraction):
    """A colour part-way between two RGB triples."""
    return (int(interp(first[0], second[0], fraction)),
            int(interp(first[1], second[1], fraction)),
            int(interp(first[2], second[2], fraction)))


def write_png_bytes(surface):
    """Serialise a raster as PNG bytes, standard library only."""
    raw = bytearray()
    row_bytes = surface.width * 3
    for row in range(surface.height):
        raw.append(0)  # filter byte: none, every row is raw RGB
        raw += surface.buf[row * row_bytes:(row + 1) * row_bytes]

    def make_chunk(kind, payload):
        framed = struct.pack('>I', len(payload)) + kind + payload
        framed += struct.pack('>I', zlib.crc32(kind + payload) & 0xFFFFFFFF)
        return framed

    header = struct.pack('>IIBBBBB', surface.width, surface.height,
                         8, 2, 0, 0, 0)
    picture = b'\x89PNG\r\n\x1a\n'
    picture += make_chunk(b'IHDR', header)
    picture += make_chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    picture += make_chunk(b'IEND', b'')
    return picture


# ------------------------------------------------------------- drawing
def fill_circle(surface, cx, cy, radius, rgb, opacity=1.0):
    radius = int(radius)
    left = max(0, cx - radius)
    right = min(surface.width - 1, cx + radius)
    top = max(0, cy - radius)
    bottom = min(surface.height - 1, cy + radius)
    radius_sq = radius * radius
    for y in range(top, bottom + 1):
        dy = y - cy
        half = int(math.sqrt(max(0, radius_sq - dy * dy)))
        for x in range(max(left, cx - half), min(right, cx + half) + 1):
            surface.put(x, y, rgb, opacity)


def shaded_circle(surface, cx, cy, radius, centre_rgb, rim_rgb,
                  opacity=1.0):
    """A disc whose colour drifts from centre to rim."""
    radius = int(radius)
    left = max(0, cx - radius)
    right = min(surface.width - 1, cx + radius)
    top = max(0, cy - radius)
    bottom = min(surface.height - 1, cy + radius)
    for y in range(top, bottom + 1):
        dy = y - cy
        half = int(math.sqrt(max(0, radius * radius - dy * dy)))
        for x in range(max(left, cx - half), min(right, cx + half) + 1):
            dist = math.sqrt((x - cx) ** 2 + dy * dy) / radius
            surface.put(x, y,
                        blend_rgb(centre_rgb, rim_rgb, min(1.0, dist)),
                        opacity)


def fill_ellipse(surface, cx, cy, rx, ry, rgb, opacity=1.0):
    rx, ry = int(rx), int(ry)
    left = max(0, cx - rx)
    right = min(surface.width - 1, cx + rx)
    top = max(0, cy - ry)
    bottom = min(surface.height - 1, cy + ry)
    for y in range(top, bottom + 1):
        ratio = (y - cy) / ry
        half = int(rx * math.sqrt(max(0.0, 1.0 - ratio * ratio)))
        for x in range(max(left, cx - half), min(right, cx + half) + 1):
            surface.put(x, y, rgb, opacity)


def draw_ring(surface, cx, cy, radius, thickness, rgb, opacity=1.0):
    left = max(0, cx - radius - int(thickness))
    right = min(surface.width - 1, cx + radius + int(thickness))
    top = max(0, cy - radius - int(thickness))
    bottom = min(surface.height - 1, cy + radius + int(thickness))
    outer_sq = (radius + thickness / 2.0) ** 2
    inner_sq = max(0.0, (radius - thickness / 2.0)) ** 2
    for y in range(top, bottom + 1):
        for x in range(left, right + 1):
            dist_sq = (x - cx) ** 2 + (y - cy) ** 2
            if inner_sq <= dist_sq <= outer_sq:
                surface.put(x, y, rgb, opacity)


def fill_polygon(surface, corners, rgb, opacity=1.0):
    """Fill a polygon by scanning each row for its edge crossings."""
    if len(corners) < 3:
        return
    rows = [corner[1] for corner in corners]
    top = max(0, int(min(rows)))
    bottom = min(surface.height - 1, int(max(rows)))
    count = len(corners)
    for y in range(top, bottom + 1):
        crossings = []
        for idx in range(count):
            xa, ya = corners[idx]
            xb, yb = corners[(idx + 1) % count]
            if (ya <= y < yb) or (yb <= y < ya):
                crossings.append(xa + (y - ya) * (xb - xa) / (yb - ya))
        crossings.sort()
        for pair in range(0, len(crossings) - 1, 2):
            start = int(math.ceil(crossings[pair]))
            end = int(math.floor(crossings[pair + 1]))
            for x in range(max(0, start),
                           min(surface.width - 1, end) + 1):
                surface.put(x, y, rgb, opacity)


def fill_tilted_ellipse(surface, cx, cy, rx, ry, tilt_deg, rgb,
                        opacity=1.0):
    """A rotated ellipse, approximated by a 48-sided polygon."""
    tilt = math.radians(tilt_deg)
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)
    corners = []
    for step in range(48):
        angle = 2 * math.pi * step / 48
        px = rx * math.cos(angle)
        py = ry * math.sin(angle)
        corners.append((cx + px * cos_t - py * sin_t,
                        cy + px * sin_t + py * cos_t))
    fill_polygon(surface, corners, rgb, opacity)


def wobble_radius(base, angle):
    """Radius of the fried-white outline at one angle (sine wobble)."""
    return base * (1.0
                   + 0.06 * math.sin(3 * angle + 1.3)
                   + 0.04 * math.sin(7 * angle + 0.5)
                   + 0.03 * math.sin(11 * angle + 2.1))


def fill_wobbly(surface, cx, cy, base_radius, rgb, opacity=1.0):
    """An organic blob: a disc whose edge wobbles like a fried white."""
    corners = []
    for step in range(72):
        angle = 2 * math.pi * step / 72
        radius = wobble_radius(base_radius, angle)
        corners.append((cx + radius * math.cos(angle),
                        cy + radius * math.sin(angle)))
    fill_polygon(surface, corners, rgb, opacity)


def paint_band(surface, path, width, rgb, opacity=1.0):
    """A thick band along a path, built from overlapping discs."""
    for (x, y) in path:
        fill_circle(surface, int(x), int(y), int(width / 2), rgb, opacity)


def wave_points(x_start, y_start, x_end, y_end, amplitude, waves,
                step=4):
    """Points along a gently sine-waved line between two endpoints."""
    points = []
    total = max(2, int((x_end - x_start) / step))
    for idx in range(total + 1):
        frac = idx / total
        x = x_start + (x_end - x_start) * frac
        y = (y_start + (y_end - y_start) * frac
             + amplitude * math.sin(2 * math.pi * waves * frac))
        points.append((x, y))
    return points


def paint_text(surface, message, x_start, y_start, scale, rgb):
    """Letter a string with the built-in 5x7 bitmap glyphs."""
    x = x_start
    for char in message:
        glyph = GLYPHS.get(char.upper(), GLYPHS[' '])
        for row, line in enumerate(glyph):
            for col, cell in enumerate(line):
                if cell != '#':
                    continue
                for dy in range(scale):
                    for dx in range(scale):
                        surface.put(x + col * scale + dx,
                                    y_start + row * scale + dy, rgb)
        x += 6 * scale


# ------------------------------------------------------------- the plate
def paint_backdrop(surface):
    """Warm linen gradient, a pool of light, and a soft vignette."""
    for y in range(SIDE):
        fraction = y / (SIDE - 1)
        surface.paint_row(y, blend_rgb(LINEN_TOP, LINEN_BOTTOM, fraction))
    for y in range(SIDE):
        for x in range(SIDE):
            dx = (x - 512) / 700.0
            dy = (y - 380) / 700.0
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 1.0:
                surface.put(x, y, (255, 252, 240), 0.10 * (1.0 - dist))
            vx = (x - 512) / 512.0
            vy = (y - 512) / 512.0
            vignette = math.sqrt(vx * vx + vy * vy)
            if vignette > 0.85:
                surface.put(x, y, (120, 85, 40),
                            0.10 * (vignette - 0.85) / 0.15)


def paint_plate(surface):
    """The white plate and the soft shadow it casts on the linen."""
    fill_ellipse(surface, 522, 566, 372, 344, SOFT_SHADOW, 0.10)
    fill_ellipse(surface, 518, 558, 356, 330, SOFT_SHADOW, 0.10)
    fill_ellipse(surface, 514, 550, 342, 318, SOFT_SHADOW, 0.08)
    fill_circle(surface, PLATE_CX, PLATE_CY, 340, PLATE_WHITE)
    shaded_circle(surface, PLATE_CX, PLATE_CY, 340, PLATE_CENTRE,
                  (238, 232, 214))
    draw_ring(surface, PLATE_CX, PLATE_CY, 306, 5, PLATE_EDGE, 0.9)
    draw_ring(surface, PLATE_CX, PLATE_CY, 322, 2, (190, 196, 200), 0.5)


def paint_toast(surface):
    """Two buttered sourdough triangles leaning at the top of the plate."""
    fill_polygon(surface, [(298, 336), (486, 296), (372, 486)],
                 TOAST_CRUST)
    fill_polygon(surface, [(310, 344), (472, 308), (372, 472)],
                 TOAST_CRUMB)
    fill_polygon(surface, [(496, 292), (668, 330), (528, 484)],
                 TOAST_CRUST)
    fill_polygon(surface, [(508, 306), (654, 338), (530, 470)],
                 TOAST_CRUMB)
    fill_ellipse(surface, 400, 380, 46, 26, MELTED_BUTTER, 0.85)
    fill_ellipse(surface, 388, 372, 22, 10, (255, 244, 190), 0.9)
    fill_ellipse(surface, 580, 380, 44, 24, MELTED_BUTTER, 0.85)
    fill_ellipse(surface, 570, 372, 20, 9, (255, 244, 190), 0.9)
    # Toasted pores scattered over the crumb.
    for (px, py) in ((360, 360), (420, 400), (560, 350), (600, 420),
                     (390, 430), (620, 390)):
        fill_circle(surface, px, py, 3, (190, 120, 40), 0.6)


def paint_avocado(surface):
    """A fan of avocado slices down the left side of the plate."""
    for idx, tilt in enumerate((-52, -38, -24, -10, 4)):
        frac = idx / 4.0
        shade = blend_rgb(AVOCADO_DARK, AVOCADO_PALE, frac)
        cx = 330 + idx * 16
        cy = 640 - idx * 6
        fill_tilted_ellipse(surface, cx, cy, 26, 74, tilt, shade)
        fill_tilted_ellipse(surface, cx, cy, 15, 58, tilt,
                            blend_rgb(shade, (210, 225, 160), 0.45), 0.9)


def paint_tomato(surface):
    """Two tomato halves at the bottom-left of the plate."""
    for (tx, ty, radius) in ((392, 758, 54), (486, 800, 48)):
        fill_circle(surface, tx, ty, radius, TOMATO_SKIN)
        fill_circle(surface, tx, ty, int(radius * 0.72), TOMATO_FLESH)
        fill_circle(surface, tx - 6, ty - 4, int(radius * 0.30),
                    (242, 178, 140))
        fill_circle(surface, tx + 12, ty + 8, int(radius * 0.22),
                    (242, 178, 140))
        fill_ellipse(surface, tx - int(radius * 0.45),
                     ty - int(radius * 0.5), int(radius * 0.22),
                     int(radius * 0.12), (255, 220, 200), 0.7)


def paint_bacon(surface):
    """Two wavy bacon strips across the bottom-right of the plate."""
    for (y_start, y_end, amplitude) in ((700, 646, 7), (762, 722, 6)):
        path = wave_points(612, y_start, 836, y_end, amplitude, 1.4)
        paint_band(surface, path, 48, (126, 47, 30))  # crisp dark edge
        paint_band(surface, path, 40, BACON_MEAT)
        fat_path = wave_points(612, y_start, 836, y_end, amplitude, 1.4)
        paint_band(surface, fat_path, 6, BACON_FAT, 0.9)
        fill_circle(surface, 616, y_start, 12, (110, 40, 26), 0.8)
        fill_circle(surface, 832, y_end, 12, (110, 40, 26), 0.8)


def paint_egg(surface):
    """The one egg: a sunny-side-up white with a glossy yolk dome."""
    fill_wobbly(surface, EGG_CX, EGG_CY, 196, WHITE_RIM, 0.55)
    fill_wobbly(surface, EGG_CX, EGG_CY, 186, WHITE)
    fill_wobbly(surface, 742, 640, 26, WHITE, 0.95)  # a drip of white
    fill_wobbly(surface, 402, 668, 20, WHITE, 0.95)
    # Crispy golden lace hugging the fried white's wobbly rim: dots
    # placed on the very same outline the blob uses, for a just-fried
    # look around the edge.
    for step in range(0, 72, 4):
        angle = 2 * math.pi * step / 72
        radius = wobble_radius(186, angle) + 2
        fill_circle(surface,
                    int(EGG_CX + radius * math.cos(angle)),
                    int(EGG_CY + radius * math.sin(angle)),
                    6, (196, 128, 46), 0.5)
    # A soft contact shadow under the yolk dome, then the dome itself.
    fill_circle(surface, YOLK_CX + 0, YOLK_CY + 8, 92, (200, 120, 30),
                0.18)
    shaded_circle(surface, YOLK_CX, YOLK_CY, 90, YOLK_MIDDLE, YOLK_RIM)
    draw_ring(surface, YOLK_CX, YOLK_CY, 86, 4, (200, 100, 5), 0.35)
    fill_ellipse(surface, 546, 532, 30, 18, (255, 240, 190), 0.55)
    fill_ellipse(surface, 540, 528, 12, 7, (255, 255, 240), 0.8)
    fill_circle(surface, 612, 596, 6, (255, 235, 180), 0.5)


def paint_garnish(surface):
    """Herb leaves, chilli flakes and flaky salt over egg and plate."""
    for (hx, hy, tilt) in ((452, 470, -30), (664, 470, 25),
                           (700, 700, 60), (350, 700, -55),
                           (620, 820, 15)):
        fill_tilted_ellipse(surface, hx, hy, 7, 20, tilt, LEAF_GREEN)
    for (gx, gy) in ((500, 520), (640, 500), (470, 640), (660, 620),
                     (540, 700), (600, 480)):
        fill_circle(surface, gx, gy, 3, LEAF_GREEN)
    for (gx, gy) in ((520, 470), (700, 540), (460, 600), (640, 690),
                     (580, 450), (720, 600)):
        fill_circle(surface, gx, gy, 4, (192, 48, 32))
    for (gx, gy) in ((560, 480), (620, 500), (500, 600), (660, 560),
                     (580, 650), (480, 540)):
        fill_circle(surface, gx, gy, 2, (255, 255, 255), 0.9)


def paint_steam(surface):
    """Three steam curls rising above the hot egg."""
    for (sx, base_y, amplitude, opacity) in ((500, 400, 16, 0.18),
                                             (575, 380, 20, 0.22),
                                             (650, 400, 14, 0.17)):
        for step in range(0, 180, 4):
            frac = step / 180.0
            x = sx + amplitude * math.sin(2 * math.pi * 1.5 * frac + sx)
            y = base_y - step
            fill_circle(surface, int(x), int(y),
                        max(3, int(11 - 5 * frac)), STEAM_WHITE, opacity)


def paint_caption(surface):
    """Name the dish for the judge, centred under the plate."""
    headline = 'ONE EGG, ONE LEGENDARY BREAKFAST'
    subline = 'SUNNY-SIDE UP · BACON · AVOCADO · TOAST'
    paint_text(surface, headline,
               (SIDE - measure_text(headline, 4)) // 2, 892, 4,
               CAPTION_INK)
    paint_text(surface, subline,
               (SIDE - measure_text(subline, 3)) // 2, 936, 3,
               blend_rgb(CAPTION_INK, LINEN_BOTTOM, 0.35))


def render():
    """Paint the whole breakfast, back to front, and return the raster."""
    surface = Raster(SIDE, SIDE)
    paint_backdrop(surface)
    paint_plate(surface)
    paint_toast(surface)
    paint_avocado(surface)
    paint_tomato(surface)
    paint_bacon(surface)
    paint_egg(surface)
    paint_garnish(surface)
    paint_steam(surface)
    paint_caption(surface)
    return surface


# ------------------------------------------------------------- the gate
def validate_png(path):
    """Apply the RULES.txt gate to a file just written to disk.

    A whole PNG, no bigger than 1 MiB, no larger than 1024x1024 px.
    The IDAT payloads are inflated to prove the stream is complete.
    """
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
    except OSError as exc:
        print('gate FAIL: cannot read %s: %s' % (path, exc),
              file=sys.stderr)
        return False
    if len(data) > SIZE_LIMIT:
        print('gate FAIL: %d bytes > %d' % (len(data), SIZE_LIMIT),
              file=sys.stderr)
        return False
    if len(data) < 33 or data[:8] != b'\x89PNG\r\n\x1a\n':
        print('gate FAIL: not a PNG', file=sys.stderr)
        return False
    width, height = struct.unpack('>II', data[16:24])
    if width > SIDE or height > SIDE or width <= 0 or height <= 0:
        print('gate FAIL: %dx%d exceeds %dx%d'
              % (width, height, SIDE, SIDE), file=sys.stderr)
        return False
    # Walk the chunks, gather every IDAT payload, inflate it.
    pos = 8
    idat = bytearray()
    while pos + 8 <= len(data):
        length = struct.unpack('>I', data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            print('gate FAIL: truncated PNG chunk', file=sys.stderr)
            return False
        if kind == b'IDAT':
            idat += data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b'IEND':
            break
    try:
        zlib.decompress(bytes(idat))
    except zlib.error as exc:
        print('gate FAIL: corrupt PNG stream: %s' % exc, file=sys.stderr)
        return False
    print('gate OK: %s is a whole PNG, %dx%d, %d bytes (<= %d)'
          % (path, width, height, len(data), SIZE_LIMIT))
    return True


def resolve_output_dir():
    """Where the picture goes: env override, else /output."""
    return os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')


def main():
    out_dir = resolve_output_dir()
    try:
        os.makedirs(out_dir, mode=0o755, exist_ok=True)
    except OSError as exc:
        print('error: cannot create output dir %s: %s' % (out_dir, exc),
              file=sys.stderr)
        sys.exit(1)
    out_path = os.path.join(out_dir, OUTPUT_FILENAME)

    surface = render()
    picture = write_png_bytes(surface)
    try:
        with open(out_path, 'wb') as handle:
            handle.write(picture)
        os.chmod(out_path, 0o644)
    except OSError as exc:
        print('error: cannot write %s: %s' % (out_path, exc),
              file=sys.stderr)
        sys.exit(1)

    if not validate_png(out_path):
        sys.exit(1)
    print('wrote %s (%d bytes)' % (out_path, len(picture)))


if __name__ == '__main__':
    main()
