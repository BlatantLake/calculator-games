# MINE FINDER - mine finding puzzle (PC version, needs only Python + tkinter)
# Run:  python3 mines_pc.py
# ARROWS or WASD: move the cursor
# SPACE or ENTER: open a cell, choose in menus
# F, Q, E or TAB: flag a cell
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# X: killswitch: the screen goes black at once, until you press X again
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
from random import randint

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Mine Finder")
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
           "Left": 23, "Right": 25, "Up": 14, "Down": 34,
           "x": 74, "X": 74,  # killswitch: black screen until X is pressed again
           "a": 23, "d": 25, "w": 14, "s": 34,
           "A": 23, "D": 25, "W": 14, "S": 34,
           "q": 13, "e": 15, "Q": 13, "E": 15, "Tab": 15, "f": 13, "F": 13,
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
        d[1] = _root.after(30, lambda: _down.pop(c, None))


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


KEYS = (("ARROWS", "move cursor"), ("W A S D", "move cursor"), ("SPACE", "open cell"),
        ("F Q E", "flag mine"), ("ESC", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("A number counts the mines", "in the 8 cells around it.")
REP = (6, 1)  # a held key's waits before it repeats (first, then the rest)
PACE = 1  # waits inside play and key loops: on PC sleep() is real time (the calculator uses 0.13, see its file)
TL = 0  # (the calculator fills strips with a font character; here pixels are quick)
def rect(x, y, w, h, c):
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
W, H = 384, 192
PX, PW, BOT = 188, 188, 182  # panel left and width, bottom of the panel's rows
LV = (("EASY", 9, 10, 19), ("MEDIUM", 12, 22, 14), ("HARD", 16, 40, 11))  # name, cells per side, mines, cell size
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("2e365a 4a5690 20263e 64b4ff 6edc78 ff6e6e c88cff ffb43c 50dcdc f0f0f0 a0a0b4", "c8bcac d8ccba faf6ee 2850c8 2a8c3c c82828 1e2878 8c2814 1e8282 302820 787068",
    "5a402c 8c6446 34261e 78b4ff 8cd26e ff7864 d2a0ff ffc850 64dcd2 fff0dc b4a08c", "284230 3c6448 1a2c20 78c8ff 8ce678 ff7864 d2a0ff ffc850 64e6d2 f5f5dc a0b4a0",
    "1e4660 2e6482 0e2638 64c8ff 78e6a0 ff7878 c8a0ff ffc864 3cdcd2 f0faff 8cb4c8", "ecbacc f0b4cc fff4f8 3c64d2 28965a d23246 6432a0 a0461e 1e8c96 501e3c 8c6478",
    "5a2d50 7a3c6a 3a1c38 78b4ff 8ce68c ff6e6e d2a0ff ffc850 64dcdc fff0e6 c8a0b4", "145a1e 1e6e28 061006 50ff78 b4ff3c ff5032 3cdcd2 ffdc3c dcffa0 ffffff 289646",
    "3c3c3c 5a5a5a 1e1e1e ffffff e6e6e6 d2d2d2 bebebe aaaaaa 969696 828282 6e6e6e")  # this game's own colours, in COMMON's order: FRAME, COVER, EMPTY, then the colours of the numbers 1-8
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, FRAME, COVER, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, NUM, HI, LO, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FRAME, COVER, EMPTY), NUM = t[0], c[:9], c[9:]
    HI, LO = mix(COVER, (255, 255, 255), 0.3), mix(COVER, (0, 0, 0), 0.3)  # a covered cell's light and dark edges
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # text on a picked item
set_theme(0)
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1), 14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
FLAG = (13, 15, 72)  # |<, >| and 5
BACK, OK = (64, 22), (95, 24)  # DEL and back keys, EXE and OK
def nbrs(i, n):  # the cells around cell i on an n x n board
    r, c = divmod(i, n)
    return [a * n + b for a in (r - 1, r, r + 1) for b in (c - 1, c, c + 1) if 0 <= a < n and 0 <= b < n and (a, b) != (r, c)]
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def geo(n):  # set up the board for level n and draw it
    global N, CS, BX, BY, NB, FONT, drawn
    N, CS = LV[n][1], LV[n][3]; s = N * CS + 1
    BX, BY, NB = (PX - 4 - s) // 2, (H - s) // 2, [nbrs(i, N) for i in range(N * N)]
    FONT = "medium" if FM["medium"][2] <= CS - 8 else "small"
    drawn = [-1] * (N * N); scene()
def flag(x, y, e, c):  # a flag on a pole, in the cell at x, y with side e
    t, b, p, u = y + e // 5, y + e * 7 // 10, x + e * 3 // 5, max(1, e // 10)
    h = (b - t) * 2 // 3
    for j in range(h): w = 1 + (e * 2 // 5) * (h // 2 - abs(j - h // 2)) // max(1, h // 2); rect(p - w, t + j, w, 1, c)
    rect(p, t, u, b - t, TEXT); rect(p - e // 5, b, e * 2 // 5 + u, u, TEXT)
def bomb(x, y, e):  # a round mine with spikes
    cx, cy, r = x + e // 2, y + e // 2, e * 3 // 10
    for j in range(-r, r + 1): w = int((r * r - j * j) ** 0.5); rect(cx - w, cy + j, 2 * w + 1, 1, TEXT)
    rect(cx - r - 1, cy, 2 * r + 3, 1, TEXT); rect(cx, cy - r - 1, 1, 2 * r + 3, TEXT)
# cell looks: 0-8 open with that many mines around, 9 covered, 10 flag, 11 mine, 12 hit mine, 13 wrong flag; +20 cursor
def cell(i, s):
    x, y, e = BX + 1 + i % N * CS, BY + 1 + i // N * CS, CS - 1
    k, b = s % 20, 1 if e < 12 else 2  # b: width of the edges
    if k in (9, 10, 13):  # covered: light top and left edges, dark bottom and right
        c = mix(COVER, BAD, 0.5) if k == 13 else COVER
        for u, v, w, h, f in ((0, 0, e - b, b, HI), (0, b, b, e - 2 * b, HI), (b, b, e - 2 * b, e - 2 * b, c), (e - b, 0, b, e - b, LO), (0, e - b, e, b, LO)): rect(x + u, y + v, w, h, f)
        if k > 9: flag(x, y, e, BAD if k == 10 else TEXT)
    else:
        rect(x, y, e, e, BAD if k == 12 else EMPTY)
        if 0 < k < 9: d = str(k); draw_string(x + (e - FM[FONT][3]) // 2, y + (e - FM[FONT][2]) // 2 - FM[FONT][1], d, NUM[k - 1], FONT)
        elif k > 10: bomb(x, y, e)
    if s >= 20: rect(x, y, e, b, ACCENT); rect(x, y + e - b, e, b, ACCENT); rect(x, y, b, e, ACCENT); rect(x + e - b, y, b, e, ACCENT)
def show_board(v):
    for i in range(N * N):
        if drawn[i] != v[i]: cell(i, v[i]); drawn[i] = v[i]
def scene():  # background and board lines; the cells and panel go on top
    s = N * CS + 1; rect(0, 0, PX - 4, H, BG); rect(BX, BY, s, s, FRAME)  # board lines: all of the board, the cells go on top (big blocks are quicker)
    for i in range(N * N): drawn[i] = -1
SHOWN = {}  # what each stat (3-4) and status row (5-8) shows; forgotten when the panel is cleared
def clear_panel(y0, boxes=()):  # BG from row y0 down, boxes (x, y, w, h) too: they all get drawn next, on top, leaving BG in their round corners (one big block is quicker)
    rect(PX - 4, y0, W - PX + 4, H - y0, BG); SHOWN.clear()
def stat(k, label, val):
    w, s, o = (PW - 6) // 2, str(val), SHOWN.get(3 + k)
    if o == (label, s): return
    x, j, SHOWN[3 + k] = PX + k * (w + 6), 0 if o is None or o[0] != label else 21 + min(FM["small"][1], FM["medium"][1]), (label, s)
    rbox(x, 34, w, ROW - 38, PANEL, j)  # ends 4 pixels above row 0; same label: from just above the value down
    if not j: ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
ROWS = [(PX, ROW + 26 * r, PW, 22) for r in range(4)]  # boxes for clear_panel
def status(s, c, r=3):  # one line of info in a hollow box on row r: the shape of a button, can't be picked
    y, o = ROW + r * 26, (s, c)
    if SHOWN.get(5 + r) == o: return  # already shows it
    if 5 + r not in SHOWN:  # a new box, the panel cleared around it: its outline and the inside's top and bottom
        e = mix(DIM, BG, 0.5); rect(PX + 2, y, PW - 4, 1, e); rect(PX + 2, y + 21, PW - 4, 1, e)  # the outline: top, bottom, then each side
        for i, a, f in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, f - a, e); rect(PX + PW - 1 - i, y + a, 1, f - a, e)
        rect(PX + 2, y + 1, PW - 4, 1, BG); rect(PX + 2, y + 20, PW - 4, 1, BG)
    rect(PX + 1, y + 2, PW - 2, 18, BG); SHOWN[5 + r] = o  # the inside, taking any old text away
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
held = [0, 0]  # last key pressed, how many times it has repeated
def press(ok, rep=()):  # wait for a new key press; a key in rep repeats while it's held
    t = REP[held[1] > 0] if held[0] in rep else 0  # held: first repeat waits longer
    while t and getkey() == held[0]: t -= 1; sleep(0.05 * PACE)
    if held[0] in rep and not t: held[1] += 1; return held[0]
    if AGAIN[0]: return ok[0]  # drawing the screen again after the killswitch: no wait
    held[0], held[1], n = 0, 0, 0
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02 * PACE)  # up 4 reads in a row: keys bounce
    while held[0] not in ok: held[0] = getkey()
    return held[0]
def item(y, s, on):
    rbox(PX, y, PW, 22, ACCENT if on else PANEL)
    ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the board
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0); sel = (sel + (1 if k in (34, 82) else -1)) % len(items)
        item(y0 + sel * 26, items[sel], 1)
def hud(a, b, la="MINES", lb="SAFE LEFT"):  # title and stats, the 4 rows cleared below them
    clear_panel(0, [(PX + k * 97, 34, 91, ROW - 38) for k in (0, 1)] + ROWS)
    ctext(PX + PW // 2, 6, "MINE FINDER", TEXT, fit("MINE FINDER", PW))
    stat(0, la, a); stat(1, lb, b)
def view(cur, over):  # the look of each cell (cur: cursor cell or -1; over: the game has ended, show the mines)
    v = []
    for i in range(N * N):
        s, m = ST[i], MN[i]
        v.append((12 if m else CNT[i]) if s == 1 else ((13 if over and not m else 10) if s == 2 else (11 if over and m else 9)))
    if cur >= 0: v[cur] += 20
    return v
def reveal(i):  # open cell i and, if no mines are around it, the cells around it too; True if it's a mine
    if MN[i]: ST[i] = 1; return True
    s = [i]
    while s:
        j = s.pop()
        if ST[j]: continue
        ST[j] = 1
        if not CNT[j]: s += [k for k in NB[j] if not ST[k]]
    return False
def lay(n, safe):  # n mines, none on or next to the first cell opened
    global MN, CNT
    no = [safe] + NB[safe]; free = [i for i in range(N * N) if i not in no]
    for k in range(n): j = randint(k, len(free) - 1); free[k], free[j] = free[j], free[k]
    MN = [0] * (N * N)
    for i in free[:n]: MN[i] = 1
    CNT = [sum([MN[j] for j in NB[i]]) for i in range(N * N)]
def info(n, rec, msg):  # the 4 rows under the stats during a game
    nm, s, m = LV[n][:3]
    status("%s  %dx%d  %d mines" % (nm, s, s, m), DIM, 0)
    status("Wins: %d of %d" % tuple(rec[n][:2]), DIM, 1)
    status("Win streak: %d   Best: %d" % tuple(rec[n][2:]), DIM, 2); status(msg, ACCENT, 3)
def pause(v, a, b):
    clear_panel(ROW, ROWS)
    status("PAUSED", ACCENT, 0); sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); scene()
        hud(a, b); status("PAUSED", ACCENT, 0); show_board(v)
def play(n, rec):  # one game of level n; True to play again
    global ST, MN, CNT
    geo(n); T, M = N * N, LV[n][2]
    ST, MN, CNT, cur, first = [0] * T, [0] * T, [0] * T, N // 2 * N + N // 2, True
    hud(M, T - M); msg = "Open any cell to start"
    while True:
        flags, opened = ST.count(2), ST.count(1)
        stat(0, "MINES", M - flags); stat(1, "SAFE LEFT", T - M - opened); info(n, rec, msg)
        show_board(view(cur, 0)); show_screen()
        k, boom = press(tuple(MOVES) + FLAG + OK + BACK, MOVES), False
        if k in BACK:
            if pause(view(cur, 0), M - flags, T - M - opened): return False
            clear_panel(ROW, ROWS)
        elif k in MOVES:
            r, c = divmod(cur, N); cur = (r + MOVES[k][0]) % N * N + (c + MOVES[k][1]) % N  # off one edge: on at the other
        elif k in FLAG:
            if ST[cur] != 1: ST[cur] = 2 - ST[cur]
        elif ST[cur] == 0:
            if first: lay(M, cur); first = False
            boom = reveal(cur)
        elif ST[cur] == 1 and CNT[cur] and len([j for j in NB[cur] if ST[j] == 2]) == CNT[cur]:
            for j in NB[cur]:  # a number with all its mines flagged: open the rest around it
                if ST[j] == 0: boom = reveal(j) or boom
        opened = ST.count(1)
        if not first: msg = "Cleared: %d%%" % (100 * opened // (T - M))
        if boom or opened == T - M:
            rec[n][1] += 1; rec[n][2] = 0 if boom else rec[n][2] + 1; rec[n][3] = max(rec[n][2:])
            if not boom:
                rec[n][0] += 1
                for i in range(T): ST[i] = 2 if MN[i] else 1  # flag every mine
            stat(0, "MINES", 0 if not boom else M - ST.count(2)); stat(1, "SAFE LEFT", T - M - opened)
            show_board(view(-1, 1)); clear_panel(ROW, ROWS)
            status("BOOM! You hit a mine" if boom else "CLEARED! Well done", BAD if boom else ACCENT, 0)
            status("Wins: %d of %d" % tuple(rec[n][:2]), TEXT, 1)
            return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def controls():  # each key as keycaps with what it does beside it, then tips
    clear_panel(34, [(PX, 34, PW, BOT - 34)]); f, z = FM["small"], "small"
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
DM = (3, 11, 13, 30, 31, 42, 56, 61, 66, 79)  # the main menu's board: mines, flagged; bottom right still covered
DEMO = [(9 if i // 9 > 5 and i % 9 > 4 else (10 if i in DM else sum([1 for j in nbrs(i, 9) if j in DM]))) for i in range(81)]
DEMO[40] += 20
def main(rec=[[0, 0, 0, 0] for i in range(3)]):  # rec, each level: wins, games played, win streak, best streak (kept for the next time main() runs)
    lv, sel = 0, 0
    geo(0)
    while True:
        show_board(DEMO)
        hud(sum([r[0] for r in rec]), sum([r[1] for r in rec]), "WINS", "PLAYED")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES)); scene()
        elif sel == 2: controls()
        else:
            clear_panel(ROW, ROWS); status("PICK A LEVEL", ACCENT, 0)
            k = menu([LV[i][0] for i in range(3)], lv)
            if k < 0: continue
            lv = k
            while play(lv, rec): pass
            geo(0)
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
hud, stat, status = keep(hud, 1, re=lambda *a: show_board([drawn[:], scene()][0]) or hud(*a)), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: (a + (3,))[2])  # the draws the killswitch logs (hud: the board first, as it shows now)
item, clear_panel, controls = keep(item, 0, lambda a: a[0]), keep(clear_panel, 0, lambda a: a[0]), keep(controls)
main()
