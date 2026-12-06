# NUMBER SLIDE - sliding number puzzle (PC version, needs only Python + tkinter)
# Run:  python3 slide_pc.py
# ARROWS or WASD: slide the tiles
# SPACE or ENTER: choose in menus
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
import tkinter.font as tkfont
from random import randint, random

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Number Slide")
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
_KEYMAP = {"Left": 23, "Right": 25, "Up": 14, "Down": 34,
           "a": 23, "d": 25, "w": 14, "s": 34,
           "A": 23, "D": 25, "W": 14, "S": 34,
           "space": 95, "Return": 95, "KP_Enter": 95,
           "Escape": 64, "BackSpace": 64}


# Held keys are tracked by physical key (keycode), because auto-repeat
# sends release+press pairs: a short timer hides those.
def _press(e):
    k = _KEYMAP.get(e.keysym)
    old = _down.pop(e.keycode, None)
    if old and old[1]:
        _root.after_cancel(old[1])  # key auto-repeat, still held
    if k:
        _down[e.keycode] = [k, None]


def _release(e):
    d = _down.get(e.keycode)
    if d:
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
    """Code of the key held down right now (0 if none), like the calc."""
    _flush()
    _root.update()
    time.sleep(0.005)  # always, so a held key doesn't make each read (and the game) faster
    for d in reversed(list(_down.values())):
        return d[0]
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


KEYS = (("ARROWS", "slide tiles"), ("W A S D", "slide tiles"), ("SPACE", "choose"),
        ("ESC", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Equal tiles join: 2+2 is 4", "Each join adds its value", "to your score. Make 2048!")
PACE = 1  # waits inside play and key loops: on PC sleep() is real time (the calculator uses 0.13, see its file)
TL = 0  # (the calculator fills strips with a font character; here pixels are quick)
def rect(x, y, w, h, c):
    sp, r = set_pixel, range(max(0, x), min(384, x + w))  # a local name is faster to call
    for j in range(max(0, y), min(192, y + h)):
        for i in r: sp(i, j, c)
# ===================== game (same as calculator) =====================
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
LINES = (rows, [list(reversed(x)) for x in rows], cols, [list(reversed(x)) for x in cols])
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
def press(ok):
    while getkey(): sleep(0.02 * PACE)
    k = 0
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
    rbox(PX, 34, PW, BOT - 34, PANEL)
    c, m = mix(PANEL, TEXT, 0.15), (14 - FM["small"][2]) // 2 - FM["small"][1]
    kw = max(sum(tw(k, "small") + 11 for k in s.split()) for s, a in KEYS)
    y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2
    for s, a in KEYS:
        x = PX + 8
        for k in s.split():
            w = tw(k, "small") + 8
            rbox(x, y, w, 16, mix(c, (0, 0, 0), 0.4))  # darker bottom edge
            rbox(x, y, w, 14, c)
            draw_string(x + 4, y + m, k, ACCENT, "small")
            x += w + 3
        draw_string(PX + 14 + kw, y + m, a, TEXT, "small")
        y += 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(TIPS)): ctext(PX + PW // 2, y + 5 + 14 * i, TIPS[i], DIM, "small")
    show_screen()
    press(OK + BACK); back(34, BOT); drawn[16] = drawn[17] = -1  # text may reach the margins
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
