# SNAKE - steer the snake to the apples and grow (PC version, needs only Python + tkinter)
# Run:  python3 snake_pc.py
# W/A/S/D or the arrow keys: steer
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# Menus: W/S or arrows to move, SPACE or ENTER to pick
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
import tkinter.font as tkfont
from random import random

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Snake")
_root.resizable(False, False)
_root.protocol("WM_DELETE_WINDOW", lambda: os._exit(0))
_cv = tk.Canvas(_root, width=_W * _S, height=_H * _S, bg="white",
                highlightthickness=0)
_cv.pack()
_img = tk.PhotoImage(width=_W * _S, height=_H * _S)
_cv.create_image(0, 0, image=_img, anchor="nw")
_PX = {"small": 11, "medium": 14, "large": 22}
_FONTS = {n: tkfont.Font(family="Helvetica", size=-px * _S, weight="bold")
          for n, px in _PX.items()}
_down = {}          # physical keycode -> [game code, release timer]
# PC key -> calculator key code used by the game
_KEYMAP = {"w": 14, "W": 14, "Up": 14,                  # steer (menus: up / down)
           "s": 34, "S": 34, "Down": 34,
           "a": 23, "A": 23, "Left": 23,
           "d": 25, "D": 25, "Right": 25,
           "space": 24, "Return": 95, "KP_Enter": 95,   # pick (SPACE is OK)
           "Escape": 64, "BackSpace": 64}               # pause / quit


# Held keys are tracked by physical key (keycode), not by the character
# (keysym), because the character changes with SHIFT: press SHIFT+A, let
# go of SHIFT, then A, and the release says "a" while the press said "A".
def _press(e):
    k = _KEYMAP.get(e.keysym)
    old = _down.pop(e.keycode, None)
    if old and old[1]:
        _root.after_cancel(old[1])  # key auto-repeat, still held
    if k:
        _down[e.keycode] = [k, None]


def _release(e):
    d = _down.get(e.keycode)
    if d:   # wait a moment: auto-repeat sends release+press pairs
        c = e.keycode
        d[1] = _root.after(80, lambda: _down.pop(c, None))


_root.bind("<KeyPress>", _press)
_root.bind("<KeyRelease>", _release)
_root.bind("<FocusOut>", lambda e: _down.clear())  # no stuck keys

# Text is drawn as canvas items on top of the pixel image. On the
# calculator, drawing pixels over text paints it out, so here a pixel
# drawn inside a text item's box deletes that item. _tcell indexes the
# items by 8x8 block so set_pixel stays fast.
_tcell = {}   # (x >> 3, y >> 3) -> set of item ids
_tbox = {}    # item id -> (x0, y0, x1, y1) in calculator pixels


def _tdel(i):
    b = _tbox.pop(i, None)
    if b:
        for bx in range(b[0] >> 3, (b[2] >> 3) + 1):
            for by in range(b[1] >> 3, (b[3] >> 3) + 1):
                _tcell.get((bx, by), set()).discard(i)
    _cv.delete(i)


_hexes = {}


def _hex(c):
    h = _hexes.get(c)
    if not h:
        h = _hexes[c] = "#%02x%02x%02x" % c
    return h


# Pixels are kept in _pix and sent to the window a whole row at a time
# when the screen is shown, which is much faster than one at a time.
_pix = [["#ffffff"] * _W for _ in range(_H)]
_dirty = set()   # rows changed since the last _flush


def _flush():
    for y in _dirty:
        row = "{" + " ".join(v for v in _pix[y] for _ in range(_S)) + "}"
        _img.put(" ".join([row] * _S), to=(0, y * _S))
    _dirty.clear()


def set_pixel(x, y, c=(0, 0, 0)):
    if 0 <= x < _W and 0 <= y < _H:
        s = _tcell.get((x >> 3, y >> 3))
        if s:
            for i in list(s):
                b = _tbox[i]
                if b[0] <= x <= b[2] and b[1] <= y <= b[3]:
                    _tdel(i)
        _pix[y][x] = _hex(c)
        _dirty.add(y)


def clear_screen():
    for y in range(_H):
        _pix[y] = ["#ffffff"] * _W
        _dirty.add(y)
    _cv.delete("txt")
    _tcell.clear()
    _tbox.clear()


def draw_string(x, y, s, c=(0, 0, 0), size="medium"):
    f = _FONTS.get(size, _FONTS["medium"])
    w = f.measure(s)
    # new text replaces old text on the same line that it overlaps
    for i in _cv.find_overlapping(x * _S, y * _S, x * _S + w, y * _S + 1):
        if i in _tbox and _tbox[i][1] == y:
            _tdel(i)
    i = _cv.create_text(x * _S, y * _S, text=s, fill=_hex(c), anchor="nw",
                        tags="txt", font=f)
    b = (x, y, x + w // _S, y + f.metrics("linespace") // _S)
    _tbox[i] = b
    for bx in range(b[0] >> 3, (b[2] >> 3) + 1):
        for by in range(b[1] >> 3, (b[3] >> 3) + 1):
            _tcell.setdefault((bx, by), set()).add(i)


def show_screen():
    _flush()
    _root.update()


def getkey():
    """Code of the key held down right now (0 if none), like the calc.
    The calculator reads one key at a time: the latest key pressed wins."""
    _flush()
    _root.update()
    time.sleep(0.005)  # always, so a held key doesn't make each read (and the snake) faster
    held = [d[0] for d in _down.values()]
    for k in reversed(held):
        return k
    return 0


def sleep(s):
    end = time.time() + s
    while time.time() < end:
        _flush()
        _root.update()
        time.sleep(0.01)


# font -> (digit width, ink top, ink height, letter width), like the
# calculator measures it. Digits are about 0.72 of the font size tall.
FM = {}
for _z, _f in _FONTS.items():
    _a = _f.metrics("ascent") / _S
    FM[_z] = (_f.measure("8888888888") / 10.0 / _S,
              int(_a - 0.72 * _PX[_z]), int(0.72 * _PX[_z]), 0)


def tw(s, z):
    """Width of text in calculator pixels."""
    return _FONTS[z].measure(s) // _S


KEYS = (("W A S D", "steer"), ("ARROWS", "steer"), ("ESC", "pause / quit"))  # keys, what they do
TIPS = ("Eat the apples to grow. Don't", "hit the walls or yourself.")
PACE = 1  # waits inside play and key loops: on PC sleep() is real time (the calculator uses 0.13, see its file)
HELD = 0  # on PC every key read takes the same time (see getkey), so no extra wait
TL = 0  # (the calculator fills strips with a font character; here pixels are quick)
def rect(x, y, w, h, c, px=0):  # (px: pixels only, which the calculator uses to keep play loops at their pace)
    sp, r = set_pixel, range(max(0, x), min(384, x + w))  # a local name is faster to call
    for j in range(max(0, y), min(192, y + h)):
        for i in r: sp(i, j, c)
# ===================== game (same as calculator) =====================
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
SIZES = (8, 12, 16, 24)  # cell sizes: boards of 48x22, 32x15, 24x11 and 16x7 cells, each filling the screen below the top bar
OK, BACK, WHITE = (95, 24), (64, 22), (255, 255, 255)
DIRS = {14: (0, -1), 62: (0, -1), 34: (0, 1), 82: (0, 1), 23: (-1, 0), 71: (-1, 0), 25: (1, 0), 73: (1, 0)}  # ^ 8 v 2 < 4 > 6
SPEEDS = (("SLOW", 18, 10), ("NORMAL", 12, 7), ("FAST", 8, 4))  # name, key reads per step at the start, and at the fastest
DEMO = [(2, 16), (3, 16), (4, 16), (5, 16), (6, 16), (7, 16), (8, 16), (9, 16), (9, 15), (9, 14), (9, 13), (9, 12), (9, 11),
        (8, 11), (7, 11), (6, 11), (5, 11), (5, 10), (5, 9), (5, 8), (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7)]
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("0e1222 141a30 46be6e 8cf0a0 eb4650 0a0c1a", "ffffff f2ece2 5a963c 2d6e23 c8505a ffffff", "1e160f 261c14 8cbe5a c8e68c e65a46 140e0a",  # this game's own colours, in COMMON's order: board, board 2, body, head, food, eyes
    "0c1810 12221a 8cc83c d2f064 eb4646 08120c", "06182a 0c2236 f0c850 fff08c ff6e6e 04121e", "fff4f8 fce4ec 6ec8a0 3c9670 c8326e ffffff",
    "1e0e24 281430 ffb43c ffe08c ff4664 1e0e24", "000000 061006 32b446 b4ff3c ff5032 000000", "000000 141414 b4b4b4 ffffff 787878 000000")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, FLD, BODY, HEAD, FOOD, EYE, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD), FLD, (BODY, HEAD, FOOD, EYE) = t[0], c[:6], c[6:8], c[8:]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
best, SHOWN, BS = [0] * len(SIZES), [0, 0, 0], 0  # best score on each board this session; top bar; the board picked
def set_size(n):  # cell size, board, top bar height, gap round each part, eye size and spots, apple's rows, draw time in key reads
    global C, GW, GH, STRIP, GAP, ES, EA, EB, APPLE, SLOW
    C = SIZES[n]; GW, GH = W // C, (H - 12) // C; STRIP, GAP, ES, EA = H - GH * C, C // 8, max(1, C // 8), C // 4
    EB, b = C - EA - ES, C - 2 * (C // 8); r = b / 2.0; APPLE = []
    for j in range(b): w = int((r * r - (j + 0.5 - r) ** 2) ** 0.5 + 0.5); APPLE.append((int(r - w + 0.5), j, 2 * w))
    SLOW = 3 * b * b // 300  # bigger cells take longer to draw: wait that many fewer key reads each step, so the pace stays the same
set_size(0)
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def field(x0, y0, x1, y1):  # the checked board from x0, y0 to x1-1, y1-1, just after clear_screen; white needs no painting
    k = FLD[0] == WHITE  # fill it with a colour that isn't white, then every other square with the other one
    if FLD[k] != WHITE:
        rect(x0, y0, x1 - x0, y1 - y0, FLD[k])
        for y in range(y0, y1, C):
            for x in range(x0 + (1 - k + (y - y0) // C) % 2 * C, x1, 2 * C): rect(x, y, min(C, x1 - x), min(C, y1 - y), FLD[1 - k])
def under(p): return FLD[(p[0] + p[1]) & 1]  # the board colour of cell p
def seg(x, y, c): rect(x + GAP, y + GAP, C - 2 * GAP, C - 2 * GAP, c, 1)  # a body part fills a cell but a thin edge (pixels: SLOW keeps the pace)
def link(x, y, d, c):  # the edge of the cell at x, y on side d, which joins it to the next part
    if d[0]: rect(x + (C - GAP if d[0] > 0 else 0), y + GAP, GAP, C - 2 * GAP, c, 1)
    else: rect(x + GAP, y + (C - GAP if d[1] > 0 else 0), C - 2 * GAP, GAP, c, 1)
def head(x, y, d, c):  # the head, with two eyes looking along d
    seg(x, y, c); f = EB if d[0] + d[1] > 0 else EA
    for a, b in ((f, EA), (f, EB)) if d[0] else ((EA, f), (EB, f)): rect(x + a, y + b, ES, ES, EYE, 1)
def food(x, y):  # a round apple in the part's square (so a head covers it), with a shine
    for a, j, w in APPLE: rect(x + GAP + a, y + GAP + j, w, 1, FOOD)
    rect(x + GAP + len(APPLE) // 4, y + GAP + len(APPLE) // 4, ES, ES, mix(FOOD, WHITE, 0.6))
def dirto(a, b):  # the step from cell a to the next cell b (across an edge when wrapping)
    d = [b[0] - a[0], b[1] - a[1]]
    for i in (0, 1):
        if d[i] > 1: d[i] = -1
        elif d[i] < -1: d[i] = 1
    return d
def snake(S, d, ox, oy):  # draw the whole snake, head last, with the board's top left at ox, oy
    for i in range(len(S)):
        x, y = ox + S[i][0] * C, oy + S[i][1] * C; seg(x, y, BODY)
        if i:
            e = dirto(S[i - 1], S[i]); link(x, y, (-e[0], -e[1]), BODY)
            link(ox + S[i - 1][0] * C, oy + S[i - 1][1] * C, e, BODY)
    head(ox + S[-1][0] * C, oy + S[-1][1] * C, d, HEAD)
def bar():  # the top bar: score, the game in the middle and best; only what changed
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s, c in ((0, "SCORE %d" % score, HEAD), (1, MID, TEXT), (2, "BEST %d" % max(best[BS], score), ACCENT)):
        if not SHOWN[k] or SHOWN[k][0] != s:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w)
def redraw(S, d, f):  # the whole play screen
    clear_screen(); field(0, STRIP, W, H); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0]; bar()
    snake(S, d, 0, STRIP)
    if f: food(f[0] * C, STRIP + f[1] * C)
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # a little board in a window, title and two numbers in boxes; callers fill menu rows 0-3
    set_size(0); clear_screen(); field(8, 10, 180, BOT); snake(DEMO, (1, 0), 8, 10); food(128, 66); set_size(BS)  # drawn at 8 pixels
    for x, y, w, h in ((0, 0, W, 10), (PX - 4, 10, W - PX + 4, 24), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, 8, BOT - 10),
                       (PX + PW, 34, W - PX - PW, BOT - 34), (279, 34, 6, 44)) + tuple((PX, ROW - 4 + 26 * i, PW, 4) for i in range(4)):
        rect(x, y, w, h, BG)  # BG around the window and the panel's boxes, then in their round corners
    for x, y, w, h in ((8, 10, 172, 172), (PX, 34, 91, 44), (285, 34, 91, 44)) + tuple((PX, ROW + 26 * i, PW, 22) for i in range(4)):
        for j, k in ((0, 2), (1, 1), (h - 2, 1), (h - 1, 2)): rect(x, y + j, k, 1, BG); rect(x + w - k, y + j, k, 1, BG)
    ctext(PX + PW // 2, 6, "SNAKE", TEXT, fit("SNAKE", PW))
    stat(0, la, a); stat(1, lb, b)
def status(s, c, r):  # one line of info on row r, in a hollow box the shape of a button
    y, d = ROW + r * 26, mix(DIM, BG, 0.5)
    rect(PX - 4, y, W - PX + 4, 22, BG); rect(PX + 2, y, PW - 4, 1, d); rect(PX + 2, y + 21, PW - 4, 1, d)  # the outline: top, bottom, then each side
    for i, a, e in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, e - a, d); rect(PX + PW - 1 - i, y + a, 1, e - a, d)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def press(ok, k=0, n=0):  # wait for a new press of one of the ok keys
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02 * PACE)  # up 4 reads in a row: keys bounce
    while k not in ok: k = getkey()
    return k
def item(y, s, on):
    rbox(PX, y, PW, 22, ACCENT if on else PANEL)
    ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the window
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0)
        sel = (sel + (1 if k in (34, 82) else -1)) % len(items)
        item(y0 + sel * 26, items[sel], 1)
def controls():  # each key as keycaps with what it does beside it, then tips
    f, z = FM["small"], "small"  # the panel box covers the old menu, all but BG corners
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
    show_screen(); press(OK + BACK)
def place(occ):  # a random empty cell for the food; None when the snake fills the board
    if len(occ) >= GW * GH: return None
    for i in range(40):
        p = (int(random() * GW), int(random() * GH))
        if p not in occ: return p
    e = [(x, y) for y in range(GH) for x in range(GW) if (x, y) not in occ]
    return e[int(random() * len(e))]
def rd(): k = getkey(); k and sleep(HELD); return k  # read the keys; on the calculator a key down reads faster than none, so wait the difference (HELD)
def steer(k, Q, d, L):  # a newly pressed key queues a turn (not straight back on yourself); DEL is left for the main loop
    if k != L[0] and k not in BACK:
        L[0] = k
        if k in DIRS and len(Q) < 2:
            e, p = DIRS[k], Q[-1] if Q else d
            if e != p and (e[0] + p[0] or e[1] + p[1]): Q.append(e)
def play(spd, wrap):  # one game; returns 1: crashed, 2: filled the board, 0: quit to the menu
    global score
    S, d, Q, score = [(GW // 2 - 3 + i, GH // 2) for i in range(3)], (1, 0), [], 0  # S: tail first; Q: turns waiting
    occ = {}
    for p in S: occ[p] = 1
    f = place(occ); redraw(S, d, f); show_screen(); sleep(0.5); L = [getkey()]  # L: the last key read
    while True:
        for i in range(max(2, max(SPEEDS[spd][2], SPEEDS[spd][1] - score // 5) - SLOW)):  # it speeds up as you eat
            k = rd()
            if k in BACK and k != L[0]:
                if pause(): return 0
                redraw(S, d, f); show_screen(); L[0] = getkey()
            steer(k, Q, d, L); sleep(0.008 * PACE)
        if Q: d = Q.pop(0)
        o = S[-1]; h = (o[0] + d[0], o[1] + d[1])
        if wrap: h = (h[0] % GW, h[1] % GH)
        grow, t = h == f, S[0]
        if not grow: del occ[t]  # the tail moves on first, so the head may follow it into its cell
        if not (0 <= h[0] < GW and 0 <= h[1] < GH) or h in occ:  # crashed: the head flashes
            for i in range(6): head(o[0] * C, STRIP + o[1] * C, d, (FOOD, HEAD)[i & 1]); show_screen(); sleep(0.12)
            return 1
        if not grow:  # wipe the tail and the stub of the edge that joined it on
            S.pop(0); n = S[0]; e = dirto(n, t); b = under(t); seg(t[0] * C, STRIP + t[1] * C, b)
            link(t[0] * C, STRIP + t[1] * C, (-e[0], -e[1]), b); link(n[0] * C, STRIP + n[1] * C, e, under(n))
            steer(rd(), Q, d, L)  # read keys between the drawing too, so big cells don't miss quick taps
        x, y = o[0] * C, STRIP + o[1] * C; seg(x, y, BODY); link(x, y, d, BODY); steer(rd(), Q, d, L)  # old head: body
        x, y = h[0] * C, STRIP + h[1] * C; link(x, y, (-d[0], -d[1]), BODY); head(x, y, d, HEAD); steer(rd(), Q, d, L)
        S.append(h); occ[h] = 1
        if grow:
            score += 1; bar(); f = place(occ)
            if not f: show_screen(); sleep(1); return 2
            food(f[0] * C, STRIP + f[1] * C)
        show_screen()
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(score, max(best[BS], score), "SCORE", "BEST"); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def game(spd, wrap):  # one game; True to play again
    r = play(spd, wrap)
    if not r: return False
    new = score > best[BS]; LAST[0] = score
    if new: best[BS] = score
    hud(score, best[BS], "SCORE", "BEST")
    status("BOARD FULL - YOU WIN!" if r == 2 else "NEW BEST!" if new else "GAME OVER", ACCENT, 0); status(MID, TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
LAST = [0]  # the last game's score
def name(): return "%dx%d" % (W // SIZES[BS], (H - 12) // SIZES[BS])  # the board picked, in cells
def main():
    global MID, BS
    sel, spd, wrap = 0, 1, 0
    while True:
        hud(best[BS], LAST[0], "BEST", "LAST")  # this session (best on the board picked)
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            n = 0
            while True:  # pick an item to change it; START to play
                n = menu(("START", "SPEED: " + SPEEDS[spd][0], "BOARD: " + name(), "EDGES: " + ("WRAP" if wrap else "WALL")), n)
                if n < 1: break
                if n == 1: spd = (spd + 1) % 3
                if n == 2: BS = (BS + 1) % len(SIZES); set_size(BS); stat(0, "BEST", best[BS])
                if n == 3: wrap = 1 - wrap
            if n == 0:
                MID = "%s - %s - %s" % (SPEEDS[spd][0], name(), "WRAP" if wrap else "WALLS")
                while game(spd, wrap): pass
    for x, y, w, h in ((8, 10, 172, 172), (PX - 4, 0, W - PX + 4, 34), (PX, 34, PW, BOT - 34)): rect(x, y, w, h, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen(); sleep(1.5)
main()
