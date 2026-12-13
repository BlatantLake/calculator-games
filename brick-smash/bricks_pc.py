  # BRICK SMASH - smash the bricks (PC version, needs only Python + tkinter)
# Run:  python3 bricks_pc.py
# A/D or Left/Right: move the paddle   SPACE, ENTER, W or Up: launch the ball
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# Menus: W/S or arrows to move, SPACE or ENTER to pick
# X: killswitch: the screen goes black at once, until you press X again
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
from math import sin, cos
from random import random

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Brick Smash")
_root.resizable(False, False)
_root.protocol("WM_DELETE_WINDOW", lambda: os._exit(0))
# Opened from the home screen (home/home_pc.py): quitting the game, or closing its window, hides it and goes back to the
# home screen instead of ending, so its scores, saves and settings are still there when the home screen opens it again.
_HOME, _closing = os.environ.get("CALC_GAMES_HOME"), [0]
if _HOME:
    import atexit, sys
    _root.protocol("WM_DELETE_WINDOW", lambda: _closing.__setitem__(0, 1))  # the game stops at its next key read or wait
    def _serve():  # runs when the game's main() has returned: wait hidden until the home screen opens the game again
        while True:
            _closing[0] = 0; _down.clear(); _root.withdraw(); _root.update(); sys.stdout.write("home\n"); sys.stdout.flush()
            if sys.stdin.readline().strip() != "open": os._exit(0)  # the home screen has gone
            _root.deiconify(); _root.lift(); _root.focus_force(); _root.update(); _down.clear()
            try: globals()["main"]()
            except SystemExit: pass
    atexit.register(_serve)
_cv = tk.Canvas(_root, width=_W * _S, height=_H * _S, bg="white",
                highlightthickness=0)
_root.configure(bg="black"); _cv.pack(expand=True)  # if the window manager makes the window bigger, the screen stays in the middle, on black
try: _root.attributes("-type", "dialog")  # asks tiling window managers (X11, XWayland) to float the window at its own size
except tk.TclError: pass
_img = tk.PhotoImage(width=_W * _S, height=_H * _S)
_cv.create_image(0, 0, image=_img, anchor="nw")
_down = {}          # physical keycode -> [game code, release timer]
# PC key -> calculator key code used by the game
_KEYMAP = {"h": 12, "H": 12, "Home": 12,                # HOME: back to the home screen (when opened from it)
           "w": 14, "W": 14, "Up": 14,                  # launch (menus: up)
           "x": 74, "X": 74,                            # killswitch: black screen until X is pressed again
           "a": 23, "A": 23, "Left": 23,                # paddle
           "d": 25, "D": 25, "Right": 25,
           "s": 34, "S": 34, "Down": 34,                # menus: down
           "space": 95, "Return": 95, "KP_Enter": 95,   # pick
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
    time.sleep(0.005)  # always, so a held key doesn't make each read (and the game) faster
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


KEYS = (("A D < >", "move paddle"), ("SPACE W ^", "launch ball"), ("SPACE", "pick"),
        ("ESC", "pause / quit"))  # keys, what they do
TIPS = ("Where the ball hits the paddle", "sets the angle it flies off at.")
TICK = 0.01  # the wait after each frame of play (times PACE): raise it to slow the game down, lower it to speed it up
PACE = 1  # waits inside play and key loops: on PC sleep() is real time (the calculator uses 0.13, see its file)
HELD = 0  # on PC every key read takes the same time (see getkey), so no extra wait
TL = 0  # (the calculator fills strips with a font character; here pixels are quick)
def rect(x, y, w, h, c, px=0):  # (px: pixels only, which the calculator uses to keep play loops at their pace)
    sp, r = set_pixel, range(max(0, x), min(384, x + w))  # a local name is faster to call
    for j in range(max(0, y), min(192, y + h)):
        for i in r: sp(i, j, c)
class hub:  # the HOME key (H or Home): in home mode, hide this game until the home screen opens it again, then carry on where it was
    go = None
if _HOME:
    def _go(name):
        _down.clear(); _root.withdraw(); _root.update(); sys.stdout.write("home\n"); sys.stdout.flush()
        if sys.stdin.readline().strip() != "open": os._exit(0)  # the home screen has gone
        _root.deiconify(); _root.lift(); _root.focus_force(); _root.update(); _down.clear(); return 1
    hub.go = _go
if _HOME:  # closing the window in home mode: stop the game at its next key read or wait (see _serve)
    def _stop_if_closed(f):
        def g(*a):
            if _closing[0]: raise SystemExit
            return f(*a)
        return g
    getkey, sleep, show_screen = _stop_if_closed(getkey), _stop_if_closed(sleep), _stop_if_closed(show_screen)
# ===================== game (same as calculator) =====================
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
COLS, ROWS, BW, BH, TOP, STRIP, PY = 12, 6, 30, 8, 22, 14, 176  # bricks: per row, rows, width, height, top; top bar height; paddle top
OK, BACK, LEFT, RIGHT, GO, WHITE = (95, 24), (64, 22), (23, 71), (25, 73), (95, 24, 14, 62), (255, 255, 255)  # GO: launch
PTS, TWO = (60, 50, 40, 30, 20, 10), 0  # points for a brick in each row; 2 players (taking turns, with the same keys)
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("0a0c1a dcdce6 ffffff eb4650 ff8c3c ffd23c 6edc78 50b4ff b48cff", "ffffff 5a5046 463a30 c8505a d2783c c8a032 50965a 3c78b4 8264aa",  # this game's own colours, in COMMON's order: field, paddle, ball, then the six brick rows
    "140e0a f0dcc8 fff0dc e65a46 f09640 f0c850 8cbe5a 5ab4aa b478c8", "08120c dcf0dc ffffff f06e5a f0a046 f0d250 78d26e 50c8b4 64a0f0",
    "04121e e6f8ff ffffff ff7878 ffaa5a ffdc64 78e6a0 3cdcd2 64a0ff", "fff4f8 782850 c8326e ff82a0 ffaa6e f5cd5a 78d296 64beeb 968cf5",
    "1e0e24 ffe8dc ffffff ff6464 ff9650 ffd25a a0dc78 5ac8c8 d278dc", "000000 50ff78 b4ff3c dcffa0 b4ff3c 8cf080 64dc69 46be55 2ea043",
    "000000 e6e6e6 ffffff f0f0f0 d2d2d2 b4b4b4 969696 787878 5a5a5a")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD, PAD, BALL, ROWC, HARD, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD, PAD, BALL), ROWC = t[0], c[:9], c[9:]
    HARD = [mix(x, TEXT, 0.45) for x in ROWC]  # bricks that take two hits
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
score, br, SHOWN = [0, 0, 0, 0], [0] * (COLS * ROWS), [0, 0, 0, -1, -1]  # score: P1, best, last, P2; hits left in each brick; top bar
SHB = [(i, j) for j in range(5) for i in range(5) if (i in (0, 4)) + (j in (0, 4)) < 2]  # the ball: 5x5, corners cut
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def layout(lv):  # the bricks for level lv: a different pattern each level, tougher top rows later on
    k = lv % 4
    for r in range(ROWS):
        for c in range(COLS):
            on = k == 0 or k == 1 and abs(2 * c - 11) <= 2 * r + 1 or k == 2 and (r + c // 2) % 2 == 0 or k == 3 and c % 3 != 1
            br[r * COLS + c] = on and (2 if r < (lv + 1) // 3 else 1)
def scene(a, b, t, e):  # paint the field and bricks in columns a to b-1, rows t to e-1, just after clear_screen; white needs no painting
    for x, y, w, h, c in [(a, t, b - a, e - t, FIELD)] + [(i % COLS * 32 + 1, TOP + i // COLS * 10, BW, BH, (HARD if br[i] > 1 else ROWC)[i // COLS]) for i in range(COLS * ROWS) if br[i]]:
        if c != WHITE: x0, y0 = max(a, x), max(t, y); rect(x0, y0, min(b, x + w) - x0, min(e, y + h) - y0, c)  # the field, then bricks on it
def hit(x, y):  # the brick the ball overlaps with its top left at x, y, or -1
    for px, py in ((x, y), (x + 4, y), (x, y + 4), (x + 4, y + 4)):
        q, g = py - TOP, px % 32
        if 0 <= q < 10 * ROWS and q % 10 < BH and 0 < g < 31 and br[q // 10 * COLS + px // 32]: return q // 10 * COLS + px // 32
    return -1
def smash(i, p):  # the ball hits brick i: it loses a hit, then goes, scoring for player p
    br[i] -= 1; r = i // COLS
    rect(i % COLS * 32 + 1, TOP + r * 10, BW, BH, ROWC[r] if br[i] else FIELD)
    if not br[i]: score[3 * p] += PTS[r]
def paddle(a, b, w, y0, sp=set_pixel):  # move the paddle at row y0 from left end a to b (a < 0: just draw it); only changed columns
    for x in (range(b, b + w) if a < 0 else range(min(a, b), max(a, b) + w)):
        if b <= x < b + w:
            if a < 0 or not a <= x < a + w or x in (a, a + w - 1, b, b + w - 1):  # new, or an end (ends are rounded)
                e = x == b or x == b + w - 1
                for y in range(y0, y0 + 5): sp(x, y, FIELD if e and (y == y0 or y == y0 + 4) else PAD)
        else:
            for y in range(y0, y0 + 5): sp(x, y, FIELD)
def ball(o, n, sp=set_pixel):  # move the ball from top left o to n (0: off screen), painting only the pixels that change
    O, N = {}, {}
    if o:
        for i, j in SHB: O[(o[0] + i, o[1] + j)] = 1
    if n:
        for i, j in SHB: N[(n[0] + i, n[1] + j)] = 1
    for p in O:
        if p not in N: sp(p[0], p[1], FIELD)
    for p in N:
        if p not in O: sp(p[0], p[1], BALL)
def bar(lv, lives, cur):  # the top bar: score(s), level and balls left; only what changed (2 players: whose turn it is lit up)
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s in ((0, "P1 %d" % score[0]), (1, "LEVEL %d" % (lv + 1)), (2, "P2 %d" % score[3])) if TWO else ((0, "SCORE %d" % score[0]), (1, "LEVEL %d" % (lv + 1))):
        c = ACCENT if TWO and k == 2 * cur else TEXT
        if not SHOWN[k] or SHOWN[k][0] != s or SHOWN[k][3] != c:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w, c)
    for p in range(1 + TWO):  # balls: 1 player at the right; 2 players next to each score
        if SHOWN[3 + p] != lives[p]:
            for i in range(5):
                x = (W - 11 - 8 * i, 62 + 8 * i, W - 66 - 8 * i)[p + TWO]
                for a, b in SHB: set_pixel(x + a, 4 + b, BALL if i < lives[p] else PANEL)
            SHOWN[3 + p] = lives[p]
def redraw(px, w, lv, lives, cur):  # the whole play screen
    clear_screen(); scene(0, W, STRIP, H); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0, -1, -1]; bar(lv, lives, cur); paddle(-1, px, w, PY)
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # the bricks in a window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT); paddle(-1, 64, 44, PY); ball(0, (98, 140))
    for x, y, w, h in ((0, 0, W, 10), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, W - 180, BOT - 10)):  # BG around the window, and the whole panel:
        rect(x, y, w, h, BG)  # its boxes all get drawn over it next (one big block draws fastest); then BG in the window's round corners
    for x, y, w, h in ((8, 10, 172, 172),):
        for j, k in ((0, 2), (1, 1), (h - 2, 1), (h - 1, 2)): rect(x, y + j, k, 1, BG); rect(x + w - k, y + j, k, 1, BG)
    ctext(PX + PW // 2, 6, "BRICK SMASH", TEXT, fit("BRICK SMASH", PW))
    stat(0, la, a); stat(1, lb, b)
def status(s, c, r):  # one line of info on row r, in a hollow box the shape of a button
    y, d = ROW + r * 26, mix(DIM, BG, 0.5)
    rect(PX - 4, y, W - PX + 4, 22, BG); rect(PX + 2, y, PW - 4, 1, d); rect(PX + 2, y + 21, PW - 4, 1, d)  # the outline: top, bottom, then each side
    for i, a, e in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, e - a, d); rect(PX + PW - 1 - i, y + a, 1, e - a, d)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def rd(): k = getkey(); k and sleep(HELD); return k  # read the keys; on the calculator a key down reads faster than none, so wait the difference (HELD)
def press(ok, k=0, n=0):  # wait for a new press of one of the ok keys
    if AGAIN[0]: return ok[0]  # drawing the screen again after the killswitch: no wait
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
def message(lines):  # three lines in a box in the middle of the screen; waits for OK
    m, f = FM["medium"], FM["small"]; h = 66 - m[2] - 2 * f[2]; g, t = h // 4, (H - 66) // 2; y = t + (h - 2 * g) // 2 - g
    rbox(W // 2 - 90, t, 180, 66, PANEL)
    for i in range(3):  # the three lines' ink evenly spaced in the box
        z = (m, f, f)[i]; y += g; ctext(W // 2, y - z[1], lines[i], (ACCENT, TEXT, DIM)[i], "small" if i else "medium"); y += z[2]
    show_screen(); press(OK + BACK)
def level(lv, lives, p):  # player p plays on at level lv (the bricks are already laid); lives: each player's balls (changed here)
    w, s0 = max(28, 48 - 4 * lv), min(3.4, 2.2 + 0.2 * lv)  # paddle width, ball speed: pixels a frame   returns 1: cleared,
    px, held, stuck, ob, spd, fx, fy, vx, vy = (W - w) // 2, 0, 1, 0, s0, 0.0, 0.0, 0.0, 0.0  # 0: missed and the turn or game is over, -1: quit
    again = keep(lambda: redraw(px, w, lv, lives, p), 1); again()  # (the killswitch draws it with the paddle where it is now)
    while True:
        k = rd()
        if k in BACK:
            if pause(lv): return -1
            again(); ob = 0
        held = held + 1 if k in LEFT + RIGHT else 0  # held a while: the paddle speeds up
        n = max(0, min(W - w, px + (5 if held < 6 else 9) * ((k in RIGHT) - (k in LEFT))))
        if n != px: paddle(px, n, w, PY); px = n
        if stuck:  # the ball sits on the paddle until it's launched
            fx, fy = px + w // 2 - 2.0, PY - 5.0
            if k in GO: stuck = 0; a = random() * 0.8 - 0.4; vx, vy = spd * sin(a), -spd * cos(a)
        else:
            nx = fx + vx  # move sideways, then up/down; a brick in the way turns the ball back
            if nx < 0: nx, vx = -nx, -vx
            elif nx > W - 5: nx, vx = 2 * (W - 5) - nx, -vx
            j = hit(int(nx), int(fy))
            if j < 0: fx = nx
            else: vx = -vx; smash(j, p)
            ny = fy + vy
            if ny < STRIP: ny, vy = 2 * STRIP - ny, -vy
            i = hit(int(fx), int(ny)); bx = int(fx)
            if i >= 0: vy = -vy; smash(i, p); spd = min(s0 + 1.2, spd + 0.02)
            elif vy > 0 and fy + 4 < PY <= ny + 4:  # down to the paddle's top
                if bx + 4 >= px and bx < px + w:  # off at an angle set by where it hit: up to 60 degrees from straight up
                    a = max(-1.0, min(1.0, (bx + 2 - px - w / 2) / (w / 2 + 2))) * 1.05
                    fy, vx, vy = PY - 5.0, spd * sin(a), -spd * cos(a)
                else:  # missed: with 2 players, the other one's turn if they have balls left
                    ball(ob, 0); ob, stuck = 0, 1; lives[p] -= 1; bar(lv, lives, p); show_screen(); sleep(0.6)
                    if not lives[p] or TWO and lives[1 - p]: return 0
                    continue
            else: fy = ny
            if i >= 0 or j >= 0:
                bar(lv, lives, p)
                if not max(br):  # cleared: a bonus for each ball left, and one more ball
                    ball(ob, (int(fx), int(fy))); b = 50 * lives[p] * (lv + 1); score[3 * p] += b; lives[p] = min(5, lives[p] + 1)
                    bar(lv, lives, p); message(("LEVEL %d CLEAR!" % (lv + 1), "+%d  (%s %d)" % (b, ("score", "P1", "P2")[p + TWO], score[3 * p]), "OK: next level"))
                    return 1
        n = (int(fx), int(fy))
        if n != ob: ball(ob, n); ob = n
        show_screen(); sleep(TICK * PACE)
def pause(lv):  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], score[3], "P1", "P2") if TWO else hud(score[0], lv + 1, "SCORE", "LEVEL"); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def game(two):  # one game; 2 players take turns, each on their own bricks, until both run out of balls; True to play again
    global TWO
    TWO, p, lvs, lives = two, 0, [0, 0], [3, 3 * two]; score[0] = score[3] = 0; layout(0); walls = [br[:], br[:]]
    while True:
        r = level(lvs[p], lives, p)
        if r < 0: return False
        if r: lvs[p] += 1; layout(lvs[p]); continue
        if not max(lives): break
        message(("PLAYER %d'S TURN" % (2 - p), "P1 %d    P2 %d" % (score[0], score[3]), "OK: play"))  # (before the swap: the screen still shows this wall)
        walls[p] = br[:]; p = 1 - p; br[:] = walls[p]  # swap walls: the other player carries on where they left off
    if two:
        d = score[0] - score[3]; hud(score[0], score[3], "P1", "P2")
        status("P1 WINS!" if d > 0 else "P2 WINS!" if d < 0 else "A DRAW!", ACCENT, 0); status("Levels: P1 %d, P2 %d" % (lvs[0] + 1, lvs[1] + 1), TEXT, 1)
    else:
        score[1], score[2] = max(score[1], score[0]), score[0]
        hud(score[0], score[1], "SCORE", "BEST"); status("GAME OVER", ACCENT, 0); status("Reached level %d" % (lvs[0] + 1), TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel = 0
    while True:
        layout(0); hud(score[1], score[2], "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            keep(rect)(PX, ROW, PW, 22, BG); n = menu(("1 PLAYER", "2 PLAYERS", "BACK"), 0)  # (row 0 is left empty)
            while 0 <= n < 2 and game(n): pass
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
hud, ball, status, item, controls, message = keep(hud, 1), keep(ball, re=lambda o, n: ball(0, n)), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls), keep(message)  # the draws the killswitch logs
main()
