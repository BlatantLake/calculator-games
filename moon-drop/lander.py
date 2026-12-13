# MOON DROP (fx-CG100) </> 4/6: turn  ^/8 (hold): engine  7/9: engine + turn  DEL: pause (in menu: quit)  x: black screen
from casioplot import *
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from math import sqrt, sin, cos, pi
from random import randint, random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("^ 8", "engine (hold)"), ("< > 4 6", "turn the lander"), ("7 9", "engine + turn"), ("OK EXE", "pick"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Land upright on a flat pad,", "slow enough: X 2.0, Y 3.0."); PACE, TICK = 0.13, 0.02  # waits in play and key loops were tuned when sleep() ran 0.13x real time; TICK: the wait after each frame of play (x PACE): raise it to slow the game
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
W, H, G0, TH, SV, SH, U = 384, 192, 0.0025, 0.008, 0.15, 0.1, 20  # screen; gravity, engine; safe speed down, sideways; speed shown x U
PX, PW, BOT, ROW, CEIL = 188, 188, 182, 82, 22  # menus: panel x and width, window bottom, top button row; lander's highest y
OK, BACK, UP, LEFT, RIGHT = (95, 24), (64, 22), (14, 62, 61, 63), (23, 71, 61), (25, 73, 63)  # 7 (61), 9 (63): engine + turn
DT, PADS = (0, 0.75, 0, 1.8), ((1, 18), (2, 13), (3, 10), (5, 8))  # how far a frame moves the game on at zoom 1 and 3 (zoomed-in frames draw a 4x bigger lander and repaint when the view follows it); pads: points multiplier, width
WHITE, YELLOW, ORANGE, RED = (255, 255, 255), (255, 220, 0), (255, 140, 0), (235, 50, 50)
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("080a18 c8c8d2 5a5c69 3c3e48 ffffff dcdce6", "ffffff 786e64 ffffff aaa096 c8beb4 5a5046", "1a120c d2aa78 5a3c28 3c2818 ffe6b4 f0dcc8", "0a140e a0c8a0 2c4632 1e3224 e6ffe6 dcf0dc", "04121e 8cc8dc 1e465a 143241 d2f5ff e6f8ff",
    "fff4f8 c8326e f0b4cc e696b4 f0c8d8 782850", "1e0e24 ffb478 5a2846 3c1a32 ffdcc8 ffe8dc", "000000 50ff78 0c2810 1e5a28 50ff78 b4ff3c", "000000 c8c8c8 3c3c3c 6e6e6e ffffff e6e6e6")  # own colours: sky, surface, rock, dust, star, lander
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, SKY, SURF, ROCK, DUST, STAR, BODY, SEL; th, t = n, (COMMON[n] + " " + THEMES[n]).split()
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, SKY, SURF, ROCK, DUST, STAR, BODY) = t[0], [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]; SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # SEL: text on a picked item
set_theme(0)
ground, pad, stars, fuel, score = [0] * W, [0] * W, {}, [1000], [0, 0, 0]  # on screen: pad multiplier or 0; score: this game, best, last
wg, wpad, Z, OX, OY = [0.0] * W, [0] * W, 1, 0.0, 0.0  # the world's ground and pads; zoom and the view's top left corner in the world
SHAPE = ("  bbb  ", " bwwwb ", " bbbbb ", " lllll ", " l   l ", "l     l")
def fl(v): return int(v + 100) - 100  # round down, negatives too
def turned(z):  # the lander at size z, turned -90 to 90 degrees in 15 degree steps: (dx, dy, part) for each pixel
    R, n = [], int(5 * z)  # n: how far a turned pixel can reach from the centre
    for a in range(-6, 7):
        c, s = cos(a * pi / 12) / z, sin(a * pi / 12) / z  # each pixel takes the colour of the shape's pixel that turns onto it
        R.append([(i, j, SHAPE[r][q]) for j in range(-n, n + 1) for i in range(-n, n + 1)
                  for q, r in [(fl(i * c + j * s + 3.5), fl(-i * s + j * c + 3))] if 0 <= q < 7 and 0 <= r < 6 and SHAPE[r][q] != " "])
    return R
ROT = (0, turned(1), 0, turned(2))  # full size far away (zoom 1), bigger close up (zoom 3)
FY = [ROT[z] and max([j for i, j, c in ROT[z][6]]) for z in range(4)]  # upright: feet's row, how far they reach either side
FOOT = [ROT[z] and max([abs(i) for i, j, c in ROT[z][6] if j == FY[z]]) for z in range(4)]
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def disc(cx, cy, r, c):
    for y in range(max(0, cy - r), min(H, cy + r + 1)): w = int(sqrt(r * r - (y - cy) ** 2)); rect(cx - w, y, 2 * w + 1, 1, c)
def make_terrain(v=1):  # jagged hills, a pad in each quarter of the world (wide x1 to narrow x5), seen whole if v
    p, m, h = [0] * (W // 6 + 2), [0, 1, 2, 3], randint(100, 170)
    for i in range(len(p)):  # wander up and down, bouncing back off the highest and lowest heights
        h += randint(-9, 9) + (randint(-25, 25) if randint(0, 5) == 0 else 0)
        h = p[i] = 120 - h if h < 60 else 368 - h if h > 184 else h
    for x in range(W):
        a = p[x // 6]; wg[x], wpad[x] = a + (p[x // 6 + 1] - a) * (x % 6) / 6.0, 0
    for i in range(4):
        k, w = PADS[m.pop(randint(0, len(m) - 1))]; x0 = 96 * i + randint(6, 90 - w); h = wg[x0 + w // 2]
        for x in range(x0, x0 + w): wg[x], wpad[x] = h, k
    if v: view(1)
def tgt(z, cx, cy): return min(W - W / z, max(0.0, cx - W / 2 / z)), min(H - H / z, max(0.0, cy - 0.7 * H / z))  # view corner
def view(z, cx=0.0, cy=0.0):  # look at the world at zoom z (1: all of it, 3: around cx, cy): sets the screen's ground, pads, stars
    global Z, OX, OY; Z = z; OX, OY = tgt(z, cx, cy)
    for X in range(W):
        f = OX + (X + 0.5) / z; i = int(f); j = min(W - 1, i + 1)
        ground[X], pad[X] = int((wg[i] + (wg[j] - wg[i]) * (f - i) - OY) * z), wpad[i] if wpad[i] == wpad[j] else 0
    stars.clear()
    for i in range(45):
        x = randint(0, W - 1)
        if ground[x] > CEIL + 8: stars[(x, randint(CEIL, ground[x] - 8))] = 1
def gc(x, y):  # the scene's colour at x, y
    g = ground[x]
    return (STAR if (x, y) in stars else SKY) if y < g else (ACCENT if pad[x] else SURF) if y < g + 2 else DUST if (x + y) % 6 == 0 else ROCK
def down(a, b, t, L, c):  # rows t to L[x]-1 of columns a to b-1, as rectangles: the part all of them share, then each half
    if b - a < 8:
        for x in range(a, b): rect(x, t, 1, L[x] - t, c)
    else: m = min(L[a:b]); rect(a, t, b - a, m - t, c); down(a, (a + b) // 2, m, L, c); down((a + b) // 2, b, m, L, c)
def up(a, b, L, e, c):  # rows L[x] to e-1 of columns a to b-1, the same way
    if b - a < 8:
        for x in range(a, b): rect(x, L[x], 1, e - L[x], c)
    else: m = max(L[a:b]); rect(a, m, b - a, e - m, c); up(a, (a + b) // 2, L, m, c); up((a + b) // 2, b, L, m, c)
def scene(a, b, t, e, sp=set_pixel):  # paint columns a to b-1, rows t to e-1, just after clear_screen (white needs no painting)
    if SKY != WHITE: rect(a, t, b - a, e - t, SKY) if ROCK != WHITE else down(a, b, t, [min(e, max(t, g)) for g in ground], SKY)  # (all sky, quicker, when rock goes over its bottom)
    if ROCK != WHITE: up(a, b, [min(e, max(t, g + 2)) for g in ground], e, ROCK)
    for x in range(a, b):
        g = ground[x]; c = ACCENT if pad[x] else SURF
        for y in range(max(t, g), min(e, g + 2)): sp(x, y, c)
        g = max(t, g + 2)
        for y in range(g + (-x - g) % 6, e, 6): sp(x, y, DUST)
    for x, y in stars:
        if a <= x < b and t <= y < e: sp(x, y, STAR)
def labels():  # x1 to x5 under each pad; LB: where they are, to wipe them later
    global LB; x, f, LB = 0, FM["small"], []
    while x < W:
        e = x + 1
        while pad[x] and e < W and pad[e] == pad[x]: e += 1
        if pad[x]:
            s = "x%d" % pad[x]; w = tw(s, "small"); ctext((x + e) // 2, ground[x] + 4, s, TEXT, "small")
            LB.append(((x + e) // 2 - w // 2 - 1, ground[x] + 3 + f[1], w + 2, f[2] + 2))
        x = e
def sprite(x, y, k, on):  # the lander's pixels at x, y turned to ROT[Z][k]; on: the engine is firing
    C, d = {"b": RED if fuel[0] < 150 else BODY, "w": ACCENT, "l": DIM}, {}  # turns red when fuel is low
    for i, j, c in ROT[Z][k]: d[(x + i, y + j)] = C[c]
    a = (k - 6) * pi / 12; c, s = cos(a), sin(a)
    for j in range(Z, Z + (2 + 3 * Z + randint(0, 1)) * on):  # the flame, out of the bottom, stopping at the ground
        i, n = x + fl(-j * s + 0.5), y + fl(j * c + 0.5)
        if i < 0 or i >= W or n >= ground[i]: break
        d[(i, n)] = YELLOW if j < 2 * Z else ORANGE
    return d
def put(d, sp=set_pixel):
    for p in d: sp(p[0], p[1], d[p])
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6); rbox(x, 34, w, ROW - 38, PANEL); ctext(x + w // 2, 38, label, DIM, "small"); ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # moon window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT); g = min(ground[88:101]); put(sprite(94, max(24, g - 40), 7, 1))
    for x, y, w, h in ((0, 0, W, 10), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, W - 180, BOT - 10)):  # (one big block is quicker than strips round the boxes)
        rect(x, y, w, h, BG)  # BG around the window and all over the panel: its boxes all go on top, leaving BG in their round corners
    for j, k in ((0, 2), (1, 1), (170, 1), (171, 2)): rect(8, 10 + j, k, 1, BG); rect(180 - k, 10 + j, k, 1, BG)  # the window's round corners
    ctext(PX + PW // 2, 6, "MOON DROP", TEXT, fit("MOON DROP", PW)); stat(0, la, a); stat(1, lb, b)
def status(s, c, r):  # one line of info on row r, in a hollow box the shape of a button
    y, d = ROW + r * 26, mix(DIM, BG, 0.5); rect(PX - 4, y, W - PX + 4, 22, BG); rect(PX + 2, y, PW - 4, 1, d); rect(PX + 2, y + 21, PW - 4, 1, d)  # the outline: top, bottom, then each side
    for i, a, e in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, e - a, d); rect(PX + PW - 1 - i, y + a, 1, e - a, d)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def rd(): k = getkey(); k and sleep(HELD); return k  # read the keys; on the calculator a key down reads faster than none, so wait the difference (HELD)
def press(ok, k=0, n=0):  # wait for a new press of one of the ok keys
    if AGAIN[0]: return ok[0]  # drawing the screen again after the killswitch: no wait
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02 * PACE)  # up 4 reads in a row: keys bounce
    while k not in ok: k = getkey()
    return k
def item(y, s, on): rbox(PX, y, PW, 22, ACCENT if on else PANEL); ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the valley window
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0); sel = (sel + (1 if k in (34, 82) else -1)) % len(items); item(y0 + sel * 26, items[sel], 1)
def controls():  # each key as keycaps with what it does beside it, then tips
    f, z = FM["small"], "small"  # the panel box covers the old menu, all but BG corners
    def sw(s): return 0, tw(s, z) - 1  # (left, width) of the ink of s
    if "K" not in FM: FM["K"] = [([(k, sw(k)) for k in s.split()], a, sw(a)) for s, a in KEYS], [(t, sw(t)) for t in TIPS]
    K, T = FM["K"]; kw = max(sum(w + 11 for k, (l, w) in r) for r, a, b in K); x = x0 = PX + (PW - kw - 6 - max(b[1] for r, a, b in K)) // 2  # a cap is ink + 8 wide, then a gap of 3; centre the whole block
    rbox(PX, 34, PW, BOT - 34, PANEL); c, m = mix(PANEL, TEXT, 0.15), (14 - f[2]) // 2 - f[1]; y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2
    for r, a, (l, w) in K:
        for k, (kl, kw2) in r:
            rbox(x, y, kw2 + 8, 16, mix(c, (0, 0, 0), 0.4)); rbox(x, y, kw2 + 8, 14, c)  # darker bottom edge
            draw_string(x + 4 - kl, y + m, k, ACCENT, z); x += kw2 + 11
        draw_string(x0 + kw + 6 - l, y + m, a, TEXT, z); x, y = x0, y + 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(T)): draw_string(PX + (PW - T[i][1][1]) // 2 - T[i][1][0], y + 5 + 14 * i, T[i][0], DIM, z)
    show_screen(); press(OK + BACK)
def widget(i, v, wid):  # top left: speed sideways, top right: speed up/down
    s, c = "%s %.1f %s" % ("XY"[i], min(99.9, abs(v) * U), ("<>", "^v")[i][v > 0] if abs(v) >= 0.005 else "-"), TEXT
    if not wid[i] or wid[i][:2] != (s, c):  # paint the box once, then just over the old text
        if "B" not in FM: FM["B"] = tw("X 88.8 >", "small") + 8  # box just wide enough for the widest reading
        b, f = FM["B"], FM["small"]; x, y = 6 + i * (W - b - 8), 2 + (12 - f[2]) // 2 - f[1]
        if wid[i]: rect(x - 1, y + f[1] - 1, wid[i][2] + 2, f[2] + 2, PANEL, 1)  # (pixels: quick strips would change the pace)
        else: rbox(x - 4, 2, b, 12, PANEL)
        draw_string(x, y, s, c, "small"); wid[i] = (s, c, tw(s, "small"))
def shift(z, cx, cy, old, wid, sp=set_pixel):  # change the view, repainting only what moves: sky and rock stay put
    og, st = ground[:], list(stars) + list(old); view(z, cx, cy)
    if TL and sum([abs(og[x] - ground[x]) for x in range(W)]) > 6000: return redraw(wid)  # most of it moved: quicker to paint it all
    for x in range(W):
        a, g = og[x], ground[x]
        if g > a:  # the ground fell: sky where it was
            for y in range(max(0, a), min(H, g)): sp(x, y, SKY)
        else:  # it rose: rock where the sky was
            for y in range(max(0, g + 2), min(H, a + 2)): sp(x, y, DUST if (x + y) % 6 == 0 else ROCK)
        c = ACCENT if pad[x] else SURF
        for y in range(max(0, g), min(H, g + 2)): sp(x, y, c)
    for x0, y0, w, h in LB:  # the old pad labels
        for x in range(max(0, x0), min(W, x0 + w)):
            for y in range(max(0, y0), min(H, y0 + h)): sp(x, y, gc(x, y))
    for p in st:  # the old stars and lander
        if 0 <= p[0] < W: sp(p[0], p[1], gc(p[0], p[1]))
    for p in stars: sp(p[0], p[1], STAR)
    labels()
def redraw(wid): clear_screen(); scene(0, W, 0, H); labels(); wid[0] = wid[1] = 0
def fly(lv):  # one landing; returns points (0: crashed, -1: quit to the menu) and what happened
    make_terrain(); wid = [0, 0]; again = keep(lambda: (redraw(wid), put(old), widget(0, vx, wid), widget(1, vy, wid)), 1)  # again: the screen as it is now; x, y: world position; ang: degrees, + leans right
    x, y, vx, vy, g, old, f, sp, ang = W / 2 + randint(-120, 120), CEIL + 4.0, (random() - 0.5) * 0.5, 0.0, G0 * (1 + 0.1 * lv), {}, 0, set_pixel, 0.0; again()
    while True:
        k = rd()
        if k in BACK:
            if pause(): return -1, ""
            again()
        d = DT[Z]  # zoomed-in frames take longer to draw, so each one moves the game on further
        ang = max(-90.0, min(90.0, ang + 5 * d * ((k in RIGHT) - (k in LEFT))))
        on = k in UP and fuel[0] > 0; a, fuel[0] = ang * pi / 180, max(0, fuel[0] - 1.5 * on * d)
        vx += sin(a) * TH * on * d; vy += (g - cos(a) * TH * on) * d; x += vx * d; y += vy * d
        cut = x < 7 or x > W - 8  # off the edge: cut to a new stretch of moon, coming in from the other side
        if cut: make_terrain(0); x = W - 9.0 if x < 7 else 8.0; y = min(y, min(wg[int(x) - 6:int(x) + 7]) - 20.0)
        if y < CEIL: y, vy = float(CEIL), max(0.0, vy)
        gy = wg[int(x)]  # zoom in close to the ground, back out high up, and follow the lander while zoomed in
        if Z == 3: ox, oy = tgt(3, x, gy)  # where the view would go (it can't move past the world's ends)
        if cut or Z == 1 and gy - y < 30 or Z == 3 and (gy - y > 40 or abs(ox - OX) > 1 and not 40 < (x - OX) * 3 < W - 40
                                                      or abs(oy - OY) > 1 and not 12 < (y - OY) * 3 < H - 12):
            shift(3 if gy - y < 40 else 1, x, gy, old, wid); old, wid[0], wid[1] = {}, 0, 0; widget(0, vx, wid); widget(1, vy, wid)
        ix, iy, r = int((x - OX) * Z + 0.5), int((y - OY) * Z + 0.5), int(ang / 15 + 6.5)
        new = sprite(ix, iy, r, on); down = [p for p in new if p[1] >= ground[p[0]] and new[p] not in (YELLOW, ORANGE)]
        if down: new = sprite(ix, iy, r, 0)
        for p in old:
            if p not in new: sp(p[0], p[1], gc(p[0], p[1]))
        for p in new:
            if old.get(p) != new[p]: sp(p[0], p[1], new[p])
        old, f = new, f + 1
        if f % 2 or down: widget(f // 2 % 2, (vx, vy)[f // 2 % 2], wid)  # one widget every other frame: drawing is slow
        if down:
            widget(0, vx, wid); widget(1, vy, wid); e = FOOT[Z]; p = pad[ix - e]
            if p and r == 6 and min(pad[ix - e:ix + e + 1]) == p == max(pad[ix - e:ix + e + 1]) and vy <= SV and abs(vx) <= SH:
                for q in old: sp(q[0], q[1], gc(q[0], q[1]))
                old = sprite(ix, ground[ix] - FY[Z] - 1, 6, 0); put(old); show_screen()  # stand it on the pad
                return p * (50 + int(fuel[0]) // 20 + int((SV - vy) * 400)), "x%d" % p
            for r, c in ((3, YELLOW), (6, ORANGE), (10, RED), (10, YELLOW), (6, ORANGE)): disc(ix, iy, r * min(Z, 2) // 2 + 1, c); show_screen(); sleep(0.05)
            return 0, ("Too fast down: %.1f" % (vy * U) if vy > SV else "Too fast sideways: %.1f" % abs(vx * U) if abs(vx) > SH
                       else "Not upright: leaning %d" % abs(int(ang)) if r != 6 else "Not on a pad!" if not max(pad[ix - e:ix + e + 1]) else "Not flat: you hit the edge")
        show_screen(); sleep(TICK * PACE)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], "%d%%" % int(fuel[0] // 10), "SCORE", "FUEL"); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def play():  # one game: land again and again until you crash; True to play again
    score[0], fuel[0], lv = 0, 1000, 0
    while True:
        pts, why = fly(lv)
        if pts < 0: return False
        if not pts: break
        score[0] += pts; lv += 1; fuel[0] = min(1000, fuel[0] + 300)
        def note():  # the landing message in a box in the middle
            m, f = FM["medium"], FM["small"]; h = 66 - m[2] - 2 * f[2]; g, t = h // 4, (H - 66) // 2; y = t + (h - 2 * g) // 2 - g; rbox(W // 2 - 90, t, 180, 66, PANEL)
            for i in range(3):  # the three lines' ink evenly spaced in the box
                z = (m, f, f)[i]; y += g; ctext(W // 2, y - z[1], ("LANDED ON " + why + "!", "+%d  (score %d)" % (pts, score[0]), "OK: next landing")[i],
                                           (ACCENT, TEXT, DIM)[i], "small" if i else "medium"); y += z[2]
        keep(note)(); show_screen(); press(OK + BACK)
    score[1], score[2] = max(score[1], score[0]), score[0]; hud(score[0], score[1], "SCORE", "BEST"); status("CRASHED!", ACCENT, 0); status(why, TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel = 0; make_terrain()
    while True:
        hud(score[1], score[2], "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            while play(): pass
            make_terrain()
KILL, LOG, AGAIN, OFF = 74, [], [0, 0], [0]  # killswitch: the x key blacks out the screen until it's pressed again; LOG: (function, slot, arguments) of the calls that drew the screen; AGAIN: redrawing, in a logged call; OFF: reads left till it's let go
def keep(f, new=0, slot=lambda a: 0, re=0):  # log f's calls, to draw the screen again after the killswitch (with re instead, if given); new: f paints the whole screen, so the log starts over
    r = re or f
    def g(*a):  # a call in the same slot as an earlier one paints over it: only the later one is kept; calls made inside it aren't logged
        if max(AGAIN): return f(*a)
        s = slot(a); LOG[:] = [] if new else [e for e in LOG if e[0] != r or e[1] != s]; LOG.append((r, s, a)); AGAIN[1] = 1; v = f(*a); AGAIN[1] = 0; return v
    return g
def getkey(gk=getkey):  # read the keys; the killswitch is handled here, so the game never sees it
    k, on, n = gk(), 0, 0; k, on, OFF[0] = (KILL, 2, 0) if k == 12 and hub and hub.go and hub.go(__name__) else (k, on, OFF[0])  # HOME (12): the home screen, if it opened this game; back here, draw it all again
    if OFF[0]: OFF[0] = 4 if k == KILL else OFF[0] - 1  # still held from bringing the screen back: ignored until 4 reads without it (keys bounce)
    if k != KILL or OFF[0]: return 0 if k == KILL else k
    rect(0, 0, W, H, (0, 0, 0)); show_screen()
    while on < 2: n = n + 1 if (gk() == KILL) == (on == 1) else 0; on, n = (on + 1, 0) if n > 3 else (on, n); sleep(0.02 * PACE)  # let go, then press it again (4 reads in a row: keys bounce)
    OFF[0] = 4; AGAIN[0] = 1; [f(*a) for f, s, a in LOG]; AGAIN[0] = 0; show_screen(); return 0  # draw the screen again at once
hud, status, item, controls = keep(hud, 1), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
