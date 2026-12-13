# CHESS - chess against the CPU or a friend (PC version, needs only Python + tkinter)
# Run:  python3 chess_pc.py
# ARROWS or WASD: move the cursor
# Q / E or TAB: jump to the previous / next piece that can move
# SPACE or ENTER: pick a piece, then move it there; choose in menus
# ESC or BACKSPACE: drop the picked piece, pause menu (undo, themes, quit game), in the main menu: quit
# X: killswitch: the screen goes black at once, until you press X again
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Chess")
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
           "q": 13, "e": 15, "Q": 13, "E": 15, "Tab": 15,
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


KEYS = (("ARROWS", "move cursor"), ("W A S D", "move cursor"), ("Q E TAB", "next piece"),
        ("SPACE", "pick / move"), ("ESC", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Pause menu: undo or save",)
SAVES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chsaves.txt")  # saved games: a name and a code on each line
PACE, REP = 1, (6, 1)  # waits inside play and key loops: on PC sleep() is real time (the calculator uses 0.13, see its file); REP: a held key's waits before it repeats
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
W, H, CS, BX, BY = 384, 192, 21, 8, 11  # screen, board cell size and corner
PX, PW, BOT, ROW = 188, 188, BY + 8 * CS + 1, BY + 8 * CS - 99  # panel left, width; board bottom; top of the 4 rows
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("2e365a a0aed6 58689e", "c8bcac faf6ee c4b6a0", "5a402c eed8b2 b58863", "3c5042 ebecd0 779556", "1e4660 c8e6f0 4a8caa",  # this game's own colours, in COMMON's order: FRAME, LIGHT and DARK squares
    "ecbacc fff0f5 e6a0be", "5a2d50 ffdcc8 c8786e", "145a1e 78c88c 1e5a28", "3c3c3c dcdcdc 787878")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, FRAME, LIGHT, DARK, PANEL, TEXT, DIM, ACCENT, BAD, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FRAME, LIGHT, DARK) = t[0], [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255); scene()  # SEL: text on a picked item
ART = (  # 16x16 pictures of the pieces (pawn, knight, bishop, rook, queen, king), 15 rows of 4 hex digits
"00000000000003c007e007e003c007e003c003c007e00ff00ff01ff81ff80000014003f007f80ffc1dfc3ffc3efc1cfc01f803f007f00ff81ffc1ffc"
"0000018003c007600ef00df00ff007e003c007e007e00ff01ff83ffc3ffc000000001bd81bd81ff80ff007e007e007e007e007e00ff01ff83ffc3ffc"
"00002184318c33cc3bdc3ffc1ff81ff80ff007e00ff00ff01ff83ffc3ffc018003c001803dbc7ffe7ffe7ffe3ffc1ff80ff007e00ff01ff83ffc3ffc")
from chesslib import *  # the rules, the CPU and save codes (chesslib.py)
def pic(on, n): return [(x, y, any(not (0 <= x + a < n and 0 <= y + b < n and on(x + a, y + b)) for a, b in ST))  # n x n picture's
                         for y in range(n) for x in range(n) if on(x, y)]  # pixels: (x, y, on the edge)
SPR, MINI = [0], [0]  # each piece's picture and a half size one for the pieces taken
for a in range(0, 360, 60):
    g = [int(ART[a + i * 4:a + i * 4 + 4], 16) for i in range(15)] + [0]
    SPR.append(pic(lambda x, y: g[y] >> (15 - x) & 1, 16))
    MINI.append(pic(lambda x, y: g[2 * y] >> (15 - 2 * x) & 3 or g[2 * y + 1] >> (14 - 2 * x) & 1, 8))
CELL = []  # each look of a square as runs (row, x from, x to, colour) of piece or dot on its 20 rows; colours: 0 1 piece fill and
for v in range(8):  # edge, 2 square, 3 dot, 4 outline. v: piece 0-6, 7 an empty square with a dot
    g = [[4 if min(x, y, 19 - x, 19 - y) < 2 else 3 if v > 6 and 7 < x < 12 and 7 < y < 12 else 2 for x in range(20)] for y in range(20)]
    for x, y, e in SPR[v] if 0 < v < 7 else (): g[y + 2][x + 2] = int(e)
    CELL.append([(j, a, e, g[j][a]) for j in range(20) for c in [[0] + [a for a in range(1, 20) if g[j][a] != g[j][a - 1]]] for a, e in zip(c, c[1:] + [20]) if g[j][a] in (0, 1, 3)])
drawn, pan, held = [None] * 64, [None] * 8, [0, 0]  # what each cell and the panel (theme, title, 2 stats, 4 rows) show
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1), 14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
SWAP, BACK, OK, INK = {13: -1, 15: 1}, (64, 22), (95, 24), (((248, 244, 234), (30, 30, 30)), ((60, 60, 66), (0, 0, 0)))  # |< >|, DEL back, EXE OK keys; INK: pieces' fill, edge
def sq(i): return "abcdefgh"[i % 8] + str(8 - i // 8)
def note(b, m):  # move text, like Ng1-f3 or e7xd8=Q
    f, t, k = m; return ("O-O" if t > f else "O-O-O") if k == 8 else NAME[abs(b[f])].strip() + sq(f) + "-x"[int(b[t] != 0 or k == 7)] + sq(t) + ("=" + NAME[k]) * (1 < k < 6)
def rbox(x, y, w, h, c, f=None):  # box with rounded corners; f: fill colour inside a 1 pixel outline. The middle, then columns either side
    if f is None: rect(x + 2, y, w - 4, h, c); S = ((1, 1, h - 1, c), (0, 2, h - 2, c))  # (column, from row, to row, colour)
    else: rect(x + 3, y + 1, w - 6, h - 2, f); rect(x + 2, y, w - 4, 1, c); rect(x + 2, y + h - 1, w - 4, 1, c); S = ((0, 2, h - 2, c), (1, 1, 3, c), (1, 3, h - 3, f), (1, h - 3, h - 1, c), (2, 1, 2, c), (2, 2, h - 2, f), (2, h - 2, h - 1, c))
    for i, a, b, e in S: rect(x + i, y + a, 1, b - a, e); rect(x + w - 1 - i, y + a, 1, b - a, e)
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def cell(i, v):  # v: piece, look (1 last move, 2 picked, 3 king in check), cursor, can move here
    (p, look, cur, dot), x, y = v, BX + 1 + i % 8 * CS, BY + 1 + i // 8 * CS
    c = LIGHT if (i // 8 + i % 8) % 2 == 0 else DARK; c = mix(c, BAD if look == 3 else ACCENT, (0.35, 0.6, 0.6)[look - 1]) if look else c
    d, g = mix(c, (0, 0, 0), 0.35), CELL[7 if dot and not p else abs(p)]
    k = INK[p < 0] + (c, d, ACCENT if cur else d if dot and p else c)  # an outline for the cursor or a piece to take
    rect(x, y, 20, 20, c)  # the square, its outline, then the piece and dot
    for u, v, w, h in ((0, 0, 20, 2), (0, 18, 20, 2), (0, 2, 2, 16), (18, 2, 2, 16)) if k[4] != c else (): rect(x + u, y + v, w, h, k[4])
    for j, a, e, n in g: rect(x + a, y + j, e - a, 1, k[n])
def show_board(b, last=None, pick=-1, chk=-1, cur=-1, dots=()):
    for i in range(64):
        v = (b[i], 3 if i == chk else 2 if i == pick else 1 if last and i in last[:2] else 0, i == cur, i in dots)
        if drawn[i] != v: cell(i, v); drawn[i] = v
def scene():  # background and board lines; the cells and panel go on top
    for x, y, w, h in ((0, 0, PX - 4, BY), (0, BY, BX, BOT - BY), (BX + 8 * CS + 1, BY, PX - 5 - BX - 8 * CS, BOT - BY), (0, BOT, PX - 4, H - BOT)): rect(x, y, w, h, BG)  # around the board: the cells cover it
    rect(BX, BY, 8 * CS + 1, 8 * CS + 1, FRAME)  # board lines: the whole board, as every cell gets drawn over it next (one big block draws fastest)
    for i in range(64): drawn[i] = None
def clear_panel(y): rect(PX - 4, y, W - PX + 4, H - y, BG)
def fresh(i, key): f = pan[i] != key; pan[i] = key; return f  # does panel part i need drawing to show key?
def stat(k, label, val):
    w, s, x = (PW - 6) // 2, str(val), PX + k * (PW // 2 + 3); rbox(x, 34, w, ROW - 38, PANEL); ctext(x + w // 2, 38, label, DIM, "small"); ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def status(s, c, r=3):  # one line of info on row r, in a hollow box the shape of a button
    if fresh(4 + r, (s, c)): y = ROW + r * 26; rbox(PX, y, PW, 22, mix(DIM, BG, 0.5), BG); ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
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
    if fresh(4 + (y - ROW) // 26, (s, on)): rbox(PX, y, PW, 22, ACCENT if on else PANEL); ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the board
    if y0 < ROW: keep(rect)(PX - 4, 34, W - PX + 4, y0 - 34, BG); pan[2] = 0  # 5 items: the first covers the stats (pan[3] is its key; 0: hud clears it)
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0); sel = (sel + (1 if k in (34, 82) else -1)) % len(items); item(y0 + sel * 26, items[sel], 1)
def hud(a, b, la, lb, title="CHESS"):
    if fresh(0, th): clear_panel(0); pan[1:] = [None] * 7  # first time or a new theme
    elif pan[1] != title: rect(PX - 4, 0, W - PX + 4, 34, BG)
    if pan[2] == 0: rect(PX - 4, 34, W - PX + 4, ROW - 38, BG)  # a menu item was over the stats: clear the gaps between them
    if fresh(1, title): ctext(PX + PW // 2, 6, title, TEXT, "large")
    for k in (0, 1): fresh(2 + k, ((la, lb)[k], (a, b)[k])) and stat(k, *pan[2 + k])
def taken(b, s, y):  # small pictures of the pieces side s has lost
    if not fresh(4 + (y - ROW) // 26, (tuple(b.count(p * s) for p in (5, 4, 3, 2, 1)), s)): return
    rbox(PX, y, PW, 22, mix(DARK, PANEL, 0.4)); x = PX + 6
    for p in [p for p in (5, 4, 3, 2, 1) for n in range(BACKROW.count(p) + 8 * (p == 1) - b.count(p * s))]:
        for xx, yy, e in MINI[p]: set_pixel(x + xx, y + 7 + yy, INK[s < 0][e])
        x += 10 if x < PX + PW - 22 else 0
def play(two, lvl, todo=()):  # returns (result for white: 1 won, 0 draw, -1 lost, None: left), play again?; todo: moves to make first
    st, last, cur, quiet, hist, ml, todo, mine = start(), None, 52, 0, [], [], list(todo), 0  # hist: positions before each move, for undo; ml: the moves; mine: last move made here, not loaded
    def info(t="CHESS"): hud(len(hist) // 2 + 1, ("WHITE", "BLACK")[st[1] < 0], "MOVE", "TURN", t)
    while True:
        b, s, pick, new = st[0], st[1], -1, True
        ms, chk = legal(st), b.index(6 * s) if check(b, s) else -1
        end = ("White", "Black")[s > 0] + " wins!" if not ms and chk >= 0 else "Stalemate: draw" if not ms else \
            "Draw: no mate left" if sorted(abs(p) for p in b if abs(p) % 6) in ([], [2], [3]) else \
            "Draw: 50 moves" if quiet >= 100 else ""
        msg = end or ("CPU is thinking..." if not two and s < 0 else "Check!" if chk >= 0 else "Your move" if not two else ("White", "Black")[s < 0] + " to move")
        while True:
            if todo: m = todo.pop(0); mine = 0; break  # a loaded game: make its moves without drawing them
            if new:  # info panel: stats, pieces taken, a message and the last move
                info(); taken(b, -1, ROW); taken(b, 1, ROW + 26)
                status(msg, BAD if chk >= 0 and not end else ACCENT, 2); status("Last: " + last[2] if last else "White moves first", DIM)
            new = False; show_board(b, last, pick, chk, cur if two or s > 0 else -1, [x[1] for x in ms if x[0] == pick]); show_screen()
            if end:
                status(end, ACCENT, 0); k = menu(("PLAY AGAIN", "UNDO MOVE", "MAIN MENU"), 0)
                if k != 1: return ((-s if "wins" in end else 0) if mine else None), k == 0  # (a game loaded already over: counted before)
                m = "undo"
            elif not two and s < 0: m = cpu(st, lvl)
            else:  # the player picks a piece, then where it goes
                m, k = None, press(tuple(MOVES) + tuple(SWAP) + OK + BACK, MOVES); to = [x for x in ms if x[:2] == (pick, cur)]
                if k in BACK and pick >= 0: pick = -1
                elif k in BACK:  # pause menu, it stays open after a theme change or a save
                    while k in BACK or k in (2, 3):
                        if k == 2: set_theme((th + 1) % len(THEMES))
                        if k == 3: save(ml, 3 if two else lvl)
                        show_board(b, last, -1, chk, cur); info("PAUSED"); k = menu(("RESUME", "UNDO MOVE", "THEME: " + TN, "SAVE GAME", "MAIN MENU"), k if k in (2, 3) else 0)
                    if k == 4: return None, False
                    m, new = "undo" if k == 1 else None, True
                elif k in SWAP:  # jump to the next piece that can move
                    fr = sorted({x[0]: 0 for x in ms})
                    cur = fr[(fr.index(cur) + SWAP[k]) % len(fr)] if cur in fr else fr[0 if SWAP[k] > 0 else -1]
                elif k in MOVES: cur = max(0, min(7, cur // 8 + MOVES[k][0])) * 8 + max(0, min(7, cur % 8 + MOVES[k][1]))
                elif to:  # a pawn that reaches the end picks what it becomes
                    k = menu(("QUEEN", "ROOK", "BISHOP", "KNIGHT"), 0) if len(to) > 1 else 0
                    m, new = to[k] if k >= 0 else None, len(to) > 1
                else: pick = cur if any(x[0] == cur for x in ms) and pick != cur else -1
            if m: mine = 1; break
        while m == "undo" and hist: st, last, quiet = hist.pop(); ml.pop(); m = 1 if two or st[1] > 0 else m
        if m in ("undo", 1): continue
        hist.append((st, last, quiet)); ml.append(m); quiet = 0 if b[m[1]] or abs(b[m[0]]) == 1 else quiet + 1; last, st = (m[0], m[1], note(b, m)), make(st, m)
MEM, KEEP = [], [(hub, "CHESS")]  # saves kept in memory where files can't be written (the fx-CG100): the Shell keeps them, also with the
try: import builtins; KEEP.append((builtins, "chsaves"))  # calculator off, until it starts over (another app or the Editor). They're also
except Exception: pass  # kept on the home screen's module and on builtins, so Chess imported again (or the home screen run again) finds them
for o, a in KEEP:  # one list for all: an earlier one, with any others' saves added
    L = getattr(o, a, 0)
    if type(L) is list and L is not MEM: L.extend([x for x in MEM if x[0] not in [y[0] for y in L]]); MEM = L
for o, a in KEEP:
    try: setattr(o, a, MEM)
    except Exception: pass
def saves(file=0):  # the saved games: [[name, code], ...], from the saves file, or from memory if there is no file (unless file)
    try: f = open(SAVES); L = [l.split() for l in f.read().split("\n")]; f.close(); return [l for l in L if len(l) == 2]
    except Exception: return [] if file else [x[:] for x in MEM]
def store(L):  # keep the saves: in the file (1), or in memory if the file can't be written and read back (2)
    try: f = open(SAVES, "w"); f.write("".join(a + " " + c + "\n" for a, c in L)); f.close()
    except Exception: pass
    MEM[:] = [x[:] for x in L]; return 1 if L and saves(1) == L else 2
def page(L, p):  # lines p to p+9 of L in the panel
    pan[0] = None; rbox(PX, 34, PW, BOT - 34, PANEL)
    for i in range(p, min(p + 10, len(L))): ctext(PX + PW // 2, 40 + 13 * (i - p), L[i], TEXT, "small")
def say(L):  # lines of text in the panel, 10 at a time; any key goes on
    for p in range(0, len(L), 10): page(L, p); show_screen(); press(OK + BACK)
def typein(title, n):  # type up to n letters on keys drawn in the panel: the text, or None if left with DEL
    pan[0], s, r, c, i, t = None, "", 0, 0, 0, "_"  # (r, c): row and column of the key picked, i: its number; t: the text shown
    def key(i, on):  # key i: 0-35 the letters of ABC, 36 DEL, 37 OK
        x, y, w = PX + 1 + (i % 6 if i < 36 else 3 * (i - 36)) * 31, 34 + min(i // 6, 6) * 21, 29 if i < 36 else 91
        rbox(x, y, w, 19, ACCENT if on else PANEL); ctext(x + w // 2, y + (19 - FM["small"][2]) // 2 - FM["small"][1], ABC[i:i + 1] or ("DEL", "OK")[i - 36], SEL if on else TEXT, "small")
    def keys():  # all of it: the killswitch draws it again
        clear_panel(0); rect(PX - 4, 0, W - PX + 4, 34, BG); draw_string(PX, 2, title, DIM, "small"); draw_string(PX, 15, t, TEXT, "medium")
        for j in range(38): key(j, j == i)
    keep(keys, 1, re=lambda: anew() or keys())()
    while True:
        t = s + "_"
        while tw(t, "medium") > PW: t = t[1:]  # long text: show its end
        rect(PX - 4, 0, W - PX + 4, 34, BG); draw_string(PX, 2, title, DIM, "small"); draw_string(PX, 15, t, TEXT, "medium"); show_screen()
        k, o = press(tuple(MOVES) + OK + BACK, MOVES), i
        if k in MOVES: c = (c + MOVES[k][1] * (3 if r == 6 else 1)) % 6; r = (r + MOVES[k][0]) % 7; i = r * 6 + c if r < 6 else 36 + (c > 2)
        elif k in BACK and not s: return None
        elif k in BACK or i == 36: s = s[:-1]
        elif i == 37 and s: return s
        elif i < 36 and len(s) < n: s += ABC[i]
        if i != o: key(o, 0); key(i, 1)
def save(ml, mode):  # name the game and keep it (in the saves file, or in memory on the calculator: then also show its code)
    c, s = enc(ml, mode), typein("NAME THIS GAME:", 8)
    if not s: return
    if store([x for x in saves() if x[0] != s] + [[s, c]]) == 1: return say(["Saved as " + s, "", "To carry on with it later:", "MAIN MENU > LOAD GAME"])
    say(["Saved as " + s, "", "It stays saved with the", "calculator on or off.", "Opening another app or", "the Editor clears it.", "", "To carry on with it:", "MAIN MENU > LOAD GAME", ""]
        + ["Its code, if you want to", "write it down: LOAD GAME", "> TYPE A CODE loads it.", ""] + [" ".join(c[j:j + 5] for j in range(i, min(i + 15, len(c)), 5)) for i in range(0, len(c), 15)])
def load(info):  # pick a saved game, or type a code: (mode, moves), or None; info() draws the panel's top
    L, i, k = saves(), 0, 0
    while True:
        pan[0] = None; info(); it = ("GAME: " + L[i][0], "LOAD IT", "DELETE IT", "TYPE A CODE") if L else ("TYPE A CODE",)
        if not L: status("No saved games yet", DIM, 2)
        k = menu(it, min(k, len(it) - 1)); k += 3 * (k >= 0 and not L)
        if k < 0: return None
        if k == 0: i = (i + 1) % len(L)
        if k == 2:
            status("Delete " + L[i][0] + "?", BAD, 0); status("It can't be brought back", DIM, 1)
            if menu(("KEEP IT", "DELETE IT"), 0) == 1: L.pop(i); i = 0; store(L)
        c = L[i][1] if k == 1 else typein("TYPE THE CODE:", 999) if k == 3 else None
        g = dec(c) if c else None
        if g: return g
        if c: say(["That code isn't a saved game.", "Check it and try again."])
def controls():  # each key as keycaps with what it does beside it, then tips
    pan[0] = None; clear_panel(34); f, z = FM["small"], "small"
    def sw(s): return 0, tw(s, z) - 1  # (left, width) of the ink of s
    if "K" not in FM: FM["K"] = [([(k, sw(k)) for k in s.split()], a, sw(a)) for s, a in KEYS], [(t, sw(t)) for t in TIPS]
    K, T = FM["K"]; kw = max(sum(w + 11 for k, (l, w) in r) for r, a, b in K)  # a cap is ink + 8 wide, then a gap of 3
    x = x0 = PX + (PW - kw - 6 - max(b[1] for r, a, b in K)) // 2; y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2  # centre the whole block
    rbox(PX, 34, PW, BOT - 34, PANEL); c, m = mix(PANEL, TEXT, 0.15), (14 - f[2]) // 2 - f[1]
    for r, a, (l, w) in K:
        for k, (kl, kw2) in r:
            rbox(x, y, kw2 + 8, 16, mix(c, (0, 0, 0), 0.4)); rbox(x, y, kw2 + 8, 14, c)  # darker bottom edge
            draw_string(x + 4 - kl, y + m, k, ACCENT, z); x += kw2 + 11
        draw_string(x0 + kw + 6 - l, y + m, a, TEXT, z); x, y = x0, y + 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(T)): draw_string(PX + (PW - T[i][1][1]) // 2 - T[i][1][0], y + 5 + 14 * i, T[i][0], DIM, z)
    show_screen(); press(OK + BACK)
def main(score=[0, 0, 0], T=[2]):  # score and theme (T) are kept for the next time main() runs (from the home screen)
    pan[:] = [None] * 8; set_theme(T[0]); sel, two, lvl = 0, 0, 1  # against the CPU: won, lost, drawn (pan: main() may run again)
    while True:
        show_board(start()[0]); hud(score[0], score[1], "WON", "LOST")
        sel = menu(("PLAY", "LOAD GAME", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 4): T[0] = th; break
        if sel == 2: set_theme((th + 1) % len(THEMES))
        elif sel == 3: controls()
        else:  # k: the mode (0-2: CPU level, 3: 2 players, -1: none); ml: a loaded game's moves
            k, ml = (load(lambda: hud(score[0], score[1], "WON", "LOST")) or (-1, [])) if sel else (menu(("CPU: EASY", "CPU: NORMAL", "CPU: HARD", "2 PLAYERS"), 3 if two else lvl), [])
            two, lvl, again = k == 3 or two and k < 0, k if 0 <= k < 3 else lvl, k >= 0
            while again:
                r, again = play(two, lvl, ml); ml = []
                if r is not None and not two: score[(1, 2, 0)[r + 1]] += 1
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
def anew():  # before the panel is drawn again after the killswitch: the board as it shows now, and nothing in the panel kept
    v = drawn[:]; scene(); pan[:] = [None] * 8
    for i in range(64): drawn[i] = v[i]; v[i] and cell(i, v[i])
hud, status, item, taken, page, controls = keep(hud, 1, re=lambda *a: anew() or hud(*a)), keep(status, 0, lambda a: (a + (3,))[2]), keep(item, 0, lambda a: a[0]), keep(taken, 0, lambda a: a[2]), keep(page), keep(controls)  # the draws the killswitch logs
main()
