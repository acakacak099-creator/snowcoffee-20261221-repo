import os, struct, zlib

try:
    if os.environ.get("SNOWCOFFEE_NO_PIL"):
        raise ImportError
    from PIL import Image, ImageDraw
except Exception:
    Image = ImageDraw = None

W = H = 1024
OPS = []
img = draw = None
if Image is not None:
    try:
        img = Image.new("RGB", (W, H), (250, 238, 214))
        draw = ImageDraw.Draw(img)
    except Exception:
        img = draw = None

def _rec(op):
    OPS.append(op)

def ell(box, fill, outline=None, width=1):
    box = tuple(int(v) for v in box)
    _rec(("e", box, fill, outline, int(width)))
    if draw:
        try: draw.ellipse(box, fill=fill, outline=outline, width=int(width))
        except Exception: pass

def rect(box, fill, outline=None, width=1):
    box = tuple(int(v) for v in box)
    _rec(("r", box, fill, outline, int(width)))
    if draw:
        try: draw.rectangle(box, fill=fill, outline=outline, width=int(width))
        except Exception: pass

def poly(pts, fill, outline=None):
    pts = [(int(x), int(y)) for x, y in pts]
    _rec(("p", pts, fill, outline, 1))
    if draw:
        try: draw.polygon(pts, fill=fill, outline=outline)
        except Exception: pass

def line(pts, fill, width=6):
    pts = [(int(x), int(y)) for x, y in pts]
    _rec(("l", pts, fill, None, int(width)))
    if draw:
        try: draw.line(pts, fill=fill, width=int(width), joint="curve")
        except Exception: pass

def text(xy, s, fill, scale=6):
    # tiny 5x7 block font for the few letters we need
    FONT = {
        "H": ["#...#","#...#","#...#","#####","#...#","#...#","#...#"],
        "O": [".###.","#...#","#...#","#...#","#...#","#...#",".###."],
        "T": ["#####","..#..","..#..","..#..","..#..","..#..","..#.."],
        "C": [".####","#....","#....","#....","#....","#....",".####"],
        "F": ["#####","#....","#....","####.","#....","#....","#...."],
        "E": ["#####","#....","#....","####.","#....","#....","#####"],
        " ": ["....."]*7,
        "!": ["..#..","..#..","..#..","..#..","..#..",".....","..#.."],
    }
    x, y = int(xy[0]), int(xy[1])
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for r, row in enumerate(glyph):
            for c, px in enumerate(row):
                if px == "#":
                    rect((x + c*scale, y + r*scale, x + (c+1)*scale - 1, y + (r+1)*scale - 1), fill)
        x += 6 * scale

def scene():
    # cafe wall + floor
    rect((0, 0, 1024, 760), (250, 238, 214))
    rect((0, 760, 1024, 1024), (196, 138, 92))
    for i in range(6):
        line([(0, 790 + i*42), (1024, 790 + i*42)], (172, 116, 72), 4)
    # window with falling snow, left
    rect((36, 60, 300, 360), (178, 216, 238), (120, 82, 52), 10)
    line([(168, 60), (168, 360)], (120, 82, 52), 8)
    line([(36, 210), (300, 210)], (120, 82, 52), 8)
    for (x, y, r) in [(80,110,9),(130,160,7),(230,120,8),(260,280,9),(90,300,7),(210,320,6),(120,250,6)]:
        ell((x-r, y-r, x+r, y+r), (255, 255, 255))
    # menu board
    rect((560, 52, 990, 218), (62, 48, 44), (120, 82, 52), 10)
    text((612, 84), "HOT", (255, 214, 140), 9)
    text((612, 152), "COFFEE", (255, 244, 214), 9)
    # hanging lamp (kept clear of the menu board)
    for x in (430,):
        line([(x, 0), (x, 70)], (90, 70, 55), 6)
        poly([(x-52, 128), (x+52, 128), (x+24, 70), (x-24, 70)], (232, 122, 62))
        ell((x-16, 120, x+16, 152), (255, 224, 150))
    # counter right
    rect((742, 560, 1024, 920), (146, 92, 58))
    rect((722, 528, 1024, 578), (104, 64, 40))
    for i in range(3):
        rect((782 + i*78, 640, 838 + i*78, 850), (128, 80, 50))
    # espresso machine + big steaming cup on counter
    rect((856, 380, 1006, 528), (90, 96, 110))
    rect((876, 404, 986, 452), (60, 66, 80))
    ell((900, 470, 930, 500), (220, 70, 60))
    rect((770, 452, 848, 528), (255, 252, 246), (150, 110, 80), 5)
    rect((770, 452, 848, 480), (112, 66, 36))
    line([(848, 468), (884, 486), (848, 512)], (150, 110, 80), 8)
    for dx in (-22, 0, 22):
        line([(809+dx, 430), (796+dx, 398), (818+dx, 368), (805+dx, 338)], (170, 190, 205), 7)
    # queue rope posts
    for x in (120, 470):
        rect((x-8, 700, x+8, 900), (90, 90, 100))
        ell((x-18, 678, x+18, 714), (200, 170, 80))
        ell((x-34, 892, x+34, 916), (70, 70, 80))
    line([(120, 706), (295, 756), (470, 706)], (178, 48, 58), 12)

    # --- customer 1: fox at counter (front of line) ---
    poly([(668, 800), (742, 872), (640, 884)], (232, 122, 52))          # tail
    ell((612, 640, 724, 852), (238, 140, 66))                            # body
    ell((636, 700, 700, 830), (255, 240, 220))                           # belly
    poly([(626, 520), (648, 448), (676, 516)], (238, 140, 66))           # ears
    poly([(676, 516), (706, 448), (722, 528)], (238, 140, 66))
    ell((606, 500, 732, 640), (244, 152, 76))                            # head
    poly([(660, 600), (724, 584), (730, 622), (668, 634)], (255, 240, 220))  # snout
    ell((712, 588, 734, 610), (40, 34, 34))                              # nose
    ell((664, 546, 684, 572), (40, 34, 34))                              # eye
    line([(656, 716), (748, 612)], (238, 140, 66), 26)                   # arm reaching the counter

    # --- customer 2: penguin, mid-line, holding a cup already ---
    ell((428, 620, 548, 856), (52, 62, 84))
    ell((456, 668, 522, 838), (250, 250, 248))
    ell((438, 516, 538, 640), (52, 62, 84))
    ell((468, 548, 488, 574), (30, 30, 36))
    ell((496, 548, 516, 574), (30, 30, 36))
    poly([(478, 584), (506, 584), (492, 606)], (244, 164, 60))
    ell((446, 852, 488, 880), (244, 164, 60))
    ell((494, 852, 536, 880), (244, 164, 60))
    rect((528, 690, 574, 748), (255, 252, 246), (150, 110, 80), 4)       # its cup
    rect((528, 690, 574, 708), (112, 66, 36))
    line([(548, 668), (540, 644), (556, 622)], (170, 190, 205), 6)       # steam
    line([(520, 720), (548, 716)], (52, 62, 84), 20)                     # flipper

    # --- THE SNOWMAN, back of the line, melting a little ---
    ell((128, 880, 392, 946), (196, 226, 244))                           # melt puddle
    ell((180, 898, 330, 938), (168, 208, 236))
    ell((142, 646, 386, 910), (252, 253, 255), (176, 204, 226), 5)       # base
    ell((172, 486, 356, 690), (252, 253, 255), (176, 204, 226), 5)       # middle
    ell((192, 330, 340, 510), (252, 253, 255), (176, 204, 226), 5)       # head
    # stick arms: one holding coins out, one wiping brow
    line([(330, 560), (438, 500)], (110, 74, 44), 11)
    line([(438, 500), (472, 466)], (110, 74, 44), 8)
    line([(438, 500), (478, 506)], (110, 74, 44), 8)
    for (x, y) in [(452, 452), (480, 470), (446, 484)]:
        ell((x-17, y-17, x+17, y+17), (246, 196, 76), (196, 148, 40), 4)
    line([(196, 566), (104, 470)], (110, 74, 44), 11)
    line([(104, 470), (150, 404)], (110, 74, 44), 8)
    # scarf
    rect((196, 478, 338, 524), (206, 52, 62))
    rect((286, 512, 330, 640), (206, 52, 62))
    for i in range(3):
        line([(292 + i*14, 640), (292 + i*14, 668)], (206, 52, 62), 6)
    line([(196, 500), (338, 500)], (170, 36, 48), 6)
    # coal buttons
    for y in (566, 612):
        ell((254, y, 278, y+24), (40, 40, 48))
    # face: eager side-glance toward the coffee, wobbly grin
    ell((238, 392, 262, 424), (36, 36, 44))
    ell((292, 392, 316, 424), (36, 36, 44))
    ell((250, 396, 260, 408), (255, 255, 255))
    ell((304, 396, 314, 408), (255, 255, 255))
    line([(232, 378), (266, 368)], (90, 70, 55), 7)                      # raised brows
    line([(290, 368), (322, 378)], (90, 70, 55), 7)
    poly([(266, 428), (352, 444), (266, 456)], (244, 130, 44))           # carrot nose
    line([(232, 472), (256, 486), (282, 474), (306, 488)], (70, 60, 60), 7)  # wobbly mouth
    ell((206, 438, 240, 466), (250, 196, 196))                           # blush
    # sweat / melt drops flying off
    for (x, y) in [(178, 356), (356, 372), (150, 430), (372, 452)]:
        poly([(x, y-26), (x+15, y+14), (x-15, y+14)], (120, 190, 235))
        ell((x-15, y-2, x+15, y+28), (120, 190, 235))
    # thought bubble: the cup he dreams of
    for (x, y, r) in [(372, 300, 16), (404, 262, 24)]:
        ell((x-r, y-r, x+r, y+r), (255, 255, 255), (190, 200, 212), 4)
    ell((404, 92, 612, 252), (255, 255, 255), (190, 200, 212), 5)
    rect((470, 138, 546, 216), (255, 252, 246), (150, 110, 80), 5)
    rect((470, 138, 546, 164), (112, 66, 36))
    line([(546, 152), (580, 172), (546, 200)], (150, 110, 80), 8)
    for dx in (-18, 8):
        line([(508+dx, 122), (496+dx, 100), (514+dx, 80)], (170, 190, 205), 6)

def _fallback_png(path):
    buf = bytearray(W * H * 3)
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            buf[i:i+3] = bytes(c)
    def fill_span(y, x0, x1, c):
        x0, x1 = max(0, x0), min(W - 1, x1)
        if x1 < x0 or not (0 <= y < H):
            return
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)
    def do_ell(box, c):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
        for y in range(max(0, y0), min(H, y1 + 1)):
            t = 1 - ((y - cy) / ry) ** 2
            if t < 0: continue
            dx = int(rx * t ** 0.5)
            fill_span(y, int(cx - dx), int(cx + dx), c)
    def do_poly(pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(int(ax + (y - ay) * (bx - ax) / (by - ay)))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                fill_span(y, xs[i], xs[i+1], c)
    def do_line(pts, c, wdt):
        r = max(1, wdt // 2)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            steps = max(abs(bx-ax), abs(by-ay), 1)
            for s in range(steps + 1):
                x, y = ax + (bx-ax)*s//steps, ay + (by-ay)*s//steps
                do_ell((x-r, y-r, x+r, y+r), c)
    for kind, geom, fill, outline, wdt in OPS:
        if fill is not None:
            if kind == "e": do_ell(geom, fill)
            elif kind == "r":
                for y in range(max(0, geom[1]), min(H, geom[3] + 1)):
                    fill_span(y, geom[0], geom[2], fill)
            elif kind == "p": do_poly(geom, fill)
            elif kind == "l": do_line(geom, fill, wdt)
        if outline is not None and kind in ("e", "r"):
            x0, y0, x1, y1 = geom
            for k in range(max(1, wdt)):
                if kind == "e":
                    # ring: stamp outline ellipse then repaint inner with fill
                    do_ell((x0+k, y0+k, x1-k, y1-k), outline)
                    if fill is not None:
                        do_ell((x0+wdt, y0+wdt, x1-wdt, y1-wdt), fill)
                    break
                else:
                    fill_span(y0+k, x0, x1, outline); fill_span(y1-k, x0, x1, outline)
                    for y in range(y0, y1 + 1):
                        put(x0+k, y, outline); put(x1-k, y, outline)
    raw = b"".join(b"\x00" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def main():
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception:
        pass
    path = os.path.join(out_dir, "entry.png")
    saved = False
    if img is not None:
        try:
            img.save(path, "PNG")
            saved = True
        except Exception:
            saved = False
    if not saved:
        _fallback_png(path)
    try:
        os.chmod(path, 0o644)
    except Exception:
        pass

if __name__ == "__main__":
    main()
