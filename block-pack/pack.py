# BLOCK PACK (fx-CG100) arrows: move  |< >|: other piece  OK/EXE: place  DEL: pause (in menu: quit)
from casioplot import *
from random import randint
try: all  # the calculator's Python leaves out some builtins; fill them in if missing
except NameError: all = lambda it: not [x for x in it if not x]
try: sorted
except NameError:
    def sorted(it, key=None): l = list(it); l.sort(key=key); return l
try: set
except NameError: set = lambda it: {x: 1 for x in it}  # a dict works for the in, len and loop uses here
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
KEYS = (("< > ^ v", "move piece"), ("4 6 8 2", "move piece"), ("|< >|", "other piece"),
        ("OK EXE", "place it"), ("DEL", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Fill a row or column", "to clear it for points!")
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
CS, N, BX, BY = 19, 9, 8, 10  # cell size, cells per side, board corner
PX, PW, BOT = 188, 188, BY + N * CS + 1  # panel left and width, bottom of the board
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("2e365a 202640 f05a5a faa03c f5d23c 6ed264 46c8d2 5a82f5 b464e6", "c8bcac e2dacc d65a50 e69646 dcbe46 6eaa5a 4696aa 5a6eb4 965aa0",  # this game's own colours, in COMMON's order: board lines, empty cell, the seven block colours
    "5a402c 34261e e65a46 f09640 f0c850 8cbe5a 5ab4aa 6e8cdc b478c8", "2c4a34 1a2c20 f06e5a f0a046 f0d250 78d26e 50c8b4 64a0f0 be8ce6",
    "1e4660 0e2638 ff7878 ffaa5a ffdc64 78e6a0 3cdcd2 64a0ff b48cff", "ecbace f6d6e2 ff82a0 ffaa6e f5cd5a 78d296 64beeb 968cf5 d782eb",
    "5a2d50 3a1c38 ff6464 ff9650 ffd25a a0dc78 5ac8c8 7896f0 d278dc", "145a1e 061006 1e8232 2ea043 46be55 64dc69 8cf080 b4ff3c dcffa0",
    "303030 1e1e1e 787878 8c8c8c a0a0a0 b4b4b4 c8c8c8 dcdcdc f0f0f0")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, FRAME, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, BLK, PAL, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FRAME, EMPTY), BLK = t[0], c[:8], c[8:]
    PAL = [(c, mix(c, (255, 255, 255), 0.4), mix(c, (0, 0, 0), 0.35)) for c in BLK]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # text on a picked item
set_theme(0)
drawn = [-1] * (N * N)
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1), 14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
SWAP = {13: -1, 15: 1}  # |< and >|
BACK, OK = (64, 22), (95, 24)  # DEL and back keys, EXE and OK
# piece shapes: each base shape with all its turns and mirror images
BASE = (((0, 0),), ((0, 0), (0, 1)), ((0, 0), (0, 1), (0, 2)), ((0, 0), (0, 1), (0, 2), (0, 3)),
        ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4)), ((0, 0), (0, 1), (1, 0), (1, 1)),
        tuple((r, c) for r in range(3) for c in range(3)),
        tuple((r, c) for r in range(2) for c in range(3)), ((0, 0), (1, 0), (1, 1)),
        ((0, 0), (1, 0), (2, 0), (2, 1)), ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2)),
        ((0, 0), (0, 1), (0, 2), (1, 1)), ((0, 0), (0, 1), (1, 1), (1, 2)), ((0, 0), (1, 1)))
def norm(p):
    r0, c0 = min(a for a, b in p), min(b for a, b in p)
    return tuple(sorted((a - r0, b - c0) for a, b in p))
SHAPES = []
for p in BASE:
    turns = []
    for f in (p, [(a, -b) for a, b in p]):
        for k in range(4):
            f = norm([(b, -a) for a, b in f])
            if f not in turns: turns.append(f)
    SHAPES.append(turns)
def size(p): return max(a for a, b in p) + 1, max(b for a, b in p) + 1
def corner(j, h): return 2 if j == 0 or j == h - 1 else (1 if j == 1 or j == h - 2 else 0)
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
# board cell looks: 0 empty, 1-7 block, 20+b ghost, 40 won't fit, 60+b lit (to be cleared), 80 flash
def cell(i, s):
    x, y, e = BX + 1 + i % N * CS, BY + 1 + i // N * CS, CS - 1
    if s and s < 20: c, hi, lo = PAL[s - 1]
    elif 60 <= s < 80: c, hi, lo = PAL[s - 60][1], PAL[s - 60][1], PAL[s - 60][2]
    else: return rect(x, y, e, e, EMPTY if s == 0 else (mix(BLK[s - 20], EMPTY, 0.5) if s < 40 else
                                                       (mix(BAD, EMPTY, 0.3) if s < 60 else TEXT)))
    for u, v, w, h, f in ((0, 0, e - 2, 2, hi), (0, 2, 2, e - 4, hi), (2, 2, e - 4, e - 4, c), (e - 2, 0, 2, e - 2, lo), (0, e - 2, e, 2, lo)):
        rect(x + u, y + v, w, h, f)  # a block: light top and left edges, dark bottom and right
def show_board(v):
    for i in range(N * N):
        if drawn[i] != v[i]: cell(i, v[i]); drawn[i] = v[i]
def scene():  # background and board lines; each pixel drawn once, the cells and panel go on top
    s = N * CS + 1; rect(0, 0, PX - 4, BY, BG); rect(0, BY + s, PX - 4, H - BY - s, BG)
    rect(0, BY, BX, s, BG); rect(BX + s, BY, PX - 4 - BX - s, s, BG)
    for j in range(BY, BY + s, CS): rect(BX, j, s, 1, FRAME)  # board lines: across, then down
    for i in range(BX, BX + s, CS): rect(i, BY, 1, s, FRAME)
    for i in range(N * N): drawn[i] = -1
SHOWN = {}  # what each slot (0-2), stat (3-4) and status row (5-8) shows; forgotten when the panel is cleared
def clear_panel(y0, boxes=()):  # BG from row y0 down, around boxes (x, y, w, h; by x) that get drawn next
    R = []  # [first row, rows, spans]: rows alike go in one block
    for j in range(y0, H):
        x, S = PX - 4, []
        for bx, by, w, h in boxes:
            if by <= j < by + h: k = corner(j - by, h); S.append((x, bx + k)); x = bx + w - k
        S.append((x, W))
        if R and R[-1][2] == S: R[-1][1] += 1
        else: R.append([j, 1, S])
    for j, n, S in R:
        for a, b in S: rect(a, j, b - a, n, BG)
    SHOWN.clear()
def stat(k, label, val):
    w, s, o = (PW - 6) // 2, str(val), SHOWN.get(3 + k)
    if o == (label, s): return
    x, j, SHOWN[3 + k] = PX + k * (w + 6), 0 if o is None or o[0] != label else 21 + min(FM["small"][1], FM["medium"][1]), (label, s)
    rbox(x, 34, w, ROW - 38, PANEL, j)  # ends 4 pixels above row 0; same label: from just above the value down
    if not j: ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
SY, SW, SH = ROW, 58, 48  # the 3 piece slots fill rows 0 and 1
ROWS = [(PX, ROW + 26 * r, PW, 22) for r in range(4)]  # boxes for clear_panel: 4 rows, or the slots and 2 rows
SLOTS = [(PX + k * (SW + 7), SY, SW, SH) for k in range(3)] + ROWS[2:]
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
    t = (24 if held[1] == 0 else 5) if held[0] in rep else 0  # held: first repeat waits longer
    while t and getkey() == held[0]: t -= 1; sleep(0.05 * PACE)
    if held[0] in rep and not t: held[1] += 1; return held[0]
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
def fits(g, p, r, c): return all(r + a < N and c + b < N and not g[(r + a) * N + c + b] for a, b in p)
def room(g, p):  # does shape p fit anywhere on board g
    h, w = size(p); q = [a * N + b for a, b in p]
    for i in [r * N + c for r in range(N - h + 1) for c in range(N - w + 1)]:
        if not [d for d in q if g[i + d]]: return True
    return False
def full(g):  # cells in full rows and columns, and how many lines
    rs = [r for r in range(N) if all(g[r * N:r * N + N])]
    cs = [c for c in range(N) if all(g[c::N])]
    cells = [r * N + i for r in rs for i in range(N)] + [i * N + c for c in cs for i in range(N)]
    return set(cells), len(rs) + len(cs)
def deal(): return [[SHAPES[k][randint(0, len(SHAPES[k]) - 1)], randint(0, 6)]
                    for k in [randint(0, len(SHAPES) - 1) for j in range(3)]]
def blocks(x, p, c):  # piece p drawn small in the slot at x
    h, w = size(p[0]); m = min(10, (SH - 8) // max(h, w))
    ox, oy = x + (SW - w * m) // 2, SY + (SH - h * m) // 2
    for a, b in p[0]: rect(ox + b * m, oy + a * m, m - 1, m - 1, c)
def ring(x, c):  # border of a picked slot: the slot box less the box inside it
    sp = set_pixel
    for j in range(SH):
        k, i = corner(j, SH), 2 + corner(j - 2, SH - 4)
        r = range(x + k, x + SW - k) if j < 2 or j >= SH - 2 else list(range(x + k, x + i)) + list(range(x + SW - i, x + SW - k))
        for i in r: sp(i, SY + j, c)
def slots(hand, sel, fit):  # the 3 piece slots, redrawing only what changed (fit: which pieces have room)
    for k in range(3):
        x, p, o, on = PX + k * (SW + 7), hand[k], SHOWN.get(k), k == sel
        c = p and (BLK[p[1]] if fit[k] else mix(BLK[p[1]], PANEL, 0.7))
        if o is None: rbox(x, SY, SW, SH, PANEL); o = (None, None, False)  # an empty slot
        if o[2] != on: ring(x, ACCENT if on else PANEL)
        if o[0] and o[0] is not p: blocks(x, o[0], PANEL)  # take the placed piece away
        if p and (o[0] is not p or o[1] != c): blocks(x, p, c)
        SHOWN[k] = (p, c, on)
def info(combo, lines, lit=False):  # combo on row 2, lines cleared on row 3 (lit: just cleared)
    status("Combo x%d" % combo if combo else "No combo", ACCENT if combo else DIM, 2)
    status("Lines cleared: %d" % lines, ACCENT if lit else DIM)
def view(g, p, r, c):  # board with the piece on it at row r, column c
    sh, b = p
    at, v, ok = [(r + a) * N + c + d for a, d in sh], g[:], fits(g, sh, r, c)
    for i in at: v[i] = 1  # as if placed, to find the lines it would clear
    lit = full(v)[0] if ok else ()
    for i in at: v[i] = 20 + b if ok else 40
    for i in lit: v[i] = 60 + b
    return v
def hud(a, b, rows=ROWS, la="SCORE", lb="BEST"):  # title and stats; rows: the boxes drawn next below them
    clear_panel(0, [(PX + k * 97, 34, 91, ROW - 38) for k in (0, 1)] + rows)
    ctext(PX + PW // 2, 6, "BLOCK PACK", TEXT, fit("BLOCK PACK", PW))
    stat(0, la, a); stat(1, lb, b)
def pause(g, score, best):
    clear_panel(ROW, ROWS)
    status("PAUSED", ACCENT, 0); sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); scene()
        hud(score, best); status("PAUSED", ACCENT, 0); show_board(g)
def play(best):
    g, hand, sel, r, c, score, combo, miss, lines = [0] * (N * N), deal(), 0, 4, 4, 0, 0, 0, 0
    hud(0, best, SLOTS); fit = [1, 1, 1]  # which pieces in hand have room: all do on an empty board
    slots(hand, sel, fit)
    info(0, 0)
    while True:
        sh, b = hand[sel]; h, w = size(sh)
        r, c = min(r, N - h), min(c, N - w)
        show_board(view(g, hand[sel], r, c)); show_screen()
        k = press(tuple(MOVES) + tuple(SWAP) + OK + BACK, MOVES)
        if k in BACK:
            if pause(g, score, best): return score, None
            clear_panel(ROW, SLOTS); slots(hand, sel, fit); info(combo, lines)
        elif k in SWAP:
            sel = (sel + SWAP[k]) % 3
            while not hand[sel]: sel = (sel + SWAP[k]) % 3
            slots(hand, sel, fit)
        elif k in MOVES:
            r, c = max(0, min(N - h, r + MOVES[k][0])), max(0, min(N - w, c + MOVES[k][1]))
        elif fits(g, sh, r, c):
            for a, d in sh: g[(r + a) * N + c + d] = b + 1
            (gone, n), gain = full(g), len(sh)
            if n:
                combo, miss, lines = combo + 1, 0, lines + n
                gain += 10 * n * (n + 1) // 2 * combo
                show_board([80 if i in gone else g[i] for i in range(N * N)])
                show_screen(); sleep(0.15)
                for i in gone: g[i] = 0
                if not any(g): gain += 300
            else: miss, combo = miss + 1, (0 if miss >= 2 else combo)  # 3 misses in a row end the combo
            score, best = score + gain, max(best, score + gain)
            stat(0, "SCORE", score); stat(1, "BEST", best)
            info(combo, lines, n > 0)
            hand[sel] = None; hand = hand if any(hand) else deal()
            while not hand[sel]: sel = (sel + 1) % 3
            fit = [p and room(g, p[0]) for p in hand]
            slots(hand, sel, fit)
            if not any(fit):
                show_board(g); clear_panel(ROW, ROWS)
                status("No room left!", ACCENT, 0)
                status("%d line%s cleared" % (lines, "" if lines == 1 else "s"), TEXT, 1)
                return score, menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
DEMO = [int(x) for x in "110000022100033022004033000044450000000555066700000066770110000722220030000000333"]
def controls():  # each key as keycaps with what it does beside it, then tips
    clear_panel(34, [(PX, 34, PW, BOT - 34)]); f, z = FM["small"], "small"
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
def main():
    scene(); best, last, sel = 0, 0, 0
    while True:
        show_board(DEMO)
        hud(best, last, ROWS, "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES)); scene()
        elif sel == 2: controls()
        else:
            again = True
            while again: last, again = play(best); best = max(best, last)
    rect(0, 0, W, H, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen(); sleep(1.5)
main()
