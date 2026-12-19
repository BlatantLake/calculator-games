# HOME - one home screen for all the games (PC version, needs only Python + tkinter)
# Run:  python3 home/home_pc.py
# Arrow keys or W/A/S/D: pick a game
# SPACE or ENTER, or its number 1-9 (0 for the 10th): open it (it runs in its own window; close it or quit it to come back)
# ESC or BACKSPACE: quit
# X: killswitch: the screen goes black at once, until you press X again
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# home screen code underneath is the same as the calculator version.
import os
import subprocess
import sys
import time
import tkinter as tk

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Games")
_root.resizable(False, False)
_root.protocol("WM_DELETE_WINDOW", lambda: os._exit(0))
_cv = tk.Canvas(_root, width=_W * _S, height=_H * _S, bg="white",
                highlightthickness=0)
_root.configure(bg="black"); _cv.pack(expand=True)  # if the window manager makes the window bigger, the screen stays in the middle, on black
try: _root.attributes("-type", "dialog")  # asks tiling window managers (X11, XWayland) to float the window at its own size
except tk.TclError: pass
_img = tk.PhotoImage(width=_W * _S, height=_H * _S)
_cv.create_image(0, 0, image=_img, anchor="nw")
_down = {}          # physical keycode -> [game code, release timer]
# PC key -> calculator key code used by the game
_KEYMAP = {"w": 14, "W": 14, "Up": 14,                  # steer (menus: up / down)
           "x": 74, "X": 74,                            # killswitch: black screen until X is pressed again
           "s": 34, "S": 34, "Down": 34,
           "a": 23, "A": 23, "Left": 23,
           "d": 25, "D": 25, "Right": 25,
           "space": 24, "Return": 95, "KP_Enter": 95,   # pick (SPACE is OK)
           "Escape": 64, "BackSpace": 64,               # quit
           "1": 81, "2": 82, "3": 83, "4": 71, "5": 72, "6": 73, "7": 61, "8": 62, "9": 63, "0": 91}  # open app 1-10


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


# Text in pixels, like the calculator's font, so it zooms like the rest of the screen. The letters are the X11
# "fixed" pixel fonts (clB6x10, 7x13B, 9x18B: public domain). Per size: the line height, then for each character
# from space to ~ its width and its rows in hex, each bit a pixel (the lowest bit on the left).
_GLYPHS = {
    "small": (10, ("6:;6:c.c.c.c.c.c..c;6:14.14.14;6:.14.14.3e.14.3e.14.14;6:.8.3c.a.1c.28.1e.8;6:.6.26.10.8.4.32.30;6:.1c.2.2.4.2"
        "a.12.2c;6:18.8.4;6:30.18.18.c.c.c.18.18.30;6:6.c.c.18.18.18.c.c.6;6:..8.2a.1c.2a.8;6:..8.8.3e.8.8;6:......18.1"
        "8.8.4;6:....3e;6:......18.18;6:20.20.10.10.8.8.4.4.2.2;6:1c.36.36.36.36.36.36.1c;6:18.1c.18.18.18.18.18.18;6:1"
        "c.36.30.18.18.c.c.3e;6:1c.36.30.18.30.30.36.1c;6:30.38.38.3c.34.36.3e.30;6:3e.6.6.1e.30.30.36.1c;6:18.c.6.1e.3"
        "6.36.36.1c;6:3e.36.30.30.18.18.c.c;6:1c.36.36.1c.36.36.36.1c;6:1c.36.36.36.3c.30.18.c;6:.18.18...18.18;6:..18."
        "18...18.18.8.4;6:..30.c.3.c.30;6:...3e..3e;6:..3.c.30.c.3;6:1e.33.30.18.c.c..c;6:.1e.33.3b.3b.1b.3.1e;6:.8.1c."
        "36.36.3e.36.36;6:.1e.36.36.1e.36.36.1e;6:.1c.36.6.6.6.36.1c;6:.1e.36.36.36.36.36.1e;6:.3e.6.6.1e.6.6.3e;6:.3e."
        "6.6.1e.6.6.6;6:.1c.36.6.3e.36.36.3c;6:.36.36.36.3e.36.36.36;6:.1e.c.c.c.c.c.1e;6:.38.30.30.30.36.36.1c;6:.36.3"
        "6.1e.e.1e.36.36;6:.6.6.6.6.6.6.3e;6:.22.36.3e.3e.3e.36.36;6:.32.36.3e.3e.3e.36.26;6:.1c.36.36.36.36.36.1c;6:.1"
        "e.36.36.1e.6.6.6;6:.1c.36.36.36.36.36.1c.30;6:.1e.36.36.1e.e.1e.36;6:.1c.36.6.1c.30.36.1c;6:.3f.c.c.c.c.c.c;6:"
        ".36.36.36.36.36.36.1c;6:.36.36.36.36.36.1c.8;6:.36.36.3e.3e.3e.36.22;6:.36.36.3e.1c.3e.36.36;6:.36.36.36.1c.1c"
        ".1c.1c;6:.3e.30.38.1c.e.6.3e;6:3c.c.c.c.c.c.c.c.3c;6:2.2.4.4.8.8.10.10.20.20;6:1e.18.18.18.18.18.18.18.1e;6:c."
        "16.23;6:........3f;6:c.8.10;6:...3c.36.36.36.2c;6:6.6.6.1e.36.36.36.1e;6:...3c.6.6.6.3c;6:30.30.30.3c.36.36.36"
        ".3c;6:...1c.36.3e.6.1c;6:38.c.c.1e.c.c.c.c.4;6:...3c.36.36.36.3c.30.1c;6:6.6.6.1e.36.36.36.36;6:c.c..e.c.c.c.1"
        "e;6:18.18..1c.18.18.18.18.18.e;6:6.6.6.36.1e.e.1e.36;6:e.c.c.c.c.c.c.1e;6:...16.3e.3e.3e.36;6:...1a.36.36.36.3"
        "6;6:...1c.36.36.36.1c;6:...1e.36.36.36.1e.6.6;6:...3c.36.36.36.3c.30.30;6:...3a.e.6.6.6;6:...3c.6.1c.30.1e;6:c"
        ".c.c.1e.c.c.c.18;6:...36.36.36.36.2c;6:...36.36.36.1c.8;6:...36.3e.3e.3e.14;6:...36.36.1c.36.36;6:...36.36.36."
        "36.3c.30.1c;6:...3e.38.1c.e.3e;6:30.18.18.18.c.18.18.18.30;6:8.8.8.8.8.8.8.8.8;6:6.c.c.c.18.c.c.c.6;6:.4.2a.10")),
    "medium": (13, ("7:;7:..c.c.c.c.c.c..c.c;7:..36.36.36;7:..14.14.3e.3e.14.3e.3e.14.14;7:..c.1e.2d.d.1e.2c.2d.1e.c;7:..27.35.17.1"
        "8.c.6.3a.2b.39;7:..e.1b.1b.1b.e.2b.3b.1b.2e;7:..c.c.c.c;7:..18.c.c.6.6.6.c.c.18;7:..6.c.c.18.18.18.c.c.6;7:..."
        ".12.c.3f.3f.c.12;7:....c.c.3f.3f.c.c;7:........1c.1c.c.6;7:.......3f;7:.........c.1e.c;7:..30.30.18.18.c.6.6.3"
        ".3;7:..c.12.33.33.33.33.33.12.c;7:..c.e.d.c.c.c.c.c.3f;7:..1e.33.33.30.1c.6.3.3.3f;7:..3f.30.18.c.1e.30.30.33."
        "1e;7:..30.38.3c.36.33.33.3f.30.30;7:..3f.3.3.1f.33.30.30.33.1e;7:..1e.33.3.3.1f.33.33.33.1e;7:..3f.30.30.18.18"
        ".c.c.6.6;7:..1e.33.33.33.1e.33.33.33.1e;7:..1e.33.33.33.3e.30.30.33.1e;7:....c.c...c.c;7:....c.1e.c..1c.1c.c.6"
        ";7:..30.18.c.6.3.6.c.18.30;7:.....3f...3f;7:..3.6.c.18.30.18.c.6.3;7:..1e.33.33.30.1c.c..c.c;7:..1e.31.31.3d.3"
        "5.3d.1.31.1e;7:..1e.33.33.33.3f.33.33.33.33;7:..1f.33.33.33.1f.33.33.33.1f;7:..1e.33.3.3.3.3.3.33.1e;7:..1f.33"
        ".33.33.33.33.33.33.1f;7:..3f.3.3.3.1f.3.3.3.3f;7:..3f.3.3.3.1f.3.3.3.3;7:..1e.33.3.3.3b.33.33.33.3e;7:..33.33."
        "33.33.3f.33.33.33.33;7:..3f.c.c.c.c.c.c.c.3f;7:..30.30.30.30.30.30.30.33.1e;7:..23.33.1b.f.7.f.1b.33.23;7:..3."
        "3.3.3.3.3.3.3.3f;7:..21.33.3f.3f.33.33.33.33.33;7:..33.33.37.37.3f.3b.3b.33.33;7:..1e.33.33.33.33.33.33.33.1e;"
        "7:..1f.33.33.33.1f.3.3.3.3;7:..1e.33.33.33.33.33.37.3b.1e.30;7:..1f.33.33.33.1f.f.1b.33.23;7:..1e.33.3.3.1e.30"
        ".30.33.1e;7:..3f.c.c.c.c.c.c.c.c;7:..33.33.33.33.33.33.33.33.1e;7:..33.33.33.12.12.1e.c.c.c;7:..33.33.33.33.33"
        ".3f.3f.33.21;7:..21.33.12.1e.c.1e.12.33.21;7:..33.33.1e.1e.c.c.c.c.c;7:..3f.30.30.18.c.6.3.3.3f;7:..1e.6.6.6.6"
        ".6.6.6.1e;7:..3.3.6.6.c.18.18.30.30;7:..1e.18.18.18.18.18.18.18.1e;7:..c.1e.33.21;7:..........3f.3f;7:.6.c.18;"
        "7:.....1e.30.3e.33.33.3e;7:..3.3.3.1f.33.33.33.33.1f;7:.....1e.33.3.3.33.1e;7:..30.30.30.3e.33.33.33.33.3e;7:."
        "....1e.33.3f.3.33.1e;7:..1c.36.6.6.f.6.6.6.6;7:.....2e.33.33.1e.3.1e.33.1e;7:..3.3.3.1f.33.33.33.33.33;7:..c.c"
        "..e.c.c.c.c.3f;7:..30.30..30.30.30.30.30.30.33.1e;7:..3.3.3.33.1b.f.f.1b.33;7:..e.c.c.c.c.c.c.c.3f;7:.....1b.3"
        "f.3f.33.33.33;7:.....1f.33.33.33.33.33;7:.....1e.33.33.33.33.1e;7:.....1f.33.33.33.1f.3.3.3;7:.....3e.33.33.33"
        ".3e.30.30.30;7:.....1f.33.3.3.3.3;7:.....1e.33.6.18.33.1e;7:...6.6.1f.6.6.6.36.1c;7:.....33.33.33.33.33.3e;7:."
        "....33.33.33.1e.1e.c;7:.....33.33.33.3f.3f.12;7:.....33.33.1e.1e.33.33;7:.....33.33.33.33.3e.30.33.1e;7:.....3"
        "f.30.18.6.3.3f;7:..1c.6.6.c.6.c.6.6.1c;7:..c.c.c.c.c.c.c.c.c;7:..e.18.18.c.18.c.18.18.e;7:..26.3f.19")),
    "large": (18, ("9:;9:...18.18.18.18.18.18.18...18.18;9:...6c.6c.6c.6c;9:....6c.6c.6c.fe.6c.6c.fe.6c.6c.6c;9:....18.7e.db.1b.1e"
        ".3c.78.d8.db.7e.18;9:....ce.7b.7b.36.18.18.6c.de.de.73;9:....e.1b.1b.1b.e.ce.7b.33.7b.ce;9:...18.18.18.18;9:.."
        ".30.18.18.c.c.c.c.c.c.18.18.30;9:...c.18.18.30.30.30.30.30.30.18.18.c;9:......18.db.7e.3c.7e.db.18;9:......18."
        "18.18.ff.18.18.18;9:............38.38.30.18;9:.........fe;9:............38.38;9:....c0.60.60.30.18.18.c.6.6.3;"
        "9:....38.6c.c6.c6.c6.c6.c6.c6.6c.38;9:....18.1c.1e.1b.18.18.18.18.18.ff;9:....38.6c.c6.c0.c0.60.30.18.c.fe;9:."
        "...fe.c0.60.30.38.60.c0.c0.66.3c;9:....60.70.78.6c.66.66.fe.60.60.60;9:....fe.6.6.6.3e.60.c0.c0.66.3c;9:....78"
        ".c.6.6.3e.66.c6.c6.6c.38;9:....fe.c0.60.60.30.30.18.18.18.18;9:....38.6c.c6.6c.38.6c.c6.c6.6c.38;9:....38.6c.c"
        "6.c6.ec.f8.c0.c0.60.3c;9:.....38.38....38.38;9:.......38.38....38.38.30.18;9:.....60.30.18.c.6.c.18.30.60;9:.."
        "......fe...fe;9:.....6.c.18.30.60.30.18.c.6;9:....38.6c.c6.c0.60.30.18.18..18;9:....7c.c6.1b3.1ab.1ab.1ab.1ab."
        "f3.6.7c;9:....10.38.38.38.6c.7c.6c.c6.c6.c6;9:....7e.c6.c6.c6.7e.c6.c6.c6.c6.7e;9:....78.cc.6.6.6.6.6.6.cc.78;"
        "9:....3e.66.c6.c6.c6.c6.c6.c6.66.3e;9:....fe.6.6.6.3e.6.6.6.6.fe;9:....fe.6.6.6.3e.6.6.6.6.6;9:....38.6c.c6.6."
        "6.e6.c6.c6.6c.38;9:....c6.c6.c6.c6.fe.c6.c6.c6.c6.c6;9:....7e.18.18.18.18.18.18.18.18.7e;9:....f0.60.60.60.60."
        "60.60.66.66.3c;9:....c6.66.36.1e.e.1e.36.66.c6.c6;9:....6.6.6.6.6.6.6.6.6.fe;9:....c6.ee.fe.d6.c6.c6.c6.c6.c6."
        "c6;9:....c6.c6.ce.de.f6.e6.c6.c6.c6.c6;9:....7c.c6.c6.c6.c6.c6.c6.c6.c6.7c;9:....3e.66.c6.c6.66.3e.6.6.6.6;9:."
        "...38.6c.c6.c6.c6.c6.c6.f6.6c.f8.180;9:....7e.c6.c6.c6.c6.7e.36.66.c6.c6;9:....7c.c6.6.6.7c.c0.c0.c0.c6.7c;9:."
        "...7e.18.18.18.18.18.18.18.18.18;9:....c6.c6.c6.c6.c6.c6.c6.c6.6c.38;9:....c6.c6.c6.6c.6c.6c.38.38.38.10;9:..."
        ".c6.c6.c6.c6.d6.d6.d6.fe.ee.44;9:....c6.c6.6c.38.10.10.38.6c.c6.c6;9:....c3.c3.66.3c.18.18.18.18.18.18;9:....f"
        "e.c0.c0.60.30.18.c.6.6.fe;9:...7c.c.c.c.c.c.c.c.c.c.c.7c;9:....3.6.6.c.18.18.30.60.60.c0;9:...3c.30.30.30.30.3"
        "0.30.30.30.30.30.3c;9:....18.3c.66.c3;9:..............ff;9:.c.18.30;9:.......7c.c0.c0.fc.c6.c6.fc;9:....6.6.6."
        "7e.c6.c6.c6.c6.c6.7e;9:.......7c.c6.6.6.6.c6.7c;9:....c0.c0.c0.fc.c6.c6.c6.c6.c6.fc;9:.......7c.c6.c6.fe.6.c6."
        "7c;9:....38.6c.6c.c.c.1e.c.c.c.c;9:.......fc.66.66.66.3c.6.7c.c6.c6.7c;9:....6.6.6.7e.c6.c6.c6.c6.c6.c6;9:...."
        "18.18..1e.18.18.18.18.18.7e;9:....60.60..70.60.60.60.60.60.60.6c.6c.38;9:....6.6.6.66.36.1e.1e.36.66.c6;9:...."
        "1e.18.18.18.18.18.18.18.18.7e;9:.......7f.db.db.db.db.db.c3;9:.......76.ce.c6.c6.c6.c6.c6;9:.......38.6c.c6.c6"
        ".c6.6c.38;9:.......3e.66.c6.c6.c6.66.3e.6.6.6;9:.......f8.cc.c6.c6.c6.cc.f8.c0.c0.c0;9:.......76.dc.c.c.c.c.c;"
        "9:.......7c.c6.6.7c.c0.c6.7c;9:.....18.18.7e.18.18.18.18.d8.70;9:.......c6.c6.c6.c6.c6.c6.fc;9:.......c6.c6.6c"
        ".6c.38.38.10;9:.......c3.c3.db.db.db.ff.66;9:.......c6.6c.38.10.38.6c.c6;9:.......c6.c6.6c.6c.6c.38.38.18.1a.c"
        ";9:.......7e.60.30.18.c.6.7e;9:...78.c.c.c.c.6.c.c.c.c.78;9:...18.18.18.18.18.18.18.18.18.18.18.18;9:...e.18.1"
        "8.18.18.70.18.18.18.18.e;9:....ce.db.73")),
}
_GL = {}
for _z, (_h, _d) in _GLYPHS.items():
    _GL[_z] = {}
    for _o, _e in enumerate(_d.split(";")):
        _a, _r = _e.split(":")
        _GL[_z][chr(32 + _o)] = (int(_a, 16), [int(v, 16) if v else 0 for v in _r.split(".")] if _r else [])


def draw_string(x, y, s, c=(0, 0, 0), size="medium"):
    """Text drawn in pixels (see _GLYPHS), like on the calculator."""
    G, col = _GL.get(size, _GL["medium"]), _hex(c)
    for ch in s:
        a, rows = G.get(ch, G["?"])
        for j, m in enumerate(rows):
            yy = y + j
            if m and 0 <= yy < _H:
                r, i = _pix[yy], x
                while m:
                    if m & 1 and 0 <= i < _W:
                        r[i] = col
                    m, i = m >> 1, i + 1
                _dirty.add(yy)
        x += a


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


# font -> (digit width, ink top, ink height, 8's first + last ink column + 1),
# like the calculator measures it, from the 8's pixels
FM = {}
for _z, _g in _GL.items():
    _r = _g["8"][1]; _t = [k for k in range(len(_r)) if _r[k]]; _c = [i for i in range(16) if any(v >> i & 1 for v in _r)]
    FM[_z] = (_g["8"][0], _t[0], _t[-1] - _t[0] + 1, _c[0] + _c[-1] + 1)


def tw(s, z):
    """Width of text in calculator pixels."""
    G = _GL[z]
    return sum(G.get(c, G["?"])[0] for c in s)


AW = {_z: {_c: _g[_c][0] for _c in _g} for _z, _g in _GL.items()}  # font -> each character's width (the calculator measures it, like FM)


PACE = 1  # on PC sleep() is real time (the calculator uses 0.13, see its file)
TL = 0  # (the calculator fills strips with a font character; here pixels are quick)
def rect(x, y, w, h, c, px=0):
    sp, r = set_pixel, range(max(0, x), min(384, x + w))  # a local name is faster to call
    for j in range(max(0, y), min(192, y + h)):
        for i in r: sp(i, j, c)
_HERE, _GAMES = os.path.dirname(os.path.abspath(__file__)), {}  # _GAMES: module name -> that game's process
def resume(): welcome(); main()  # (the calculator comes back here after AC)
hub = None  # (the calculator's HOME pausing: on PC each game pauses itself, see the games' files)
key = getkey  # (the calculator's notes SHIFT here, for SHIFT+AC)
def keepcode(): note("Save codes are for the calculator"); sleep(1.5)  # on PC the games run as their own windows; their scores last while Home is open
def launch(e, paused=None):  # open game e in its own window; the home window hides meanwhile. The game's process keeps running (hidden) after you
    _down.clear(); _root.withdraw(); _root.update()  # quit it, so its scores, saves and settings are still there next time
    p, d = _GAMES.get(e[1]), os.path.join(_HERE, "..", e[2])
    if p and p.poll() is None: p.stdin.write("open\n"); p.stdin.flush()
    else: p = _GAMES[e[1]] = subprocess.Popen([sys.executable, e[3]], cwd=d, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=dict(os.environ, CALC_GAMES_HOME="1"))
    for line in p.stdout:  # wait till it's back at the home screen; pass on anything else it prints (a game may print messages)
        if line == "home\n": break
        sys.stdout.write(line); sys.stdout.flush()
    _root.deiconify(); _root.lift(); _root.focus_force(); _root.update(); _down.clear()
# ===================== home (same as calculator) =====================
W, H, COLS, CW, RH = 384, 192, 4, 96, 64  # screen, grid columns, cell width and row height (3 rows fill the screen)
OK, BACK, KILL, WHITE, INK, SAVEK = (95, 24), (64, 22), 74, (255, 255, 255), (0, 0, 0), 21  # SAVEK: the SETTINGS key shows the save code
MOVE = {14: (0, -1), 34: (0, 1), 23: (-1, 0), 25: (1, 0)}  # arrows
NUM = (81, 82, 83, 71, 72, 73, 61, 62, 63, 91)  # the keys 1-9 and 0: open app 1-10 straight away
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # "rrggbb" -> (r, g, b)
def rbox(x, y, w, h, c):  # a box with rounded corners
    rect(x + 2, y, w - 4, h, c)
    for i, k in ((1, 1), (0, 2)): rect(x + i, y + k, 1, h - 2 * k, c); rect(x + w - 1 - i, y + k, 1, h - 2 * k, c)
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
# ---- icons: each draws its 36x28 picture with its top left at x, y, on the white screen (or the black box of the picked app) ----
def ic_pack(x, y):  # coloured blocks fitted into a 5x4 grid
    rect(x + 2, y + 1, 31, 25, hx("e6e6ee")); G = hx("8c8ca0")
    for c, r, w, h, k in ((0, 0, 1, 3, "3c78dc"), (1, 1, 1, 1, "3c78dc"), (0, 3, 3, 1, "f08c1e"), (1, 2, 1, 1, "f08c1e"), (3, 1, 2, 2, "e63c3c"), (4, 3, 1, 1, "28a08c")): rect(x + 2 + 6 * c, y + 1 + 6 * r, 6 * w, 6 * h, hx(k))
    for k in range(6): rect(x + 2 + 6 * k, y + 1, 1, 25, G); rect(x + 2, y + 1 + 6 * k, 31, 1, G) if k < 5 else 0  # grid lines
def ic_boom(x, y):  # a cannon on the left hill, the shell's dotted arc, a burst on the right hill
    G = hx("3caa50"); rect(x, y + 22, 14, 6, G); rect(x + 2, y + 19, 9, 3, G); rect(x + 23, y + 23, 13, 5, G); rect(x + 26, y + 21, 8, 2, G)  # hills
    C = hx("6e7d96"); rect(x + 4, y + 15, 6, 4, C); rect(x + 7, y + 13, 4, 3, C); rect(x + 9, y + 11, 4, 3, C)  # cannon
    for a, b in ((14, 7), (17, 4), (21, 3), (25, 4), (28, 7), (30, 11)): rect(x + a, y + b, 2, 2, hx("f08c1e"))  # shell arc
    R = hx("e63c3c"); rect(x + 26, y + 17, 10, 2, R); rect(x + 30, y + 13, 2, 8, R); rect(x + 28, y + 15, 6, 6, R); rect(x + 29, y + 16, 4, 4, hx("ffd23c"))  # burst
def ic_bricks(x, y):  # three rows of bricks (one knocked out), the ball and the paddle
    for i in range(12): rect(x + 2 + i % 4 * 8, y + 1 + i // 4 * 5, 7, 4, hx(("e63c3c", "f08c1e", "3c78dc")[i // 4])) if i != 9 else 0
    B = hx("8c8c9a"); rect(x + 22, y + 16, 2, 4, B); rect(x + 21, y + 17, 4, 2, B); rect(x + 10, y + 24, 16, 3, hx("28a0b4"))  # ball, paddle
def ic_chat(x, y):  # two speech bubbles, the front one with three dots
    O = hx("f08c1e"); rbox(x + 14, y + 10, 22, 14, O); rect(x + 28, y + 24, 4, 2, O); rect(x + 30, y + 26, 2, 2, O)
    B = hx("3c78dc"); rbox(x, y + 1, 26, 17, B); rect(x + 4, y + 18, 6, 2, B); rect(x + 4, y + 20, 4, 2, B); rect(x + 4, y + 22, 2, 2, B)
    for a in (5, 11, 17): rect(x + a, y + 8, 4, 4, WHITE)  # dots
def ic_chess(x, y):  # a knight
    K = hx("b4783c")
    for r, a, b in ((0, 11, 15), (1, 9, 17), (2, 7, 19), (3, 5, 21), (4, 3, 21), (5, 3, 21), (6, 5, 7), (6, 13, 21), (7, 11, 21), (8, 9, 21), (10, 9, 23)): rect(x + 6 + a - 3, y + 2 * r, b - a, 2 if r != 8 else 4, K)
    rect(x + 13, y + 6, 2, 2, WHITE); rect(x + 6, y + 24, 22, 4, hx("8c6e50"))  # eye, base
def ic_mines(x, y):  # Mine Finder: a 3x2 field (grey: hidden, pale: open) with a flag, a blue 1 and a mine gone off on red
    rect(x + 1, y + 1, 32, 25, hx("5a6478")); R, B, h, o = hx("e63c32"), hx("1e50dc"), hx("aab4c3"), hx("f0f3f8"); C = (h, o, h, o, R, h)
    for i in range(6): rect(x + 2 + i % 3 * 10, y + 2 + i // 3 * 12, 9, 11, C[i])  # the cells
    rect(x + 5, y + 3, 1, 8, INK); rect(x + 6, y + 3, 3, 4, R); rect(x + 9, y + 4, 1, 2, R); rect(x + 3, y + 10, 6, 2, INK); rect(x + 15, y + 4, 2, 7, B); rect(x + 14, y + 5, 1, 1, B); rect(x + 13, y + 10, 6, 1, B)  # flag, 1
    rect(x + 13, y + 17, 7, 5, INK); rect(x + 14, y + 16, 5, 7, INK); rect(x + 12, y + 19, 9, 1, INK); rect(x + 16, y + 15, 1, 9, INK); rect(x + 14, y + 17, 2, 2, WHITE)  # mine
def ic_lander(x, y):  # Moon Drop: a blue cabin on a gold descent stage, grey legs, a flame, and the landing pad below
    rbox(x + 12, y + 1, 12, 8, hx("3c78dc")); rect(x + 16, y + 3, 4, 3, hx("aadcff")); rect(x + 10, y + 9, 16, 5, hx("e6a01e"))  # cabin, window, stage
    G = hx("96a0af"); rect(x + 8, y + 12, 2, 4, G); rect(x + 6, y + 15, 2, 4, G); rect(x + 3, y + 19, 5, 1, G); rect(x + 26, y + 12, 2, 4, G); rect(x + 28, y + 15, 2, 4, G); rect(x + 28, y + 19, 5, 1, G)  # legs
    rect(x + 14, y + 14, 8, 3, hx("f05a28")); rect(x + 15, y + 17, 6, 2, hx("f0962d")); rect(x + 16, y + 19, 4, 2, hx("f5c832")); rect(x + 17, y + 21, 2, 1, hx("f5c832"))  # flame
    rect(x + 1, y + 24, 34, 3, G); rect(x + 1, y + 24, 4, 1, hx("e63c32")); rect(x + 31, y + 24, 4, 1, hx("e63c32"))  # pad and its lights
def ic_slide(x, y):  # Number Slide: 2, 4, 8, 16 tiles getting warmer, with pixel digits
    T = (hx("f5c832"), hx("f0962d"), hx("eb5a32"), hx("c8283c")); D = hx("50320f")
    for i in range(4): rbox(x + 1 + i % 2 * 17, y + 1 + i // 2 * 14, 15, 12, T[i])  # the tiles
    a, b = x + 6, y + 3; rect(a, b, 5, 1, D); rect(a + 3, b + 1, 2, 2, D); rect(a, b + 3, 5, 1, D); rect(a, b + 4, 2, 2, D); rect(a, b + 6, 5, 1, D)  # 2
    a = x + 23; rect(a, b, 2, 4, D); rect(a, b + 3, 5, 1, D); rect(a + 3, b, 2, 7, D); a, b = x + 6, y + 17; rect(a, b, 5, 7, WHITE); rect(a + 2, b + 1, 1, 2, T[2]); rect(a + 2, b + 4, 1, 2, T[2])  # 4, 8
    a = x + 21; rect(a, b, 2, 7, WHITE); rect(a + 3, b, 5, 7, WHITE); rect(a + 5, b + 1, 3, 2, T[3]); rect(a + 5, b + 4, 1, 2, T[3])  # 16
def ic_paddle(x, y):  # Paddle Ball: a blue and an orange paddle, a dashed centre line, a red ball with its trail
    G = hx("96a0af"); rect(x + 1, y + 1, 34, 1, G); rect(x + 1, y + 26, 34, 1, G)  # court edges
    for k in range(4): rect(x + 17, y + 4 + k * 6, 2, 3, G)  # centre line
    rbox(x + 2, y + 4, 4, 12, hx("3c78dc")); rbox(x + 30, y + 12, 4, 12, hx("f0962d"))  # paddles
    rect(x + 11, y + 6, 2, 2, hx("f5aaaa")); rect(x + 15, y + 9, 3, 3, hx("f07878")); rbox(x + 20, y + 12, 6, 6, hx("e63c32"))  # trail, ball
def ic_snake(x, y):  # Snake: a bent green snake with an eye and tongue, and a red apple
    S, K = hx("32aa3c"), hx("1e7828"); rbox(x + 1, y + 19, 17, 6, S); rect(x + 12, y + 8, 6, 17, S); rbox(x + 12, y + 6, 13, 6, S); rbox(x + 21, y + 4, 9, 10, S)  # body, head
    rect(x + 4, y + 21, 2, 2, K); rect(x + 9, y + 21, 2, 2, K); rect(x + 14, y + 15, 2, 2, K); rect(x + 17, y + 8, 2, 2, K)  # spots
    rect(x + 25, y + 6, 3, 3, WHITE); rect(x + 26, y + 7, 2, 2, INK); rect(x + 30, y + 10, 2, 1, hx("e63c32")); rect(x + 32, y + 9, 1, 1, hx("e63c32")); rect(x + 32, y + 11, 1, 1, hx("e63c32"))  # eye, tongue
    rbox(x + 23, y + 17, 10, 9, hx("e63c32")); rect(x + 27, y + 14, 2, 3, hx("78501e")); rect(x + 29, y + 14, 3, 2, hx("32aa3c")); rect(x + 25, y + 19, 1, 2, hx("ffc8c8"))  # apple
def ic_fall(x, y):  # Block Fall: a T piece falling into a stack with a gap
    for c, r, k in ((1, 0, "b45ae6"), (0, 1, "b45ae6"), (1, 1, "b45ae6"), (2, 1, "b45ae6"), (0, 2, "3c78dc"), (0, 3, "3c78dc"), (1, 3, "3c78dc"), (3, 3, "f5c832"), (4, 3, "f5c832"), (4, 2, "f5c832"), (3, 2, "50c850"), (2, 3, "eb4650")):
        if r > 1 or c < 3: rect(x + 4 + 6 * c, y + 2 + 6 * r + 2 * (r > 1), 5, 5, hx(k))
    rect(x + 2, y + 27, 32, 1, hx("8c8ca0")); rect(x + 2, y + 2, 1, 26, hx("8c8ca0")); rect(x + 33, y + 8, 1, 20, hx("8c8ca0"))  # the well's sides and floor
def ic_hop(x, y):  # Road Hop: grass, a road with a dashed line and a red car, the yellow hopper on the grass
    G = hx("50aa50"); rect(x, y + 1, 26, 7, G); rect(x, y + 22, 36, 6, G); rect(x, y + 8, 36, 14, hx("4a4e5a"))
    for a in (2, 14, 26): rect(x + a, y + 14, 6, 1, hx("dcdce6"))
    rect(x + 3, y + 16, 12, 5, hx("e63c3c")); rect(x + 22, y + 9, 10, 4, hx("3c78dc")); rect(x + 16, y + 20, 7, 7, hx("f5c832")); rect(x + 17, y + 19, 5, 9, hx("f5c832")); rect(x + 18, y + 21, 1, 1, INK); rect(x + 20, y + 21, 1, 1, INK)
def ic_guard(x, y):  # Tower Guard: a stone tower with a red flag shooting at two enemies on the road
    G = hx("8a8a9a"); rect(x, y + 21, 36, 6, hx("c2a878")); rect(x + 4, y + 8, 13, 13, G); rect(x + 3, y + 5, 3, 3, G); rect(x + 9, y + 5, 3, 3, G); rect(x + 15, y + 5, 3, 3, G)  # road, tower
    rect(x + 8, y + 11, 5, 6, INK); rect(x + 10, y, 1, 5, INK); rect(x + 11, y, 5, 3, hx("e63c3c"))  # door, flag
    for a, b in ((19, 12), (22, 15), (25, 18)): rect(x + a, y + b, 2, 2, hx("f0b428"))  # the shot
    rect(x + 26, y + 21, 5, 5, hx("e63c3c")); rect(x + 32, y + 22, 4, 4, hx("ff9a1e"))  # enemies
def ic_nine(x, y):  # Nine Grid: a 3x3 grid of cells, one picked in orange, with a few pixel digits
    rect(x + 4, y, 28, 28, hx("46508c")); K, D = hx("e6eaf8"), hx("283050")
    for i in range(9): rect(x + 5 + i % 3 * 9, y + 1 + i // 3 * 9, 8, 8, hx("ffaa3c") if i == 4 else hx("a8d8ff") if i == 6 else K)  # the cells
    rect(x + 9, y + 2, 1, 6, D); rect(x + 8, y + 3, 1, 1, D); rect(x + 8, y + 7, 3, 1, D)  # 1
    rect(x + 25, y + 11, 4, 1, D); rect(x + 28, y + 12, 1, 2, D); rect(x + 27, y + 14, 1, 2, D); rect(x + 26, y + 16, 1, 1, D)  # 7
    rect(x + 16, y + 11, 4, 1, D); rect(x + 16, y + 11, 1, 3, D); rect(x + 16, y + 13, 4, 1, D); rect(x + 19, y + 13, 1, 3, D); rect(x + 16, y + 16, 4, 1, D)  # 5
    rect(x + 7, y + 20, 4, 1, D); rect(x + 7, y + 20, 1, 6, D); rect(x + 10, y + 20, 1, 6, D); rect(x + 7, y + 25, 4, 1, D)  # 0
# ---- the apps: name, calculator module, PC folder and file, icon; app n opens with the key n (the 10th with 0) ----
APPS = (("Block Pack", "pack", "block-pack", "pack_pc.py", ic_pack), ("Boom Valley", "boom", "boom-valley", "boom_pc.py", ic_boom),
        ("Brick Smash", "bricks", "brick-smash", "bricks_pc.py", ic_bricks), ("Calc Chat", "chat", "calc-chat", "chat_pc.py", ic_chat),
        ("Chess", "chess", "chess", "chess_pc.py", ic_chess), ("Mine Finder", "mines", "mine-finder", "mines_pc.py", ic_mines),
        ("Moon Drop", "lander", "moon-drop", "lander_pc.py", ic_lander), ("Number Slide", "slide", "number-slide", "slide_pc.py", ic_slide),
        ("Paddle Ball", "paddle", "paddle-ball", "paddle_pc.py", ic_paddle), ("Snake", "snake", "snake", "snake_pc.py", ic_snake),
        ("Block Fall", "fall", "block-fall", "fall_pc.py", ic_fall), ("Road Hop", "hop", "road-hop", "hop_pc.py", ic_hop),
        ("Tower Guard", "guard", "tower-guard", "guard_pc.py", ic_guard), ("Nine Grid", "nine", "nine-grid", "nine_pc.py", ic_nine))  # (new games go on the end, so the others keep their numbers)
SEL = [0]  # the app picked last
VIEW = [0]  # the top row of apps on the screen (3 rows fit; with more apps, the grid scrolls)
def cell(i): return i % COLS * CW, (i // COLS - VIEW[0]) * RH  # top left of app i's cell
def tile(i, on, clean=0):  # app i: its icon (on a black box when picked), its number badge and its name; clean: its place is blank already
    x, y = cell(i); a = APPS[i]; f = FM["medium"]
    if not clean: rect(x + 10, y + 1, 76, 42, WHITE)  # (the name below stays as it is)
    if on: rbox(x + 12, y + 3, 72, 38, INK)  # the picked app's box, like the calculator's
    a[4](x + 30, y + 8)
    if i < len(NUM): rbox(x + 76, y, 16, 16, WHITE); rbox(x + 77, y + 1, 14, 14, INK); ctext(x + 84, y + 8 - f[1] - f[2] // 2, "1234567890"[i], WHITE, "medium")  # badge (apps 1-10)
    if clean: label(x + CW // 2, y + 52 - f[1] - f[2] // 2, a[0])  # its name
def label(cx, y, s):  # an app's name, all in the medium font: if it's too wide for its cell, its letters (and most of all its spaces) go closer, like the calculator's own HOME
    A = AW["medium"]
    for q in (0, 1, 2, 3):
        w = [max(2, A[" "] - 3 * q) if ch == " " else A.get(ch, A["M"]) - q for ch in s]
        if sum(w) <= CW - 2: break
    x = cx - sum(w) // 2
    for ch, n in zip(s, w): draw_string(x, y, ch, INK, "medium"); x += n
def note(t):  # a message in a box in the middle of the screen
    f, w = FM["medium"], tw(t, "medium") + 16; rbox((W - w) // 2 - 1, 81, w + 2, 30, INK); rbox((W - w) // 2, 82, w, 28, WHITE)
    ctext(W // 2, 96 - f[1] - f[2] // 2, t, INK, "medium"); show_screen()
def seen(i): return VIEW[0] <= i // COLS < VIEW[0] + 3  # is app i's row on the screen?
def home(sel):  # the whole screen: the 3 rows of apps round the picked one, and an arrow at the right if there are more above or below
    clear_screen(); r = sel // COLS; VIEW[0] = min(max(VIEW[0], r - 2), r); n = (len(APPS) + COLS - 1) // COLS  # (white, and quicker than painting it)
    for i in range(VIEW[0] * COLS, min(len(APPS), (VIEW[0] + 3) * COLS)): tile(i, i == sel, 1)
    for j in range(4): (VIEW[0] > 0) and rect(W - 4 - j, 19 + j, 2 * j + 1, 1, INK); (VIEW[0] + 3 < n) and rect(W - 4 - j, H - 3 - j, 2 * j + 1, 1, INK)  # (the top one below the badge)
    show_screen()
def welcome():  # the message in homemsg.py (MSG="..."), in a box over the home screen until a key is pressed; no file or an empty one: nothing
    try: from homemsg import MSG
    except Exception: return
    L = []
    for part in str(MSG).strip().split("\n"):
        s = ""
        for word in part.split():
            while tw(word, "medium") > W - 40:  # a word wider than the box: cut it
                n = len(word) - 1
                while tw(word[:n], "medium") > W - 40: n -= 1
                if s: L.append(s); s = ""
                L.append(word[:n]); word = word[n:]
            if s and tw(s + " " + word, "medium") > W - 40: L.append(s); s = word
            else: s = s + " " + word if s else word
        L.append(s)
    if L == [""]: return
    home(SEL[0]); L = L[:10]; f = FM["medium"]; w = max([tw(s, "medium") for s in L]) + 24; h = 15 * len(L) + 14; x, y = (W - w) // 2, (H - h) // 2
    rbox(x - 1, y - 1, w + 2, h + 2, INK); rbox(x, y, w, h, WHITE)
    for i in range(len(L)): ctext(W // 2, y + 14 + 15 * i - f[1] - f[2] // 2, L[i], INK, "medium")
    show_screen(); press(tuple(range(12, 96)))
def press(ok, k=0, n=0):  # wait for a new press of one of the ok keys, handling the killswitch
    while n < 4: n = 0 if key() else n + 1; sleep(0.02 * PACE)  # up 4 reads in a row: keys bounce
    while k not in ok:
        k = key()
        if k == KILL and ok != (KILL,):  # (not while waiting for x to come back)
            rect(0, 0, W, H, INK); show_screen(); press((KILL,)); return 0  # black until x is pressed again; 0: draw it all again
    return k
def main(paused=None, go=None):  # paused: (calculator) the game paused with HOME; picking it again, or DEL, goes back to it. go: open that game at once
    names = [a[1] for a in APPS]; sel = names.index(go or paused) if (go or paused) in names else SEL[0]; home(sel) if go not in names else 0
    while True:
        k = OK[0] if go in names else press(tuple(MOVE) + OK + BACK + NUM[:len(APPS)] + (KILL, SAVEK)); go = None
        if not k: home(sel)
        elif k == SAVEK: keepcode(); home(sel)
        elif k in BACK and paused: return
        elif k in BACK: break
        elif k in OK or k in NUM:
            if k in NUM: o, sel = sel, NUM.index(k); (tile(o, 0), tile(sel, 1)) if seen(sel) else home(sel)
            SEL[0] = sel; show_screen()
            if launch(APPS[sel], paused): return
            home(sel)
        else:
            d = MOVE[k]; a = (len(APPS) + COLS - 1) // COLS * COLS; n = (sel + d[0] + d[1] * COLS) % a  # the grid wraps round
            while n >= len(APPS): n = (n + d[0] + d[1] * COLS) % a  # skip the empty cells
            if n != sel and seen(n): tile(sel, 0); tile(n, 1); sel = n; show_screen()
            elif n != sel: sel = n; home(sel)  # off the screen: scroll to its row
resume()
