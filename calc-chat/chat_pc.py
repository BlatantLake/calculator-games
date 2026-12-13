# CALC CHAT (PC): the calculator's chat helper in a window the size of the calculator's screen (zoomed like the games).
# Type a message and press Enter. Needs only Python 3 with tkinter, and know.py next to it. Type help to see what it can do,
# bye (or closing the window) to stop.
import tkinter as tk, atexit, os, sys
_W, _H, _S = 384, 192, 3  # calculator screen size, zoom: the same as the games' windows
BG, TEXT, YOU = "#161a2c", "#ecf0fc", "#ffaa3c"  # NIGHT theme colours; your messages in the accent colour
root = tk.Tk(); root.title("Calc Chat"); root.resizable(False, False); root.configure(bg="black")
try: root.attributes("-type", "dialog")  # asks tiling window managers to float the window at its own size, like the games
except tk.TclError: pass
_cv = tk.Canvas(root, width=_W * _S, height=_H * _S, bg=BG, highlightthickness=0); _cv.pack(expand=True)
_img = tk.PhotoImage(width=_W * _S, height=_H * _S); _cv.create_image(0, 0, image=_img, anchor="nw")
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
_FONTS, _MET = {}, {}  # per size: character -> (width, rows); and (rows above the ink, ink height) of an 8, for the maths
for _z in _GLYPHS:
    _FONTS[_z] = _F = {}
    for _o, _e in enumerate(_GLYPHS[_z][1].split(";")):
        _a, _r = _e.split(":"); _F[chr(32 + _o)] = (int(_a, 16), [int(v, 16) if v else 0 for v in _r.split(".")] if _r else [])
    _r = [j for j, v in enumerate(_F["8"][1]) if v]; _MET[_z] = (_r[0], _r[-1] - _r[0] + 1)
_FONT = _FONTS["large"]  # the chat's letters
for _c, _b, _k in zip("\xe1\xe9\xed\xf3\xfa\xfc\xf1\xc1\xc9\xcd\xd3\xda\xdc\xd1", "aeiouunAEIOUUN", "aaaaadtaaaaadt"):  # Spanish letters: an accent, dots or a tilde on top
    _a, _r = _FONT[_b]; _r = _r[:]; _y = 4 if _b > "Z" else 1; _r[_y:_y + 2] = {"a": [48, 24], "d": [198, 198], "t": [206, 230]}[_k]; _FONT[_c] = (_a, _r)
for _c, _b in (("\xbf", "?"), ("\xa1", "!")): _a, _r = _FONT[_b]; _FONT[_c] = (_a, [0] * 3 + [int("{:09b}".format(v)[::-1], 2) for v in _r[::-1]][:11])  # upside down
_FONT["\xd7"], _FONT["\xb1"], _FONT["\xb0"], _FONT["\xf7"] = _FONT["x"], (9, [0] * 5 + [24, 24, 255, 24, 24, 0, 0, 255]), (9, [0] * 4 + [28, 54, 28]), (9, [0] * 6 + [24, 24, 0, 255, 0, 24, 24])
_LH, _CW = _GLYPHS["large"][0], _FONT["M"][0]  # line height, character width
lines, typed, prompt, sent, closed = [], [""], [""], tk.StringVar(), [False]  # lines: (text, colour) shown so far
try: import mathui  # mathui.py: the chat's maths drawn like a textbook (roots, powers, stacked fractions); without it, plain text
except ImportError: mathui = None
_MC = {}  # each reply line's maths layout (None: plain text)
def _pw(s, z): F = _FONTS[z]; return sum([F.get(ch, F["?"])[0] for ch in s])
def _math(t):
    if t not in _MC:
        if len(_MC) > 500: _MC.clear()
        try: _MC[t] = mathui.lay(t, "large", _pw, _MET, 2, _W - 6, 2 * _LH) if mathui else None
        except Exception: _MC[t] = None
    return _MC[t]
def _draw():  # the whole screen: the last lines that fit, then the line being typed with a cursor
    rows = [(t, c, _math(t) if c == TEXT else None) for t, c in lines[-_H // _LH - 1:]]
    s = prompt[0] + typed[0] + "_"; n = _W // _CW - 1
    rows += [(s[i:i + n], YOU, None) for i in range(0, len(s), n)]
    ta = sum(_MET["large"]); tb = _LH - ta  # rows above a line's baseline (under its ink), and below
    hs = [(max(ta, B.a + 1), max(tb, B.d + 1)) if B else (ta, tb) for t, c, B in rows]; k, y = len(rows), 0
    while k and y + sum(hs[k - 1]) <= _H - 4: k -= 1; y += sum(hs[k])
    pix = [[BG] * _W for _ in range(_H)]
    def sp(x, y, c):
        if 0 <= x < _W and 0 <= y < _H: pix[y][x] = c
    def ds(x, y, t, c, z="large"):  # text in the pixel font, its top left at x, y
        F = _FONTS[z]
        for ch in t:
            a, R = F.get(ch, F["?"])
            for j, v in enumerate(R):
                i = x
                while v: sp(i, y + j, c) if v & 1 else 0; v, i = v >> 1, i + 1
            x += a
    y = 2
    for (t, c, B), (a, b) in zip(rows[k:], hs[k:]):
        if B: mathui.draw(B, 4, y + a, c, ds, sp)
        else: ds(4, y, t, c)
        y += a + b
    _img.put(" ".join("{" + " ".join(v for v in r for _ in range(_S)) + "}" for r in pix for _ in range(_S)))
def print(*a):  # the chat below prints and reads through the window
    for t in " ".join([str(x) for x in a]).split("\n"): lines.append((t, TEXT))
    del lines[:-200]; _draw()
def input(p=""):  # wait (still drawing the window) until Enter is pressed
    if closed[0]: raise EOFError
    prompt[0], typed[0] = p, ""; _draw(); root.wait_variable(sent)
    if closed[0]: raise EOFError
    s = sent.get(); n = _W // _CW - 1; t = p + s; prompt[0] = typed[0] = ""
    lines.extend([(t[i:i + n], YOU) for i in range(0, max(1, len(t)), n)]); _draw(); return s
def _key(e):
    if e.keysym == "Escape" or e.keysym == "Return" and typed[0].strip().lower() == "home": _home() if os.environ.get("CALC_GAMES_HOME") else 0
    if e.keysym == "Return": sent.set(typed[0])
    elif e.keysym == "BackSpace": typed[0] = typed[0][:-1]; _draw()
    elif e.char and (" " <= e.char <= "~" or e.char in _FONT): typed[0] += e.char; _draw()
def close(): closed[0] = True; sent.set("")
_home = close  # Esc or typing home: back to the home screen (opened from it); the chat below has its own close()
root.bind("<Key>", _key); root.protocol("WM_DELETE_WINDOW", close)
def end():  # after bye: leave the goodbye on screen for a moment, then close
    try:
        if closed[0]: root.destroy()
        else: root.after(1500, root.destroy); root.mainloop()
    except tk.TclError: pass
atexit.register(end)
if os.environ.get("CALC_GAMES_HOME"):  # opened from the home screen (home/home_pc.py): after bye or closing the window, hide and wait to be opened again, still remembering the chat
    def _serve():  # (registered after end, so it runs first)
        while True:
            root.withdraw(); root.update(); sys.stdout.write("home\n"); sys.stdout.flush()
            if sys.stdin.readline().strip() != "open": os._exit(0)  # the home screen has gone
            closed[0] = False; root.deiconify(); root.lift(); root.focus_force(); main()
    atexit.register(_serve)
hub, IDLE = None, []  # (the calculator's home screen hook, and chatui.py's list of work to do while no key is down)
# ===================== chat (same as calculator) =====================
from math import sqrt, sin, cos, tan, asin, acos, atan, log, exp, pi, e, floor; from random import randint; COLS = 30  # COLS: the Shell's width in characters: lower it if lines wrap in the middle of words
def pick(L): return L[randint(0, len(L) - 1)]
def say(*parts):  # print the text in lines of up to COLS characters, breaking between words
    for para in " ".join([str(p) for p in parts]).split("\n"):
        line = ""
        for w in para.split(" "):
            while len(w) > COLS: print(line) if line else 0; line = ""; print(w[:COLS]); w = w[COLS:]
            if line and len(line) + 1 + len(w) > COLS: print(line); line = w
            else: line = line + " " + w if line else w
        print(line)
S = {"name": "", "ans": 0, "likes": [], "notes": [], "mode": "", "secret": 0, "tries": 0, "q": "", "score": [0, 0], "more": "", "n": 0, "last": None}
# ---- reading what was typed: slang, typos, plurals
SUBS = {}  # (_ is a space)
for p in ("u:you r:are ur:your im:i_am whats:what_is wats:what_is wat:what wot:what whos:who_is hows:how_is dont:do_not doesnt:does_not cant:can_not "
          "cannot:can_not isnt:is_not wont:will_not didnt:did_not thx:thanks ty:thanks pls:please plz:please ya:you yea:yeah yep:yes yup:yes nah:no "
          "nope:no gonna:going_to wanna:want_to idk:i_do_not_know abt:about bc:because cuz:because coz:because luv:love gr8:great k:ok okay:ok kk:ok "
          "its:it_is thats:that_is youre:you_are ive:i_have whys:why_is wheres:where_is wassup:what_is_up sup:what_is_up favorite:favourite "
          "color:colour colors:colours fav:favourite fave:favourite hru:how_are_you wbu:what_about_you theres:there_is whatre:what_are hii:hi "
          "hiii:hi heyy:hey helo:hello favorit:favourite favourit:favourite favrite:favourite").split():
    a, b = p.split(":"); SUBS[a] = b.replace("_", " ")
def stem(w):  # colours -> colour, studies -> study, feeling -> feel
    return w[:-3] + "y" if len(w) > 4 and w.endswith("ies") else w[:-3] if len(w) > 5 and w.endswith("ing") else w[:-1] if len(w) > 3 and w[-1] == "s" and w[-2] not in "sui" else w
TK, V = [], {}  # TALK as (triggers, replies), a trigger: (whole message?, its words stemmed, how many words); V: every word known, for typos
def ready():  # load know.py, brain.py and cat.py, and build TK and V: the chat screen comes up first, then chatui.py runs this while no key is down (or the first reply does)
    global KB, CAPS, TALK, JOKES, FACTS, RIDDLES, QUIZ, STORIES, POEMS, COMPLIMENTS, BALL, GAMES, HELP, search, babble, pre
    try: from know import KB, CAPS, TALK, JOKES, FACTS, RIDDLES, QUIZ, STORIES, POEMS, COMPLIMENTS, BALL, GAMES, HELP
    except Exception:  # no know.py (or not enough memory for it): a little to get by on
        KB, CAPS, STORIES, POEMS = (), (), ("A calculator learned to talk. It said hello to you. The end.",), ("Roses are red,\nviolets are blue,\nI'm a calculator\nand I like you.",)
        JOKES, FACTS, BALL = ("Why is six afraid of seven? Because seven ate nine.",), ("Octopuses have three hearts.",), ("Yes!", "No.", "Maybe.")
        TALK = ("hi;hello;hey|Hi{n}!", "how are you|Good, thanks! You?", "who are you;what are you|@whoami", "thanks;thank you|You're welcome!", "help;what can you do|@help", "bye;goodbye;quit;exit|@bye",
                "joke|@joke", "fact|@fact", "guess|@guess", "flip;coin|@coin", "roll;dice|@dice", "riddle|@riddle", "quiz|@quiz", "=ok;=cool;=nice|@ack", "more;tell me more|@more")
        COMPLIMENTS, RIDDLES, QUIZ, GAMES = ("You're great!",), ("What has keys but can't open locks?|piano",), ("What is 7 x 8?|56",), ("CHESS:play the CPU",)
        HELP = ("I can do maths (2(3+4)^2, 5 plus 3), solve x, convert units (5 km to mi), jokes and games.", "Put know.py next to me to teach me lots more!"); say("(know.py is missing, so I know less.)")
    try: from brain import search, babble  # brain.py: finds the best topic for a question, and guesses words to babble
    except Exception: search = babble = None
    try: from cat import pre  # cat.py: the catalog, n~ style accent shortcuts, and Spanish <-> English (with tr.py)
    except Exception: pre = None
    for t in TALK:
        a, r = t.split("|", 1); T = []
        for g in a.split(";"):
            x = g[0] == "="; g = g.lstrip("="); t = (x, g if x else " " + " ".join([stem(w) for w in g.split()]) + " ", len(g.split())); T += [] if t in T else [t]
            for w in g.split(): V[w] = 1
        TK.append((T, r.split("|")))
    for k in [e[1:e.index("=")].replace("/", " ") for e in KB] + [c.split(":")[0] for c in CAPS] + ["solve factor prime binary average median convert remember capital reverse times table letters about there their where which would could"
         " should people thing think other after before because really little world great right please thanks hello start never always every"]:
        for w in k.split(): V[w] = 1
def close(a, b):  # one letter wrong, missing, extra or two swapped
    if a[0] != b[0] or abs(len(a) - len(b)) > 1: return False
    a, b, i = (b, a, 0) if len(a) < len(b) else (a, b, 0)
    while i < len(b) and a[i] == b[i]: i += 1
    return a[i + 1:] == b[i + (len(a) == len(b)):] or len(a) == len(b) and a[i + 2:] == b[i + 2:] and a[i:i + 2] == b[i + 1:i + 2] + b[i:i + 1]
def known(w):  # a word know.py or the dictionary (idx.py) uses: not a typo (stack isn't snack, margin isn't martin)
    try: K = __import__("idx").K
    except Exception: K = ()
    return [1 for L in (KB, K, FACTS, JOKES) for e in L if " " + w in e or "/" + w in e or " " + w[:1].upper() + w[1:] in e]
OK = " blank block chair chest death dying fried greet guest hurry layer liver lover maker pride quiet quite scare scope sheep shock since spend stair stare steak stick stuck swing theme timer wound yours choir crown score sheet spare stage steal "
def fix(w):
    for v in [] if len(w) < 5 or w in V or not w.isalpha() or " " + w + " " in OK or known(w) else V:
        if close(w, v): return v
    return w
def words(m):  # lower case, no punctuation, slang spelled out, typos fixed
    m, out = m.lower().replace("'", ""), []
    for c in "?!,;:\"()": m = m.replace(c, " ")
    for w in [x.strip(".") for x in m.split()]: out += SUBS.get(w, fix(w)).split() if w else []
    return out
# ---- maths
def fact(n): return 1 if n < 2 else int(n) * fact(int(n) - 1)
def log10(x): return log(x) / log(10)
def dg(f): return lambda x: round(f(x * pi / 180), 12) + 0  # trig in degrees, like the calculator (+ 0: not -0)
def ag(f): return lambda x: f(x) * 180 / pi
def tand(x): return FN["sin"](x) / FN["cos"](x) + 0 if FN["cos"](x) else [][0]  # tan 90: Math ERROR ([][0]: an error)
FN = {"sqrt": sqrt, "sin": dg(sin), "cos": dg(cos), "tan": tand, "asin": ag(asin), "acos": ag(acos), "atan": ag(atan), "log": log10, "ln": log, "log10": log10, "exp": exp, "abs": abs, "round": round, "floor": floor, "fact": fact, "pi": pi, "e": e}
CONST = ("pi", "e", "ans", "x")
def toks(s):  # split maths into numbers, names and symbols; None if something else is in it
    T, i = [], 0
    while i < len(s):
        c, j = s[i], i + 1
        if c in "0123456789.":
            while j < len(s) and s[j] in "0123456789.": j += 1
        elif c.isalpha():
            while j < len(s) and (s[j].isalpha() or s[i:j + 1] in ("log1", "log10")): j += 1
        elif c == "*" and s[i:i + 2] == "**": j = i + 2
        elif c == " ": i = j; continue
        elif c not in "+-*/()%,": return None
        T.append(s[i:j]); i = j
    return T
def kind(t): return "n" if t[0] in "0123456789." else "v" if t in CONST else "f" if t in FN else t
def calc(s, x=None):  # the value of maths like 2(3+4)^2, 3x4 or sqrt(2)/2 (x: the unknown, else x means times); None if not maths
    T = toks(s.replace("^", "**").replace("\xd7", "*").replace("\xf7", "/").replace("%", "/100"))
    if not T or [t for t in T if t[0].isalpha() and t not in FN and t not in CONST]: return None
    T, out = ["*" if t == "x" and x is None else t for t in T], []
    if not [t for t in T if kind(t) in "nvf"]: return None
    for i in range(len(T)):  # 2pi, 3(4), (1)(2), 2sqrt(9): multiply; sqrt 9: sqrt(9); sqrt -4: sqrt(-4)
        t = T[i]; k = kind(t[1:] if t[0] == "-" and len(t) > 1 else t)
        if t == "-" and out and kind(out[-1]) == "f" and i + 1 < len(T) and kind(T[i + 1]) in "nv": T[i + 1] = "-" + T[i + 1]; continue
        if out and kind(out[-1]) == "f" and k in "nv": t = "(" + t + ")"
        elif out and kind(out[-1]) in ("n", "v", ")") and k in ("n", "v", "f", "("): out.append("*")
        out.append(t)
    env = dict(FN); env["ans"], env["x"] = S["ans"], x
    try: v = eval("".join(out), env)
    except ZeroDivisionError: return "Can't divide by zero!"
    except (ValueError, IndexError, OverflowError): v = "E"
    except Exception: return None
    if v == "E" or str(v)[-2:] == "j)": return "Math ERROR: %s is undefined (no real answer)." % s.strip()  # tan 90, sqrt -4, log 0, asin 2
    return v if isinstance(v, (int, float)) else None  # (or a message)
NUMW = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
OPS = (("what is", ""), ("how much is", ""), ("calculate", ""), ("work out", ""), ("multiplied by", "*"), ("divided by", "/"), ("to the power of", "^"),
       ("square root of", "sqrt "), ("root of", "sqrt "), ("sqrt of", "sqrt "), ("squared", "^2"), ("cubed", "^3"), ("plus", "+"), ("add", "+"),
       ("minus", "-"), ("take away", "-"), ("times", "*"), ("over", "/"), ("percent of", "% *"), ("% of", "% *"), ("half of", "0.5*"),
       ("double", "2*"), ("twice", "2*"), ("triple", "3*"), ("a hundred", "100"), ("a thousand", "1000"), ("hundred", "*100"),
       ("thousand", "*1000"), ("million", "*1000000"), ("equals", ""), ("percent", "%"), ("the", ""), ("of", ""), ("and", ""))
def wordmath(r):  # five plus three -> 5+3
    out = []
    for t in r.replace("=", " ").replace("?", " ").split():
        t = str(NUMW.index(t)) if t in NUMW else str(20 + 10 * TENS.index(t)) if t in TENS else t
        if out and t.isdigit() and len(t) == 1 and len(out[-1]) == 2 and out[-1][1] == "0" and out[-1].isdigit(): out[-1] = str(int(out[-1]) + int(t))
        else: out.append(t)
    s = " " + " ".join(out) + " "
    for a, b in OPS: s = s.replace(" " + a + " ", " " + b + " ")
    return s.strip()
def num(v): return str(int(v)) if isinstance(v, float) and v == floor(v) and abs(v) < 1e15 else "%.10g" % v if isinstance(v, float) else str(v)  # 0.3, not 0.30000000000000004
def factors(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0: out.append(d); n //= d
        d += 1 if d == 2 else 2
    return out + [n] if n > 1 else out
def base(n, b): return (base(n // b, b) if n >= b else "") + "0123456789ABCDEF"[n % b]  # n written in base b
def isnum(t): return t.replace(".", "", 1).lstrip("-").isdigit()
def nums(r): return [float(t) for t in r.replace(",", " ").split() if isnum(t)]  # the numbers in some text
U = {}  # unit: (what it measures, size in the base unit)
for g in ("len mm .001,cm .01,m metre metres meter meters 1,km kilometre kilometres kilometer kilometers 1000,in inch inches .0254,ft foot feet .3048,yd yard yards .9144",
          "len mi mile miles 1609.344", "mass g gram grams 1,kg kilo kilos kilogram kilograms 1000,lb lbs pound pounds 453.59237,oz ounce ounces 28.349523,st stone 6350.293",
          "vol ml millilitre millilitres .001,l litre litres liter liters 1,gal gallon gallons 3.785411784,cup cups .2365882",
          "time s sec secs second seconds 1,min mins minute minutes 60,h hr hrs hour hours 3600,day days 86400,week weeks 604800,year years 31557600",
          "speed kmh kph .277777778,mph .44704,ms 1", "temp c celsius 0,f fahrenheit 0,k kelvin 0"):
    k, g = g.split(" ", 1)
    for u in g.split(","): u = u.split(); U.update([(n, (k, float(u[-1]))) for n in u[:-1]])
def convert(m):  # 5 km to miles, 100 f in c, how many cm in a metre
    m = " " + m.replace("convert ", "").replace("m/s", "ms").replace("km/h", "kmh").replace("degrees ", "") + " "
    if m.startswith(" how many ") and " in " in m:
        a, b = m[10:].split(" in ", 1); b = b.split(); m = " " + " ".join((["1"] + b[1:]) if b and b[0] in ("a", "an", "one") else b) + " to " + a + " "
    for sep in (" to ", " in ", " into "):
        if sep not in m: continue
        a, w = m.split(sep, 1); a, w, i = a.strip(), w.strip(), 0
        while i < len(a) and a[i] in "0123456789.- ": i += 1
        u = a[i:].strip()
        if not isnum(a[:i].strip()) or u not in U or w not in U: return None
        v = float(a[:i])
        if U[u][0] != U[w][0]: return "I can't turn %s into %s: they measure different things." % (u, w)
        if U[u][0] == "temp":
            c = v if u[0] == "c" else (v - 32) * 5 / 9 if u[0] == "f" else v - 273.15; r = c if w[0] == "c" else c * 9 / 5 + 32 if w[0] == "f" else c + 273.15
        else: r = v * U[u][1] / U[w][1]
        S["ans"] = r; return "%s %s = %s %s" % (num(v), u, num(round(r, 6) if abs(r) < 1e9 else r), w)
def title(s): return " ".join([w.upper() if len(w) < 4 else w[:1].upper() + w[1:] for w in s.split()])
def tools(r, w):  # maths and the other things worked out rather than looked up; r: as typed (lower case), w: its words
    T, n = " " + " ".join(w) + " ", [int(x) for x in w if x.isdigit()]
    if [c for c in r if c.isdigit()] or (r.split(" ") + [""])[r.split(" ")[0] in ("now", "then", "so", "ok")] in ("expand", "factorise", "factorize", "factor", "simplify", "rationalise", "complete", "solve"):  # alg.py: algebra, surds, trig, 5!
        try: import alg; FN.update(alg.FN); v = alg.alg(r, calc, S)
        except Exception: v = None  # (no alg.py, or no memory for it)
        if v or r.startswith("solve "): return v or "I can solve things like 2x+3=11, x^2-5x+6=0 or 2x+y=7, x-y=2. Use numbers for everything except the letters you want."
    if w[0] == "factor" or "factors of" in T or "prime factors" in T:
        return "%d = %s" % (n[0], " x ".join([str(x) for x in factors(n[0])])) if n and n[0] > 1 else "Pick a whole number above 1."
    if "prime" in w and n and w[0] == "is":
        f = factors(n[0]); return ("Yes, %d is prime." % n[0]) if len(f) == 1 else "No: %d = %s" % (n[0], " x ".join([str(x) for x in f])) if f else "No, primes start at 2."
    for k, b in (("binary", 2), ("hex", 16), ("hexadecimal", 16), ("octal", 8)):
        x = [t for t in w if t not in (k, "in", "to", "into", "from", "convert", "decimal", "what", "is", "base")]
        if k in w and x:
            try: return "%s in %s = %s" % (x[0], k, base(int(x[0]), b)) if "decimal" not in w else "%s in decimal = %d" % (x[0].upper(), int(x[0], b))
            except ValueError: return None
    v = nums(r)
    if (w[0] in ("average", "mean", "median", "sum") or "average of" in T or "mean of" in T) and len(v) > 1:
        v.sort(); k = len(v) // 2; S["ans"] = sum(v) if "sum" in w else (v[k] + v[-k - 1]) / 2 if "median" in w else sum(v) / len(v)
        return "%s = %s" % ("Sum" if "sum" in w else "Median" if "median" in w else "Mean", num(S["ans"]))
    if "what percent" in T and " of " in T and len(n) > 1: return "%s%%" % num(100.0 * n[0] / n[1]) if n[1] else "Can't divide by zero!"
    if "random number" in T or "pick a number" in T: a, b = (n + [1, 100])[:2] if len(n) != 1 else (1, n[0]); return "I picked %d." % randint(min(a, b), max(a, b))
    if w[0] == "reverse" and len(w) > 1: s = " ".join(w[1:]); return "".join([s[i] for i in range(len(s) - 1, -1, -1)])
    if "how many letters" in T and " in " in T: return "%d letters." % len(T.split(" in ", 1)[1].replace(" ", ""))
    if "times table" in T and n: return "%d x 1 to 12: " % n[0] + ", ".join([str(n[0] * i) for i in range(1, 13)])
    if "capital" in w:
        for k, v in [c.split(":") for c in CAPS]:
            if " " + k + " " in T: return "The capital of %s is %s." % (title(k), v)
            if " " + v.lower() + " " in T: return "%s is the capital of %s." % (v, title(k))
        if CAPS: return "I don't know that one. I know the capitals of about 75 countries: try capital of japan."
    v = convert(r) or calc(wordmath(r))
    if v is None or isinstance(v, str): return v
    S["ans"] = v; return "= " + num(v)
# ---- looking things up
def look(t):  # the KB entry for topic t, if there is one
    for k in (t, " ".join([stem(w) for w in t.split()]), t.replace(" ", "")):
        for e in [e for e in KB if "/" + k + "/" in e[:e.index("=")]]: return e
def answer(e):  # say an entry and keep its "more" part for later
    a = e[e.index("=") + 1:].split("~"); S["more"], S["last"] = a[1] if len(a) > 1 else "", e
    return a[0] + (" (Say more for more.)" if len(a) > 1 else "")
ASK = ("what is a", "what is an", "what is the", "what is", "what are", "what was", "what were", "who is", "who was", "who were", "tell me about the",
       "tell me about", "tell me more about", "talk about", "define", "explain", "describe", "what do you know about", "do you know about", "do you know",
       "facts about", "info on", "information on", "what does", "meaning of", "how does", "how do", "where is", "when was", "when did", "what about")
def topic(w):  # what a question like "what is gravity" or "tell me about the moon" is about
    for a in [a for a in ASK if " ".join(w).startswith(a + " ")][:1]:
        t = " ".join(w)[len(a) + 1:].split()
        while t and t[0] in ("a", "an", "the", "calculate"): t = t[1:]
        while len(t) > 1 and t[-1] in ("mean", "work", "is", "are", "for", "please", "like", "happen", "from"): t = t[:-1]
        return "" if t[:1] in (["you"], ["i"], ["we"]) else " ".join(t)  # (how do you do: not a topic)
    return ""
# ---- chat
REFLECT = {"i": "you", "me": "you", "my": "your", "am": "are", "mine": "yours", "myself": "yourself", "you": "I", "your": "my", "yours": "mine", "are": "am", "yourself": "myself", "was": "were"}
def reflect(w): return " ".join([REFLECT.get(x, x) for x in w])
def cap(s): return s[:1].upper() + s[1:]
def talk(w):  # the best matching TALK entry and its score
    T, ST, best, top = " ".join(w), " " + " ".join([stem(x) for x in w]) + " ", None, 0
    for trig, rep in TK:
        sc = sum([5 if x and T == g else n if not x and g in ST else 0 for x, g, n in trig])
        if sc > top: best, top = rep, sc
    return best, top
def act(r):  # carry out a TALK reply
    nm, a = (", " + cap(S["name"])) if S["name"] else "", r[1:]
    if r[0] != "@": return r.replace("{n}", nm)
    if a == "bye": return None
    if a == "whoami": return "I'm Calc Chat, a tiny offline helper for this calculator: a few hundred lines of Python rules and a tiny word guesser, not an AI model. I'm not Claude or any other AI assistant."
    if a == "myname": return "You're %s!" % cap(S["name"]) if S["name"] else "You haven't told me yet. Say: my name is ..."
    if a == "mylikes": return "You like " + ", ".join(S["likes"]) + "." if S["likes"] else "You haven't told me yet. Say: i like ..."
    if a == "game": g = pick(GAMES).split(":"); return "Try %s: %s. Or say guess, riddle or quiz to play with me." % (g[0], g[1])
    if a == "fun": return pick(("Want a riddle? Say riddle.", "How about a quiz? Say quiz.", "Let's play: say guess.", "Here's a joke: " + pick(JOKES)))
    if a == "ack": return pick(("Anything else?", "What next? Maths, facts, jokes or games?", "Cool!" + (" Say more to hear more." if S["more"] else "")))
    if a == "more": m, S["more"] = S["more"], ""; return m or "That's all I know about it! Ask me something else."
    if a == "guess": S["mode"], S["secret"], S["tries"] = "guess", randint(1, 100), 0; return "I'm thinking of a number from 1 to 100. Guess!"
    if a in ("riddle", "quiz"):
        q = pick(RIDDLES if a == "riddle" else QUIZ).split("|"); S["mode"], S["q"], S["tries"] = a, q[1], 0
        return ("5 questions! Say stop to end. " if a == "quiz" and S["score"][1] == 0 else "") + q[0]
    L = {"joke": JOKES, "fact": FACTS, "story": STORIES, "poem": POEMS, "compliment": COMPLIMENTS, "ball": BALL, "coin": ("Heads!", "Tails!"),
         "help": ("\n".join(HELP),), "dice": ["You rolled %d." % randint(1, 6)]}.get(a)
    return pick(L) if L else "?"
def game(r, w):  # replies while a game is on
    T, a, sc, ans = " " + " ".join(w) + " ", S["mode"], S["score"], S["q"].split()[-1] if S["q"] else ""
    if [x for x in ("stop", "quit", "give up", "enough", "tell me", "do not know") if " " + x + " " in T]:
        S["mode"], S["score"] = "", [0, 0]
        return "It was %d. Good try!" % S["secret"] if a == "guess" else "The answer was: %s." % ans + (" You scored %d/%d." % tuple(sc) if a == "quiz" and sc[1] else "")
    if a == "guess":
        n = nums(r)
        if not n: return "Guess a number from 1 to 100, or say stop."
        S["tries"] += 1; g = int(n[0])
        if g == S["secret"]: S["mode"] = ""; return "Yes, %d! You got it in %d tries." % (g, S["tries"])
        return ("Higher!" if g < S["secret"] else "Lower!") + " (try %d)" % S["tries"]
    ok = [x for x in S["q"].split() if " " + x + " " in T or x == r.strip()]; S["tries"] += 1
    if a == "riddle":
        if ok or S["tries"] >= 3: S["mode"] = ""
        return "Correct! Want another? Say riddle." if ok else "Nope! Try again, or say give up." if S["tries"] < 3 else "The answer was: %s." % ans
    sc[1] += 1; sc[0] += 1 if ok else 0; m = "Correct!" if ok else "Not quite: %s." % ans
    if sc[1] >= 5: S["mode"], S["score"] = "", [0, 0]; return m + " You scored %d/5!" % sc[0]
    return m + " " + act("@quiz")
QW = ("why", "how", "what", "when", "where", "who", "which", "can", "should", "will", "is", "do", "does", "are", "tell", "explain", "describe")
def reply(m):
    IDLE and IDLE.pop(0)(); m, v = pre(m) if pre else (m, None); r, w = m.strip().lower(), words(m); T, nm = " ".join(w), (", " + cap(S["name"])) if S["name"] else ""
    if v or not w: return v or "Say something! Type help to see what I can do."
    for a in [a + " " + b + " " for a in ("how do you", "how do i", "how can i", "how would you", "how do we", "how to") for b in ("calculate", "work out", "find", "measure")]:
        if T.startswith(a): r = "calculate " + T[len(a):]; w = ["how", "do"] + r.split(); T = " ".join(w)  # how do you work out density: like how do calculate density
    if S["mode"]: return game(r, w)
    for a in [a for a in ("my name is", "call me", "i am called", "my names", "the name is") if T.startswith(a + " ")]:
        S["name"] = T[len(a) + 1:].split()[0]; return "Nice to meet you, %s!" % cap(S["name"])
    if T.startswith("remember ") and len(w) > 1: S["notes"].append(reflect(w[2:] if w[1] == "that" else w[1:])); return "Got it, I'll remember that."
    if "what do you remember" in T or "what did i tell you" in T: return "You told me: " + "; ".join(S["notes"]) + "." if S["notes"] else "Nothing yet. Say: remember ..."
    R = ("rock", "paper", "scissors")
    for x in [x for x in R if x in w and len(w) < 4][:1]:
        me, you = randint(0, 2), R.index(x); return "I pick %s. %s" % (R[me], "A draw!" if me == you else "You win!" if (you - me) % 3 == 1 else "I win!")
    if w[0] == "roll" and len(w) > 1 and "d" in w[1] and (w[1].split("d", 1)[0] + "1").isdigit() and w[1].split("d", 1)[1].isdigit():
        a, b = w[1].split("d", 1); R = [randint(1, int(b)) for i in range(min(int(a or 1), 20))]
        return "You rolled " + " + ".join([str(x) for x in R]) + (" = %d" % sum(R) if len(R) > 1 else "")
    t = topic(w); e = look(t) if t else None
    if e and not [c for c in t if c.isdigit()]: return answer(e)
    v = (babble(r, w) if babble else None) or tools(r, w)
    if v: return v
    me = [x for x in w if x in ("you", "yourself")] and "tell me" not in T and "know" not in w  # about me, not a topic
    e, (best, sc) = search(w, S["last"]) if search and len(w) < 15 and not me else None, talk(w)  # e: the topic sharing the most (and rarest) words
    if e and w[0] in QW and sc < 2: return answer(e)
    if sc >= 2 or sc and len(w) == 1 and best[0][0] == "@": return act(pick(best))  # (fact: a fact, not the factor topic)
    for a in [a for a in ("i like", "i love", "i enjoy") if T.startswith(a + " ") and len(w) > 2]:
        S["likes"].append(" ".join(w[2:])); return "%s, good choice! I'll remember that." % cap(" ".join(w[2:]))
    for a, q in (("i feel", "Why do you feel %s?"), ("i want", "What would %s mean to you?"), ("i need", "Why do you need %s?"),
                 ("i wish", "What would happen if %s came true?"), ("i think", "What makes you think %s?"), ("i am", "How long have you been %s?")):
        if T.startswith(a + " ") and len(w) > 2: return "%s is a great age%s!" % (w[2], nm) if w[2].isdigit() else q % reflect(w[2:])
    if w[0] == "because": return "Is that the real reason?"
    if e: return answer(e)
    if best: return act(pick(best))
    if t: return "I don't know about %s yet. I only know a few hundred topics: try what is gravity, or who was einstein." % t if KB else "I'd need know.py for that."
    if w[0] in QW: return "Good question! I'm a tiny offline helper, so I can't look everything up. I know maths, science, history and more: type help."
    S["n"] += 1; return ("Tell me more!", "I see. What else?", "Interesting" + nm + ". Go on.", "I didn't quite get that. Type help to see what I can do.")[S["n"] % 4]
def main():  # (it may run again: a game of guess, riddle or quiz left with AC last time is over)
    S["mode"], S["score"] = "", [0, 0]; IDLE[:] = [] if TK else [ready]; say("CALC CHAT\nHi! I'm a tiny offline helper. Type help to see what I can do, or bye to stop.")
    while True:
        try: r = reply(input("> "))
        except (EOFError, KeyboardInterrupt): break
        if r is None: say("Bye" + ((" " + cap(S["name"])) if S["name"] else "") + "! Come back any time."); break
        say(r)
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
