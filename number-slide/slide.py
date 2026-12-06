# NUMBER SLIDE (fx-CG100) arrows or 4/6/8/2: slide  OK/EXE: pick  DEL: pause (in menu: quit)
from casioplot import *
from random import randint, random
def sleep(s):  # the calculator has no time module, so count instead: it loops ~115000 times a second (measured)
    for i in range(int(s * 115000)): pass
def _ink(x, y): return sum(get_pixel(x, y)) < 600
FM, AW, TL, C = {}, {}, 0, (40, 170, 60)  # font -> (digit width, ink top, ink height, 0) and each character's width, measured once
for z in ("small", "medium", "large"):
    clear_screen(); draw_string(0, 0, "8", (0, 0, 0), z); x = 40
    while x and not [y for y in range(32) if _ink(x, y)]: x -= 1  # the 8's last inked column
    t = [y for y in range(32) if [i for i in range(x + 1) if _ink(i, y)]]; r, A = [y for y in t if _ink(x, y)][0], {}
    for c in [chr(i) for i in range(32, 127)]:  # c's width: how far it pushes an 8 drawn after it (row r has ink at its end)
        draw_string(0, 0, c + "8", (0, 0, 0), z); i = 3 * x + 6
        while i > x and not _ink(i, r): i -= 1
        A[c] = i - x; draw_string(0, 0, c + "8", (255, 255, 255), z)  # (drawn again in white to wipe it)
    AW[z], FM[z] = A, (A["8"], t[0], t[-1] - t[0] + 1, 0)
    for ch in "-_|":  # TL: a character whose ink is one solid block, so a string of them paints a strip in one go
        n = AW[z][ch]; clear_screen(); w = sum(get_pixel(383, 0)); set_pixel(383, 191, C); q = tuple(get_pixel(383, 191)); draw_string(0, 0, ch, C, z)
        P = [(x, y) for y in range(32) for x in range(n + 8) if sum(get_pixel(x, y)) != w]; X, Y = [p[0] for p in P], [p[1] for p in P]
        if P and len(P) == (max(X) - min(X) + 1) * (max(Y) - min(Y) + 1) and max(X) - min(X) < n and not [p for p in P if tuple(get_pixel(p[0], p[1])) != q]:
            L, t = max(X) - min(X) + 1, max(Y) - min(Y) + 1; O = list(range(0, n - L, L)) + [n - L]; k = (len(O) + 1) * 768 // t + 384 * min(Y)  # O: passes to cover gaps; k: cost
            TL = TL if TL and TL[8] <= k else (ch, z, min(X), n, min(Y), t, O, L, k)
def tw(s, z): A = AW[z]; return sum([A.get(c, A["M"]) for c in s])
KEYS = (("< > ^ v", "slide tiles"), ("4 6 8 2", "slide tiles"), ("OK EXE", "choose"),
        ("DEL", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Equal tiles join: 2+2 is 4", "Each join adds its value", "to your score. Make 2048!")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
def rect(x, y, w, h, c, px=0):  # strips of TL's character (char, font, ink left, width, ink top, rows, passes, ink width) where they fit, pixels for the rest (or px: all)
    x, y, e, f = max(0, x), max(0, y), min(384, x + w), min(192, y + h)
    if TL and not px and e - max(x, TL[2]) >= TL[3] and f - max(y, TL[4]) >= TL[5]:
        s, z, a, n, o, t, O, L, k = TL; rect(x, y, a - x, f - y, c, 1); x = max(x, a)  # (a string can't start left of the screen)
        m = (e - x) // n; D = [(x - a + d, s * m) for d in O] + [(i - a, s) for i in range(e - L, x + m * n - L, -L)]  # whole strings, then the end
        for j in list(range(max(y, o), f - t, t)) + [f - t]:
            for d, S in D: draw_string(d, j - o, S, c, z)
        f = max(y, o)
    sp, r = set_pixel, range(x, e)  # a local name is faster to call
    for j in range(y, f):
        for i in r: sp(i, j, c)
# ===================== game (same as PC) =====================
W, H = 384, 192
TS, GAP, BX, BY = 36, 4, 10, 14
PX, PW, BOT = 188, 188, BY + 4 * TS + 5 * GAP  # panel left and width, bottom of the board
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("2e365a 3c466e 181c30 ecf0fc 46c8c8 50a0f0 5f73f5 875feb b455dc e14baf f55578 fa7850 faa537 f5d23c a0e64b f0f2fc",
    "beb0a0 d2c6b8 322820 ffffff ecdec4 e8cea0 f0b46e f2965a f07850 e85a50 d64664 b43c78 8c3c8c 6446a0 3c5aaa 28283c",  # own colours: FRAME, EMPTY, INK, LITE (text), tiles 2 to 4096+
    "5a402c 4a3628 281e14 fff0dc f0dcb4 e6c896 dcaa6e d28c50 c86e3c b4503c a03c3c 8c3c50 6e3c5a 5a465a 3c3c46 ffbe46",
    "284230 36563e 142218 e6f5e8 78c878 329664 288278 326e96 50963c a0c83c c8d246 e6be3c f09632 c85a28 d2463c f5f5dc",
    "1e4660 1a3c52 06182a e0f4fa c8f0f0 96e6e6 64d2dc 3cb4d2 3c96d2 3c78c8 5064c8 7850c8 a050b4 c8509b f0647d fff08c",
    "ecb4c8 f6cedc 461432 ffffff ffbed2 faa0be f082b4 c85aaa a05ac8 7864dc 5078dc 5abee6 5ad2be 78dc8c fac850 782850",
    "5a2d50 4a2442 1e0e24 ffe8dc ffdcb4 ffc88c ffb46e ff9650 ff7850 f05a5a dc4678 be3c8c 963ca0 6e46aa 4a50b4 ffe08c",
    "145a1e 0c2810 000000 50ff78 0c3c14 145a1e 1e6e28 1e8232 2ea043 46be55 64dc69 8cf080 b4ff3c dcffa0 f0ffd2 ffffff",
    "303030 404040 101010 f0f0f0 5a5a5a 696969 787878 878787 969696 a5a5a5 b4b4b4 c3c3c3 d2d2d2 e1e1e1 f0f0f0 ffffff")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, FRAME, PANEL, TEXT, DIM, ACCENT, BAD, INK, LITE, PAL, EPAL, DARKTXT, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FRAME, e, INK, LITE), T = t[0], c[:10], c[10:]
    PAL = [(c, mix(c, (255, 255, 255), 0.35), mix(c, (0, 0, 0), 0.3)) for c in T]
    EPAL = (e, mix(e, (0, 0, 0), 0.3), e)  # dark top edge: looks sunken
    DARKTXT = [i for i in range(12) if 2 * T[i][0] + 5 * T[i][1] + T[i][2] > 1300]  # tiles light enough to need INK numbers
    SEL = INK if sum(ACCENT) > 450 else LITE  # text on a picked menu item
set_theme(0)
drawn = [-1] * 20  # value on each tile shown, then the labels and numbers in the 2 stat boxes
rows = [[r * 4 + c for c in range(4)] for r in range(4)]
cols = [[r * 4 + c for r in range(4)] for c in range(4)]
LINES = (rows, [[x[3 - i] for i in range(4)] for x in rows], cols, [[x[3 - i] for i in range(4)] for x in cols])
DIRS = {23: 0, 71: 0, 25: 1, 73: 1, 14: 2, 62: 2, 34: 3, 82: 3}
BACK = (64, 22)  # DEL and back keys
OK = (95, 24)    # EXE and OK
def corner(j, h): return 2 if j == 0 or j == h - 1 else (1 if j == 1 or j == h - 2 else 0)
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z):
    draw_string(cx - tw(s, z) // 2, y, s, c, z)
def tile(i, v):
    x, y, n, t = BX + GAP + (i % 4) * (TS + GAP), BY + GAP + (i // 4) * (TS + GAP), 0, v
    while t > 2: t >>= 1; n += 1
    n = min(n, len(PAL) - 1)
    c, hi, lo = PAL[n] if v else EPAL
    rect(x, y + 2, TS, TS - 5, c); rect(x + 2, y, TS - 4, 2, hi); rect(x + 2, y + TS - 3, TS - 4, 3, lo)  # light top, dark bottom: their middles, then
    for i, a, b, e in ((1, 1, 2, hi), (0, TS - 3, TS - 2, lo), (1, TS - 3, TS - 1, lo)): rect(x + i, y + a, 1, b - a, e); rect(x + TS - 1 - i, y + a, 1, b - a, e)  # each side
    if v:
        s = str(v); z = fit(s, TS - 5)
        tx, ty = x + (TS - tw(s, z)) // 2, y + (TS - FM[z][2]) // 2 - FM[z][1] - 1
        draw_string(tx + 1, ty + 1, s, lo, z)
        draw_string(tx, ty, s, INK if n in DARKTXT else LITE, z)
def show_grid(g):
    for i in range(16):
        if drawn[i] != g[i]:
            tile(i, g[i])
            drawn[i] = g[i]
def scene():  # background and board frame; tiles (with the frame in their round corners) and boxes go on top
    s = 4 * TS + 5 * GAP
    rect(0, 0, PX - 4, BY + 2, BG); rect(0, BY + s - 2, PX - 4, H - BY - s + 2, BG)
    rect(0, BY, BX, s, BG); rect(BX + s, BY, PX - 4 - BX - s, s, BG)
    rbox(BX, BY, s, s, FRAME)
    back(0, H)
    for i in range(20): drawn[i] = -1
def back(y0, y1):  # panel background, except inside the stat boxes and the 4 rows of boxes; rows alike go in one block
    w, R = (PW - 6) // 2, []
    for y in range(y0, y1):
        e = (PX - 4, W)
        if 34 <= y < ROW - 4:
            k = corner(y - 34, ROW - 38)
            e = (PX - 4, PX + k, PX + w - k, PX + w + 6 + k, PX + PW - k, W)
        elif ROW <= y < BOT and (y - ROW) % 26 < 22:
            k = corner((y - ROW) % 26, 22)
            e = (PX - 4, PX + k, PX + PW - k, W)
        if R and R[-1][2] == e: R[-1][1] += 1
        else: R.append([y, 1, e])
    for y, n, e in R:
        for a in range(0, len(e), 2): rect(e[a], y, e[a + 1] - e[a], n, BG)
def clear_panel(y): rect(PX, y, PW, BOT - y, BG)  # boxes from y down; around them is background already
def stat(k, label, val):  # box with a label and a number; only what changed is redrawn
    w, s, o = (PW - 6) // 2, str(val), drawn[18 + k]
    x = PX + k * (w + 6)
    if drawn[16 + k] != label:
        rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
        ctext(x + w // 2, 37, label, DIM, "small")
        drawn[16 + k] = label
    elif o == s: return
    else:  # paint out the old number only: its ink is inside its width and the font's ink rows
        z = "medium" if tw(o, "medium") < w - 6 else "small"
        a = x + w // 2 - tw(o, z) // 2
        rect(max(x, a - 3), 53, min(x + w, a + tw(o, z) + 3) - max(x, a - 3), min(ROW - 6, 55 + FM[z][1] + FM[z][2]) - 53, PANEL)
    ctext(x + w // 2, 53, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
    drawn[18 + k] = s
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
def label(y, h):  # hollow box the shape of a button: shows info, can't be picked
    c = mix(DIM, BG, 0.5); rect(PX + 2, y + 1, PW - 4, h - 2, BG); rect(PX + 2, y, PW - 4, 1, c); rect(PX + 2, y + h - 1, PW - 4, 1, c)  # inside, top, bottom
    for a, b, i, e in ((2, h - 2, 1, BG), (2, h - 2, 0, c), (1, 2, 1, c), (h - 2, h - 1, 1, c)): rect(PX + i, y + a, 1, b - a, e); rect(PX + PW - 1 - i, y + a, 1, b - a, e)
def status(s, c, r=0):  # one line of info in a box on row r
    y = ROW + r * 26
    label(y, 22)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def msg(a, b, c):  # two lines of info filling rows 1 to 3, down to the board's bottom
    y = ROW + 26
    label(y, 74)
    y += (74 - FM["small"][2]) // 2 - FM["small"][1]
    ctext(PX + PW // 2, y - 9, a, c, "small")
    ctext(PX + PW // 2, y + 9, b, DIM, "small")
def press(ok, k=0, n=0):
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02 * PACE)  # up 4 reads in a row: keys bounce
    while k not in ok: k = getkey()
    return k
def item(y, s, on):
    rbox(PX, y, PW, 22, ACCENT if on else PANEL)
    ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the board
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen()
        k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK: return sel
        if k in BACK: return -1
        item(y0 + sel * 26, items[sel], 0)
        sel = (sel + (1 if k in (34, 82) else -1)) % len(items)
        item(y0 + sel * 26, items[sel], 1)
def slide(g, d):
    gain, moved = 0, False
    for line in LINES[d]:
        v, out, j = [g[i] for i in line if g[i]], [], 0
        while j < len(v):
            if j + 1 < len(v) and v[j] == v[j + 1]: out.append(v[j] * 2); gain += v[j] * 2; j += 2
            else: out.append(v[j]); j += 1
        out += [0] * (4 - len(out))
        for k in range(4):
            if g[line[k]] != out[k]: g[line[k]] = out[k]; moved = True
    return gain if moved else -1
def spawn(g, fours):
    e = [i for i in range(16) if not g[i]]
    g[e[randint(0, len(e) - 1)]] = 4 if fours and random() < 0.1 else 2
def stuck(g):
    for i in range(16):
        if not g[i] or i % 4 < 3 and g[i] == g[i + 1] or i < 12 and g[i] == g[i + 4]: return False
    return True
WIN = ("You made 2048!", "Keep going for more")
def hud(a, b, la="SCORE", lb="BEST"):
    ctext(PX + PW // 2, 6, "NUMBER SLIDE", TEXT, fit("NUMBER SLIDE", PW))
    stat(0, la, a); stat(1, lb, b)
def pause(g, score, best):
    status("PAUSED", ACCENT)
    sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
        scene()
        hud(score, best)
        status("PAUSED", ACCENT)
        show_grid(g)
def play(fours, best):
    g, score, won = [0] * 16, 0, False
    spawn(g, fours); spawn(g, fours)
    info = "New tiles: " + ("2 and 4" if fours else "2 only")
    hud(0, best)
    status(info, DIM); clear_panel(ROW + 26)  # rows 1 to 3 empty
    show_grid(g)
    show_screen()
    while True:
        k = press(tuple(DIRS) + BACK)
        if k in BACK:
            if won: clear_panel(ROW + 26)  # the pause menu goes over the win message
            if pause(g, score, best): return score, None
            status(info, DIM)
            if won: msg(WIN[0], WIN[1], ACCENT)
            else: clear_panel(ROW + 26)
            show_screen()
            continue
        gain = slide(g, DIRS[k])
        if gain < 0: continue
        spawn(g, fours)
        show_grid(g)
        if gain:
            score += gain
            stat(0, "SCORE", score)
            if score > best:
                best = score
                stat(1, "BEST", best)
        if not won and max(g) >= 2048:
            won = True
            msg(WIN[0], WIN[1], ACCENT)
        if stuck(g):
            if won: clear_panel(ROW + 26)
            status("No moves left!", ACCENT, 1)
            return score, menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
        show_screen()
DEMO = [2, 4, 8, 16, 256, 128, 64, 32, 512, 1024, 2048, 4096, 0, 0, 2, 0]
def controls():  # each key as keycaps with what it does beside it, then tips
    f, z = FM["small"], "small"  # the panel box's round corners are background already
    def sw(s): return 0, tw(s, z) - 1  # (left, width) of the ink of s
    if "K" not in FM: FM["K"] = [([(k, sw(k)) for k in s.split()], a, sw(a)) for s, a in KEYS], [(t, sw(t)) for t in TIPS]
    K, T = FM["K"]; kw = max(sum(w + 11 for k, (l, w) in r) for r, a, b in K)  # a cap is ink + 8 wide, then a gap of 3
    x = x0 = PX + (PW - kw - 6 - max(b[1] for r, a, b in K)) // 2  # centre the whole block
    rbox(PX, 34, PW, BOT - 34, PANEL); c, m = mix(PANEL, TEXT, 0.15), (14 - f[2]) // 2 - f[1]
    y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2
    for r, a, (l, w) in K:
        for k, (kl, kw2) in r:
            rbox(x, y, kw2 + 8, 16, mix(c, (0, 0, 0), 0.4)); rbox(x, y, kw2 + 8, 14, c)  # darker bottom edge
            draw_string(x + 4 - kl, y + m, k, ACCENT, z); x += kw2 + 11
        draw_string(x0 + kw + 6 - l, y + m, a, TEXT, z); x, y = x0, y + 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(T)): draw_string(PX + (PW - T[i][1][1]) // 2 - T[i][1][0], y + 5 + 14 * i, T[i][0], DIM, z)
    show_screen(); press(OK + BACK); back(34, BOT); drawn[16] = drawn[17] = -1  # text may reach the margins
def main():
    scene()
    best, last, sel, fours = 0, 0, 0, 0
    while True:
        show_grid(DEMO)
        hud(best, last, "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES)); scene()
        elif sel == 2: controls()
        else:
            status("New tiles to use?", ACCENT)
            f = menu(("2 ONLY", "2 AND 4", "BACK"), fours)
            again = 0 <= f < 2
            if again: fours = f
            while again:
                last, again = play(fours, best)
                best = max(best, last)
    rect(BX, BY, 4 * TS + 5 * GAP, 4 * TS + 5 * GAP, BG)  # the board and the boxes: the rest is background
    rect(PX, 0, PW, BOT, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen()
    sleep(1.5)
main()
