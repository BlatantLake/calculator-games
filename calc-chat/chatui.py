# CHATUI (fx-CG100): Calc Chat's screen, so it looks like the games: the chat above, the line you type at the bottom. Copy it next to chat.py.
# ABC mode: keys type their orange letters (A on x ... Z on 0, . is a space). ALPHA swaps to 123 mode: numbers, and the maths keys type
# sqrt( ^ ^2 exp( , sin( cos( tan( ( ) *10^ ans. SHIFT then a key: its green function (log( ln( cbrt( asin( pi = [ ] ...) or a capital.
# CATALOG (or TOOLS, VARIABLE): accents, functions, symbols to pick. Up: your last message again  EXE/OK: send  DEL/BACK: delete (on an
# empty line: leave the chat)  HOME (or send home): the home screen  AC: stop (from the home screen: back to the Shell, R() comes back).
import casioplot as _cp
try: import homekey as hub  # homekey.py: the home screen (home.py); hub.go pauses the chat and shows it
except ImportError: hub = None
_F = hub.FONTS if hub and hub.FONTS else None  # the home screen's font measures, if it ran: (FM, AW, TL)
_Z = "large" if _F and _F[1]["large"]["M"] * 32 <= 378 else "medium"  # the chat's font: large if 30 characters fit
_LH, _T = (_F[0][_Z][2] + 6, max(0, _F[0][_Z][1] - 2)) if _F else (16, 0)  # line height; blank rows above the letters
_IY = 190 - _LH  # the line being typed
_INK, _YOU, _DIM, _W = (0, 0, 0), (30, 90, 200), (150, 150, 160), (255, 255, 255)
_PAD = {91: "0", 81: "1", 82: "2", 83: "3", 71: "4", 72: "5", 73: "6", 61: "7", 62: "8", 63: "9", 92: ".", 84: "+", 85: "-", 74: "*", 75: "/"}
_ABC = dict(zip((41, 42, 43, 44, 45, 46, 51, 52, 53, 54, 55, 56, 61, 62, 63, 71, 72, 73, 74, 75, 81, 82, 83, 84, 85, 91, 92), "abcdefghijklmnopqrstuvwxyz "))  # ALPHA letters: X=A ... 0=Z, .=space
_FN = {41: "x", 42: "/", 43: "sqrt(", 44: "^", 45: "^2", 46: "exp(", 51: ",", 52: "sin(", 53: "cos(", 54: "tan(", 55: "(", 56: ")", 93: "*10^", 94: "ans"}  # 123 mode: the maths keys (94: FORMAT, Ans in orange)
_SF = {41: "->", 43: "cbrt(", 44: "log(", 45: "log(", 46: "ln(", 51: ":", 52: "asin(", 53: "acos(", 54: "atan(", 55: "=", 61: "pi", 63: "i", 71: "[", 72: "]", 85: "-"}  # SHIFT then a key: its green function
_SH, _AL, _BK = 31, 32, 22  # SHIFT, ALPHA, BACK (key codes matched to a photo of the keys and the manual's code map)
_CK = (33, 35, 36)  # VARIABLE, CATALOG, TOOLS: open the catalog (12 HOME, 13/15 tabs, 16/26 page up/down, 21 SETTINGS do nothing here)
_SY = "? ! . , ' \" ( ) [ ] = < > + - * / ^ % : ; # & @ $ ~ | _".split()
_L, _ST, _K, IDLE = [], {"shown": "", "a": 1, "sh": 0, "p": "", "c": (0, 0)}, [-1, 0], []  # chat lines; a: ABC mode; sh: SHIFT; p: last message; c: catalog place; IDLE: chat.py's work for when no key is down
_MU = [None]  # mathui.py (maths drawn like a textbook), loaded with the first line of maths, with its font measures (0: none, so plain text)
def _math(t):  # a reply line's maths layout (roots, powers, stacked fractions), or None: plain text
    if not [1 for m in ("^", "sqrt", "cbrt", "/", "pi", " x", "+/-") if m in t] or _MU[0] == 0: return None
    try:
        if not _MU[0]:
            import mathui; A = _F[1] if _F else None
            if A: W, M = lambda s, z: sum([A[z].get(c, A[z]["M"]) for c in s]), dict([(z, _F[0][z][1:3]) for z in _F[0]])
            else: W, M = mathui.fonts(("medium", "small"))  # (measured here when the home screen hasn't)
            _MU[:] = [mathui, W, M, 2 - _T + sum(M[_Z])]  # ..., rows from a line's top to under its letters
        m = _MU[0]; return m.lay(t, _Z, _MU[1], _MU[2], 1 + (_MU[2][_Z][1] > 13), 376, 2 * _LH)
    except Exception: _MU[0] = _MU[0] or 0  # no mathui.py, or no memory for it: plain text from now on
def _hh(B):  # a chat line's rows above its baseline and below (maths can make it taller), or (its height, 0)
    if not B: return _LH, 0
    a = _MU[3]; return max(a, B.a + 1), max(_LH - a, B.d + 1)
def _box(x, y, w, h, c):
    sp = _cp.set_pixel
    for j in range(y, y + h):
        for i in range(x, x + w): sp(i, j, c)
def _press(idle=None):  # wait for the next key press (a key counts as let go after 3 reads with no key, as keys bounce); idle: run after 20 reads with none
    while True:
        k = _cp.getkey()
        if not k: _K[1] += 1; _K[0] = 0 if _K[1] > 2 else _K[0]; IDLE and idle and _K[1] > 20 and idle(); continue
        if k == _K[0]: _K[1] = 0; continue
        _K[0], _K[1] = k, 0; return k
def _line(s):  # the line being typed: the old one drawn again in white wipes it, quicker than painting the strip
    s = ("> " + s + "_")[-32:]
    _cp.draw_string(4, _IY - _T, _ST["shown"], _W, _Z); _cp.draw_string(4, _IY - _T, s, _YOU, _Z); _ST["shown"] = s
def _mode():  # ABC (letter keys type letters) or 123 (numbers and maths), top right like Casio's alpha mark; SHIFT when it's pressed
    _box(350, 0, 34, 14, _INK if _ST["a"] else _W); _cp.draw_string(353, 0, "ABC" if _ST["a"] else "123", _W if _ST["a"] else _INK, "small")
    _box(306, 0, 42, 14, _INK if _ST["sh"] else _W)
    if _ST["sh"]: _cp.draw_string(309, 0, "SHIFT", _W, "small")
def _all(s):  # the whole screen
    _cp.clear_screen(); k, y = len(_L), 0
    while k and y + sum(_hh(_L[k - 1][2])) <= _IY - 3: k -= 1; y += sum(_hh(_L[k][2]))  # the last lines that fit
    y = 0
    for t, c, B in _L[k:]:
        a, b = _hh(B)
        if B: _MU[0].draw(B, 4, y + a, c, _cp.draw_string, _cp.set_pixel)
        else: _cp.draw_string(4, y + 2 - _T, t, c, _Z)
        y += a + b
    _box(0, _IY - 3, 384, 1, _DIM); _ST["shown"] = ""; _line(s); _mode(); _cp.show_screen()
def _idle(s):  # chat.py's waiting work (loading know.py, brain.py and cat.py), with "loading" top right meanwhile; then the screen again
    _cp.draw_string(254, 0, "loading", _DIM, "small"); _cp.show_screen(); IDLE.pop(0)(); _all(s)
def _cats():  # the catalog's sections: accents (typed as the n~ style shortcuts, as the screen can't draw them), functions, symbols
    try: import cat; a, f = list(cat.KEYS), cat.CAT[1][1]
    except ImportError: a, f = [], "sqrt( cbrt( ^ pi sin( cos( tan( log( ln( exp( abs( !".split()
    return (("Accents", a), ("Functions", f), ("Symbols", _SY))
def _cell(C, n, i, on):  # one item of the catalog (on: picked, white on black)
    x, y = 2 + i % 6 * 63, 20 + i // 6 * 17
    _box(x, y, 62, 16, _INK if on else _W); _cp.draw_string(x + 4, y, C[n][1][i], _W if on else _INK, "medium")
def _catalog(s):  # CATALOG: arrows pick (past the edge: the next section), OK or EXE types it; DEL or CATALOG closes it
    C = [x for x in _cats() if x[1]]; n, i = _ST["c"]; n = n % len(C); i = min(i, len(C[n][1]) - 1); new = 1
    while True:
        if new:
            _cp.clear_screen(); _cp.draw_string(4, 0, "CATALOG  < %s >  %d/%d" % (C[n][0], n + 1, len(C)), _INK, "medium")
            for j in range(len(C[n][1])): _cell(C, n, j, j == i)
            _cp.draw_string(4, 20 + (len(C[n][1]) + 5) // 6 * 17 + 4, "Arrows: pick  OK: type it  DEL: back", _DIM, "small")
            _box(0, _IY - 3, 384, 1, _DIM); _ST["shown"] = ""; _line(s); _cp.show_screen(); new = 0
        k = _press(); N = len(C[n][1]); _ST["c"] = (n, i)
        if k in (24, 95): return C[n][1][i]
        if k in (64, _BK, 12) or k in _CK: return ""
        j = i + (k == 25) - (k == 23) + 6 * ((k == 34) - (k == 14))
        if k not in (14, 23, 25, 34): continue
        if 0 <= j < N: _cell(C, n, i, 0); i = j; _cell(C, n, i, 1); _cp.show_screen(); continue
        n = (n + (1 if j >= N else -1)) % len(C); M = len(C[n][1]); i = 0 if k == 25 else M - 1 if k == 23 else min(i % 6 if k == 34 else (M - 1) // 6 * 6 + i % 6, M - 1); new = 1
def _home(s):  # HOME: the home screen, while the chat waits; back here, draw it again
    if hub and hub.go and hub.go("chat"): _all(s); return 1
def print(*a):  # the chat's lines go up the screen (drawn when it waits for you)
    for t in " ".join([str(x) for x in a]).split("\n"): _L.append((t, _INK, _math(t)))
    del _L[:-40]
def input(p=""):  # type with the calculator's keys; EXE sends it
    s, e = "", 0; _ST["sh"] = 0; _all(s)  # e: the last key was a DEL that emptied the line
    try:
        while True:
            k = _press(lambda: _idle(s)); d, e, sh = e, 0, _ST["sh"]; _ST["sh"] = 0
            if k == 12 and not _home(s) or k in (64, _BK) and not s and not d: raise EOFError  # leave the chat (main() stops at EOFError): HOME with no home screen to go to, or DEL on an empty line (not the press right after emptying it)
            elif k == 12: pass
            elif k == _SH: _ST["sh"] = not sh; _mode(); _cp.show_screen()
            elif k == _AL: _ST["a"] ^= 1; _mode(); _cp.show_screen()
            elif k in _CK: s += _catalog(s); _all(s)
            elif k == 14: s = _ST["p"] or s; _line(s); _mode(); _cp.show_screen()  # up: the last message again
            elif k in (64, _BK) and s: s = s[:-1]; e = not s; _line(s); _mode(); _cp.show_screen()
            elif k in (95, 24) and s.strip():
                if s.strip().lower() == "home" and _home(""): s = ""; continue
                s += ")" * (s.count("(") - s.count(")")); _ST["p"] = s; t = p + s  # (closing any brackets left open)
                _L.extend([(t[i:i + 32], _YOU, None) for i in range(0, len(t), 32)]); return s
            else:
                ch = _SF.get(k) if sh else None
                if not ch and _ST["a"]: ch = _ABC.get(k, ""); ch = ch.upper() if sh else ch
                if not ch and not _ST["a"]: ch = _PAD.get(k) or _FN.get(k)
                if ch: s += ch; _line(s)
                _mode(); _cp.show_screen()
    except KeyboardInterrupt:  # AC: tell the home screen (the chat stops itself), so it stops too
        if hub and hub.go: hub.AC = 1
        raise
