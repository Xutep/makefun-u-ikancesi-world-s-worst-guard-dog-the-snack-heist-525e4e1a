#!/usr/bin/env python3
"""Wordless sight gag: a proud guard dog helps a raccoon raid the cookie jar.
Pure stdlib raster drawing, deterministic, no external assets."""
import math, os, struct, zlib

W, H = 1024, 768
buf = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK   = C("3a2a28")
CREAM = C("f7e3b8")
WALL  = C("a8d8c8")
WALL2 = C("8fc9b4")
FLOOR = C("c98a5a")
FLOOR2= C("b57647")
DOG   = C("e8a84c")
DOG_D = C("c97f2e")
DOG_L = C("fbe3b8")
PINK  = C("f28ba8")
RED   = C("d64541")
BLUE  = C("3e6fb0")
RAC   = C("8a8f98")
RAC_D = C("555b66")
RAC_L = C("d9dce1")
COOKIE= C("d99a4e")
CHOC  = C("5a3421")
GLASS = C("cfeef2")
WHITE = C("fffaf0")
YEL   = C("ffd94d")
GREEN = C("5aa469")

def px(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = bytes(col)

def blend(x, y, col, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            buf[i+k] = int(buf[i+k] * (1-a) + col[k] * a)

def rect(x0, y0, x1, y1, col):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        row = y * W * 3
        for x in range(max(0,int(x0)), min(W,int(x1))):
            i = row + x*3
            buf[i:i+3] = bytes(col)

def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for y in range(int(cy-R), int(cy+R)+1):
        for x in range(int(cx-R), int(cx+R)+1):
            dx, dy = x-cx, y-cy
            u = dx*cr + dy*sr
            v = -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                px(x, y, col)

def ring(cx, cy, rx, ry, wdt, col, rot=0.0, a0=0.0, a1=6.2832):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + wdt + 2
    for y in range(int(cy-R), int(cy+R)+1):
        for x in range(int(cx-R), int(cx+R)+1):
            dx, dy = x-cx, y-cy
            u = dx*cr + dy*sr
            v = -dx*sr + dy*cr
            d = math.sqrt((u/rx)**2 + (v/ry)**2)
            ang = math.atan2(v/ry, u/rx)
            if ang < 0: ang += 6.2832
            lo, hi = a0, a1
            inside = (lo <= ang <= hi) if lo <= hi else (ang >= lo or ang <= hi)
            if inside and abs(d-1.0) * min(rx, ry) <= wdt/2:
                px(x, y, col)

def capsule(x0, y0, x1, y1, r, col):
    vx, vy = x1-x0, y1-y0
    L2 = vx*vx + vy*vy or 1
    for y in range(int(min(y0,y1)-r-2), int(max(y0,y1)+r+3)):
        for x in range(int(min(x0,x1)-r-2), int(max(x0,x1)+r+3)):
            t = max(0.0, min(1.0, ((x-x0)*vx + (y-y0)*vy) / L2))
            dx, dy = x-(x0+t*vx), y-(y0+t*vy)
            if dx*dx + dy*dy <= r*r:
                px(x, y, col)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y-y0) * (x1-x0) / (y1-y0))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                px(x, y, col)

def outlined_ellipse(cx, cy, rx, ry, fill, rot=0.0, wdt=6):
    ellipse(cx, cy, rx+wdt/2, ry+wdt/2, INK, rot)
    ellipse(cx, cy, rx, ry, fill, rot)

def cookie(cx, cy, r):
    outlined_ellipse(cx, cy, r, r*0.92, COOKIE, wdt=5)
    for dx, dy in [(-0.4,-0.3),(0.35,-0.45),(0.05,0.1),(-0.45,0.35),(0.45,0.35),(0.0,-0.05)]:
        ellipse(cx+dx*r, cy+dy*r, r*0.16, r*0.14, CHOC)

def star(cx, cy, r, col):
    pts = []
    for i in range(10):
        ang = -math.pi/2 + i * math.pi/5
        rad = r if i % 2 == 0 else r*0.45
        pts.append((cx + rad*math.cos(ang), cy + rad*math.sin(ang)))
    poly(pts, INK)
    pts2 = [(cx+(x-cx)*0.8, cy+(y-cy)*0.8) for x, y in pts]
    poly(pts2, col)

def heart(cx, cy, s, col):
    ellipse(cx-s*0.45, cy-s*0.25, s*0.55, s*0.55, col)
    ellipse(cx+s*0.45, cy-s*0.25, s*0.55, s*0.55, col)
    poly([(cx-s*0.95, cy-s*0.05), (cx+s*0.95, cy-s*0.05), (cx, cy+s*1.05)], col)

# ---------- room ----------
rect(0, 0, W, 560, WALL)
for x in range(0, W, 128):            # subtle wall panels
    rect(x, 0, x+4, 560, WALL2)
rect(0, 560, W, H, FLOOR)
for y in range(560, H, 52):
    rect(0, y, W, y+4, FLOOR2)
for i in range(9):                    # floor boards
    capsule(i*130-40, 768, i*130+60, 560, 2, FLOOR2)

# moon window, upper left
rect(56, 48, 252, 252, INK)
rect(68, 60, 240, 240, C("27406e"))
ellipse(180, 112, 34, 34, YEL)
ellipse(198, 102, 30, 30, C("27406e"))
for sx, sy in [(96,92),(120,150),(88,196),(214,190),(150,214)]:
    star(sx, sy, 9, WHITE)
rect(148, 60, 160, 240, INK)
rect(68, 144, 240, 156, INK)
rect(44, 248, 264, 266, C("8a5a33"))

# hanging lamp glow over counter
capsule(842, 0, 842, 66, 4, INK)
poly([(786,118),(898,118),(866,64),(818,64)], RED)
poly([(786,118),(898,118),(890,132),(794,132)], INK)
for y in range(132, 470):
    half = 54 + (y-132)*0.55
    for x in range(int(842-half), int(842+half)):
        blend(x, y, YEL, 0.10)

# ---------- counter (right) ----------
rect(692, 452, 1024, 486, C("8a5a33"))          # countertop edge
rect(692, 452, 1024, 466, C("a9743f"))
rect(708, 486, 1024, 700, C("4f7d8c"))          # cabinets
for cx0 in (728, 868):
    rect(cx0, 512, cx0+124, 676, INK)
    rect(cx0+7, 519, cx0+117, 669, C("5d90a2"))
    ellipse(cx0+102, 594, 9, 9, YEL)
rect(708, 700, 1024, 716, INK)

# cookie jar on counter, lid off and held open by fate
ellipse(902, 452, 86, 14, C("000000"))          # shadow base (overdrawn below)
for y in range(300, 452):
    for x in range(824, 980):
        blend(x, y, GLASS, 0.55)
rect(824, 300, 980, 308, INK); rect(824, 444, 980, 452, INK)
rect(824, 300, 832, 452, INK); rect(972, 300, 980, 452, INK)
cookie(872, 404, 34); cookie(932, 396, 36); cookie(902, 350, 33)
cookie(862, 352, 28); cookie(944, 348, 27)
ellipse(902, 300, 80, 16, INK)
ellipse(902, 300, 72, 11, C("27406e"))          # dark jar mouth
# (the jar lid is in the dog's raised paw: he opened it himself)

# scattered cookies + crumbs on counter and floor
cookie(736, 438, 22)
for cx, cy, r in [(620,470,5),(760,462,4),(700,700,6),(780,724,5),(640,736,4),(860,712,5)]:
    ellipse(cx, cy, r, r*0.7, COOKIE)

# ---------- step stool (centre) ----------
# legs
capsule(548, 560, 528, 712, 11, INK); capsule(548, 560, 528, 712, 7, RED)
capsule(672, 560, 694, 712, 11, INK); capsule(672, 560, 694, 712, 7, RED)
capsule(560, 640, 668, 640, 9, INK);  capsule(560, 640, 668, 640, 5, RED)
# two steps
rect(516, 572, 706, 598, INK); rect(522, 576, 700, 592, C("e8b04c"))
rect(540, 500, 688, 524, INK); rect(546, 504, 682, 518, C("e8b04c"))

# ---------- raccoon on top step, reaching into jar ----------
# striped tail curling out to the left, clear of the sack
for i, (tx, ty, tr) in enumerate([(566,486,25),(532,510,23),(516,540,21),(528,568,18)]):
    outlined_ellipse(tx, ty, tr, tr*0.85, RAC_D if i % 2 else RAC_L, wdt=5)
# body leaning right toward jar
outlined_ellipse(632, 440, 62, 76, RAC, rot=-0.35)
outlined_ellipse(640, 460, 38, 50, RAC_L, rot=-0.35, wdt=3)
# hind feet planted on the top step
outlined_ellipse(590, 508, 30, 14, RAC_D)
outlined_ellipse(664, 510, 30, 14, RAC_D)
# loot sack on the lower step, cookies poking out
outlined_ellipse(548, 528, 38, 42, C("b08954"), rot=0.15)
ring(548, 492, 24, 11, 7, INK)
cookie(534, 488, 19); cookie(566, 484, 17)
# arm stretched up, paw deep into jar mouth
capsule(676, 404, 856, 306, 17, INK)
capsule(676, 404, 856, 306, 12, RAC)
ellipse(862, 304, 17, 14, RAC_D)
# other arm hugging a cookie to chest
capsule(606, 418, 574, 470, 16, INK)
capsule(606, 418, 574, 470, 11, RAC)
cookie(566, 480, 26)
# head: pointy ears, bandit mask, huge pleased grin
poly([(588,338),(600,284),(634,324)], INK)
poly([(594,332),(603,298),(626,324)], RAC)
poly([(668,324),(700,284),(708,340)], INK)
poly([(674,324),(696,298),(702,332)], RAC)
outlined_ellipse(648, 362, 62, 54, RAC)
outlined_ellipse(648, 384, 40, 30, RAC_L, wdt=3)
# mask band
ellipse(648, 354, 58, 24, RAC_D, rot=0.06)
ellipse(648, 332, 56, 26, RAC)                  # restore forehead
ellipse(648, 354, 58, 22, RAC_D, rot=0.06)
# delighted closed-arc eyes inside mask
ring(624, 356, 13, 11, 6, WHITE, a0=3.4, a1=6.0)
ring(674, 356, 13, 11, 6, WHITE, a0=3.4, a1=6.0)
# nose + open grin with cookie crumb
outlined_ellipse(648, 378, 13, 9, INK, wdt=2)
ellipse(648, 404, 24, 15, C("7a2e2e"))
rect(628, 390, 668, 400, WHITE)
ellipse(648, 412, 13, 7, PINK)
ellipse(678, 394, 6, 5, COOKIE)
# rosy cheek
ellipse(596, 388, 13, 8, PINK)

# ---------- the world's worst guard dog (left, huge, proud) ----------
# wagging tail low behind the legs, motion arcs at its tip
capsule(214, 610, 116, 648, 23, INK)
capsule(214, 610, 116, 648, 16, DOG)
ellipse(110, 650, 25, 19, DOG_L, rot=0.4)
ring(96, 636, 46, 36, 6, INK, a0=2.8, a1=4.4)
ring(84, 628, 68, 52, 6, INK, a0=2.9, a1=4.2)
# hind legs + big feet
capsule(268, 596, 252, 700, 34, INK); capsule(268, 596, 252, 700, 27, DOG)
capsule(392, 596, 416, 700, 34, INK); capsule(392, 596, 416, 700, 27, DOG)
outlined_ellipse(240, 716, 52, 22, DOG)
outlined_ellipse(434, 716, 52, 22, DOG)
for tx in (212, 240, 268, 406, 434, 462):
    capsule(tx, 706, tx, 724, 3, INK)
# round belly body
outlined_ellipse(332, 512, 128, 142, DOG, rot=0.08)
outlined_ellipse(348, 548, 84, 102, DOG_L, rot=0.08, wdt=3)
ellipse(268, 452, 34, 26, DOG_D, rot=0.5)       # spot
# arm 1: steadying the stool (paw planted on its lower step)
capsule(428, 500, 536, 580, 30, INK)
capsule(428, 500, 536, 580, 23, DOG)
outlined_ellipse(548, 586, 30, 24, DOG_L)
# arm 2: holding the cookie-jar lid aloft like a trophy he removed himself
capsule(252, 470, 152, 398, 30, INK)
capsule(252, 470, 152, 398, 23, DOG)
outlined_ellipse(140, 384, 32, 30, DOG_L)
outlined_ellipse(140, 338, 62, 24, RED, rot=-0.18)
ellipse(140, 322, 15, 11, INK)                  # lid knob in his paw's grip
ellipse(140, 318, 8, 5, C("6b4a3a"))
for fx in (118, 140, 162):
    ring(fx, 392, 11, 10, 4, INK, a0=3.3, a1=6.1)
# guard collar + star badge (the job he is failing)
ring(332, 398, 92, 34, 26, INK, a0=0.15, a1=3.0)
ring(332, 398, 92, 34, 17, RED, a0=0.15, a1=3.0)
star(332, 448, 30, YEL)
# floppy ears
outlined_ellipse(226, 268, 40, 88, DOG_D, rot=0.35)
outlined_ellipse(442, 268, 40, 88, DOG_D, rot=-0.35)
outlined_ellipse(232, 282, 20, 58, PINK, rot=0.35, wdt=3)
outlined_ellipse(436, 282, 20, 58, PINK, rot=-0.35, wdt=3)
# guard cap, worn jauntily, tilted
ellipse(334, 196, 118, 62, INK, rot=-0.10)
ellipse(334, 190, 112, 57, BLUE, rot=-0.10)
ellipse(400, 232, 78, 18, INK, rot=-0.10)       # brim
ellipse(400, 228, 72, 14, C("2c4f7c"), rot=-0.10)
star(300, 176, 20, YEL)
# big dopey head
outlined_ellipse(334, 300, 116, 102, DOG)
ellipse(404, 262, 38, 30, DOG_D, rot=-0.4)       # eye patch spot
# blissful closed eyes (happy arcs), raised brows
ring(282, 292, 24, 19, 9, INK, a0=3.35, a1=6.05)
ring(388, 292, 24, 19, 9, INK, a0=3.35, a1=6.05)
ring(282, 258, 26, 15, 7, INK, a0=3.5, a1=5.9)
ring(388, 258, 26, 15, 7, INK, a0=3.5, a1=5.9)
# muzzle, nose, enormous grin, tongue lolling
outlined_ellipse(334, 356, 66, 48, DOG_L, wdt=4)
outlined_ellipse(334, 330, 30, 21, INK, wdt=3)
ellipse(322, 322, 10, 6, WHITE)
ellipse(334, 388, 42, 26, C("7a2e2e"))
rect(298, 368, 370, 380, WHITE)
ellipse(360, 414, 24, 30, PINK, rot=0.25)       # tongue
ring(360, 414, 24, 30, 5, INK, rot=0.25, a0=0.2, a1=3.4)
capsule(360, 392, 366, 432, 3, C("d96a8a"))
ellipse(240, 350, 20, 13, PINK)                 # cheeks
ellipse(428, 350, 20, 13, PINK)
# hearts of pure friendship
heart(486, 250, 20, PINK)
heart(528, 196, 14, RED)
heart(150, 250, 13, PINK)

# ignored empty dog bowl, foreground
poly([(56,700),(196,700),(172,748),(80,748)], INK)
poly([(64,704),(188,704),(168,742),(84,742)], RED)
ellipse(126, 702, 66, 13, C("8c2f2c"))

def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        write_png(out)
    except OSError:
        write_png("entry.png")
