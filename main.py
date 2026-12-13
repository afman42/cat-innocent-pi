"""One frame: a spotless expression, a very incriminating walk home.

Python 3 standard library only. All drawing is original, deterministic geometry.
"""
import binascii
import math
import os
import struct
import zlib

W = H = 1024
INK = (43, 32, 28)
WALL = (250, 238, 214)
WOOD = (196, 138, 88)
SOIL = (65, 39, 25)
ORANGE = (239, 151, 52)
STRIPE = (180, 83, 30)
CREAM = (255, 231, 177)
GREEN = (62, 160, 84)
canvas = bytearray(W * H * 3)


def fill(color):
    canvas[:] = bytes(color) * (W * H)


def rect(x, y, w, h, color):
    left, top = max(0, int(x)), max(0, int(y))
    right, bottom = min(W, int(x + w)), min(H, int(y + h))
    if left >= right or top >= bottom:
        return
    row = bytes(color) * (right - left)
    for yy in range(top, bottom):
        start = (yy * W + left) * 3
        canvas[start:start + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    for yy in range(max(0, math.ceil(cy - ry)), min(H, math.floor(cy + ry) + 1)):
        extent = rx * math.sqrt(max(0.0, 1 - ((yy - cy) / ry) ** 2))
        left, right = max(0, math.ceil(cx - extent)), min(W - 1, math.floor(cx + extent))
        if left <= right:
            start = (yy * W + left) * 3
            canvas[start:start + (right - left + 1) * 3] = bytes(color) * (right - left + 1)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rounded_rect(x, y, w, h, r, color):
    r = min(r, w / 2, h / 2)
    rect(x + r, y, w - 2 * r, h, color)
    rect(x, y + r, w, h - 2 * r, color)
    for xx in (x + r, x + w - r - 1):
        for yy in (y + r, y + h - r - 1):
            circle(xx, yy, r, color)


def line(x1, y1, x2, y2, width, color):
    steps = max(1, math.ceil(math.hypot(x2 - x1, y2 - y1) * 1.3))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)


def polygon(points, color):
    for yy in range(max(0, math.ceil(min(p[1] for p in points))),
                    min(H, math.ceil(max(p[1] for p in points)))):
        sy = yy + 0.5
        hits = []
        for p, q in zip(points, points[1:] + points[:1]):
            if min(p[1], q[1]) <= sy < max(p[1], q[1]):
                hits.append(p[0] + (sy - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
        hits.sort()
        for a, b in zip(hits[::2], hits[1::2]):
            rect(math.ceil(a), yy, math.ceil(b) - math.ceil(a), 1, color)


def path(points, width, color):
    for p, q in zip(points, points[1:]):
        line(*p, *q, width, color)


def outlined_polygon(points, color, width=7):
    polygon(points, color)
    path(points + points[:1], width, INK)


def oval(cx, cy, rx, ry, color, width=7):
    ellipse(cx, cy, rx, ry, INK)
    ellipse(cx, cy, rx - width, ry - width, color)


def rotated_ellipse(cx, cy, rx, ry, color, angle=0):
    c, s = math.cos(angle), math.sin(angle)
    points = []
    for i in range(128):
        t = i * math.tau / 128
        x, y = rx * math.cos(t), ry * math.sin(t)
        points.append((cx + x * c - y * s, cy + x * s + y * c))
    polygon(points, color)


def ellipse_outline(cx, cy, rx, ry, width, color, angle=0):
    c, s = math.cos(angle), math.sin(angle)
    points = []
    for i in range(145):
        t = i * math.tau / 144
        x, y = rx * math.cos(t), ry * math.sin(t)
        points.append((cx + x * c - y * s, cy + x * s + y * c))
    path(points, width, color)


def arc(cx, cy, rx, ry, start, stop, width, color):
    points = [(cx + rx * math.cos(start + (stop - start) * i / 48),
               cy + ry * math.sin(start + (stop - start) * i / 48)) for i in range(49)]
    path(points, width, color)


def pawprint(cx, cy, scale, color, angle=0):
    c, s = math.cos(angle), math.sin(angle)
    for x, y, rx, ry in ((0, 9, 20, 17), (-24, -10, 9, 12),
                         (-9, -24, 9, 12), (10, -24, 9, 12), (25, -9, 9, 12)):
        px, py = (x * c - y * s) * scale, (x * s + y * c) * scale
        rotated_ellipse(cx + px, cy + py, rx * scale, ry * scale, color, angle)


def leaf(cx, cy, rx, ry, angle):
    rotated_ellipse(cx, cy, rx, ry, INK, angle)
    rotated_ellipse(cx, cy, rx - 6, ry - 6, GREEN, angle)
    line(cx - math.cos(angle) * rx * .65, cy - math.sin(angle) * rx * .65,
         cx + math.cos(angle) * rx * .65, cy + math.sin(angle) * rx * .65,
         3, (35, 107, 62))


def draw():
    fill(WALL)
    rect(0, 683, W, 341, WOOD)
    rect(0, 681, W, 7, INK)
    for y in (769, 874, 984):
        rect(0, y, W, 4, (163, 106, 66))

    # The rug gives the muddy footprints a clean, contrasting stage.
    ellipse(600, 889, 368, 108, (157, 100, 65))
    ellipse(600, 880, 360, 105, (64, 145, 150))
    ellipse(600, 877, 345, 89, (88, 165, 164))

    # The overturned pot: tapered base on the left, open rim on the right.
    ellipse(231, 823, 178, 36, (160, 106, 67))
    outlined_polygon([(91, 649), (66, 742), (237, 814), (278, 669)], (198, 96, 58))
    polygon([(89, 698), (73, 740), (237, 807), (253, 755)], (169, 72, 44))
    line(109, 666, 229, 691, 10, (227, 130, 79))
    rotated_ellipse(258, 738, 49, 89, INK, .24)
    rotated_ellipse(258, 738, 42, 82, (159, 66, 41), .24)
    rotated_ellipse(263, 738, 30, 71, INK, .24)
    rotated_ellipse(265, 738, 24, 64, SOIL, .24)
    ellipse_outline(258, 738, 44, 84, 9, (211, 111, 66), .24)

    # A single broad spill, connected to the pot's mouth.
    for x, y, rx, ry in ((294, 778, 52, 27), (332, 798, 68, 33),
                          (368, 817, 49, 24), (287, 813, 47, 25)):
        ellipse(x, y, rx, ry, SOIL)
    for x, y, r in ((242, 842, 7), (304, 852, 8), (383, 780, 7),
                     (399, 845, 6), (333, 759, 6), (223, 824, 5),
                     (358, 856, 5), (416, 801, 5)):
        circle(x, y, r, SOIL)
    for x, y, r in ((307, 788, 5), (345, 813, 5), (282, 810, 4)):
        circle(x, y, r, (129, 84, 47))

    # Flopped stems and large leaves, all clearly attached to the opening.
    for points in ([(274, 744), (234, 677), (147, 627), (97, 609)],
                   [(274, 749), (293, 687), (261, 619), (215, 590)],
                   [(277, 749), (325, 701), (363, 670)]):
        path(points, 17, INK)
        path(points, 9, (43, 122, 65))
    for spec in ((109, 598, 47, 22, .36), (159, 660, 45, 24, -.34),
                 (201, 624, 43, 24, -.76), (224, 586, 44, 24, .48),
                 (290, 639, 43, 24, 1.06), (355, 672, 45, 24, -.47)):
        leaf(*spec)
    outlined_polygon([(151, 841), (185, 867), (133, 877)], (198, 96, 58), 6)
    line(149, 849, 171, 865, 4, (237, 144, 90))

    # Oversized, dark alternating steps stay distinct at thumbnail size.
    for x, y, scale, color, angle in (
        (340, 842, 1.27, SOIL, .85),
        (392, 900, 1.25, SOIL, .92),
        (447, 838, 1.20, SOIL, 1.00),
        (494, 906, 1.16, (69, 42, 27), 1.08),
        (548, 845, 1.10, (74, 45, 29), 1.18),
        (602, 903, 1.03, (80, 49, 31), 1.28),
    ):
        pawprint(x, y, scale, color, angle)

    # Neat upright silhouette and the curled tail, behind the body.
    tail = [(830, 899), (884, 898), (923, 871), (936, 826), (926, 787), (903, 771)]
    path(tail, 75, INK)
    path(tail, 61, ORANGE)
    for p, q in (((910, 864), (937, 870)), ((914, 824), (944, 820)),
                 ((903, 795), (924, 776))):
        line(*p, *q, 15, STRIPE)
    oval(715, 687, 151, 225, ORANGE)
    ellipse(716, 683, 95, 171, CREAM)
    for p, q in (((579, 601), (609, 613)), ((574, 651), (605, 661)),
                 ((575, 704), (600, 710)), ((851, 601), (821, 613)),
                 ((856, 651), (825, 661)), ((855, 704), (830, 710))):
        line(*p, *q, 17, STRIPE)

    # Two parallel forelegs and matching cream paws.
    rounded_rect(632, 695, 78, 215, 32, INK)
    rounded_rect(639, 697, 64, 206, 26, ORANGE)
    rounded_rect(720, 695, 78, 215, 32, INK)
    rounded_rect(727, 697, 64, 206, 26, ORANGE)
    for x in (671, 759):
        oval(x, 894, 46, 32, CREAM)
    # The incriminating muddy sock is the same brown as the first print.
    ellipse(664, 887, 30, 20, SOIL)
    circle(684, 874, 8, SOIL)
    circle(643, 898, 8, SOIL)
    for x in (661, 678, 749, 766):
        line(x, 906, x, 915, 3, INK)

    # Ears precede the large round head.
    outlined_polygon([(558, 294), (558, 157), (669, 231)], ORANGE)
    outlined_polygon([(762, 227), (858, 153), (878, 302)], ORANGE)
    polygon([(578, 194), (581, 258), (633, 232)], (226, 132, 121))
    polygon([(800, 232), (844, 191), (854, 264)], (226, 132, 121))
    oval(715, 359, 168, 166, ORANGE)

    # Tabby markings are deliberately broad enough to survive a thumbnail.
    for points in ([(680, 202), (688, 232), (692, 246)],
                   [(717, 199), (717, 241)],
                   [(753, 204), (746, 233), (741, 246)]):
        path(points, 16, STRIPE)
    for p, q in (((558, 361), (590, 372)), ((563, 393), (591, 398)),
                 ((872, 361), (840, 372)), ((867, 393), (839, 398))):
        line(*p, *q, 13, STRIPE)

    # Bigger whites frame pupils pushed further up and away from the pot.
    oval(645, 333, 63, 73, (255, 253, 240))
    oval(779, 333, 63, 73, (255, 253, 240))
    for x in (670, 804):
        circle(x, 299, 18, INK)
        circle(x + 5, 292, 6, (255, 255, 255))
    arc(645, 278, 54, 37, 3.65, 5.65, 8, INK)
    arc(779, 278, 54, 37, 3.77, 5.77, 8, INK)

    # Soft muzzle, tiny closed smile, and long whiskers.
    ellipse(715, 435, 84, 56, CREAM)
    outlined_polygon([(698, 407), (732, 407), (715, 425)], (213, 120, 113), 4)
    line(715, 425, 715, 441, 4, INK)
    arc(701, 441, 14, 11, 0, math.pi, 4, INK)
    arc(729, 441, 14, 11, 0, math.pi, 4, INK)
    for points in (((641, 429), (544, 413)), ((639, 444), (535, 446)),
                   ((643, 458), (551, 478)), ((790, 429), (887, 413)),
                   ((792, 444), (896, 446)), ((788, 458), (880, 478))):
        line(*points[0], *points[1], 4, INK)
    circle(601, 414, 7, SOIL)

    # A leaf caught between the ears punctures the immaculate performance.
    line(704, 213, 714, 185, 7, INK)
    leaf(730, 189, 37, 16, -.47)

    # A broad, bright gold ring stays legible when the picture is reduced.
    ellipse_outline(713, 105, 113, 27, 23, (181, 120, 23), -.10)
    ellipse_outline(713, 102, 113, 27, 17, (255, 207, 35), -.10)
    ellipse_outline(713, 100, 113, 27, 5, (255, 235, 121), -.10)


def chunk(kind, data):
    return (struct.pack('>I', len(data)) + kind + data
            + struct.pack('>I', binascii.crc32(kind + data) & 0xffffffff))


def main():
    draw()
    stride = W * 3
    scanlines = bytearray((stride + 1) * H)
    for y in range(H):
        start = y * (stride + 1)
        scanlines[start + 1:start + stride + 1] = canvas[y * stride:(y + 1) * stride]
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(scanlines, 9))
           + chunk(b'IEND', b''))
    output = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(output, exist_ok=True)
    image_path = os.path.join(output, 'entry.png')
    with open(image_path, 'wb') as image:
        image.write(png)
    os.chmod(image_path, 0o644)
    with open(os.path.join(output, 'entry.txt'), 'w', encoding='utf-8') as caption:
        caption.write('An innocent face, a muddy paw, and six very inconvenient footprints.\n')
    print(len(png))


if __name__ == '__main__':
    main()
