# BLOCK FALL (fx-CG100) < > or 4 6: move  ^ 8 OK: turn  v 2: drop faster  EXE: drop  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("fall.py is for the calculator. On a PC run fall_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from random import randint
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > 4 6", "move"), ("^ 8 OK", "turn"), ("v 2", "drop faster"), ("EXE", "drop"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Fill a row from side to side", "to clear it. 4 rows: big bonus.")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits, killswitch, frame and rd every game shares
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
C, NW, NH, BX, BY = 9, 10, 20, 49, 6  # cell size, the well's width and height in cells, its top left corner
OK, BACK, WHITE = (95, 24), (64, 22), (255, 255, 255)
LEFT, RIGHT, TURN, SOFT, DROP = (23, 71), (25, 73), (14, 62, 24), (34, 82), (95,)  # < 4, > 6, ^ 8 OK, v 2, EXE
SHAPES = ((4, ((0, 1), (1, 1), (2, 1), (3, 1))), (2, ((0, 0), (1, 0), (0, 1), (1, 1))), (3, ((1, 0), (0, 1), (1, 1), (2, 1))), (3, ((1, 0), (2, 0), (0, 1), (1, 1))),  # each piece: the box it turns in, its cells
          (3, ((0, 0), (1, 0), (1, 1), (2, 1))), (3, ((0, 0), (0, 1), (1, 1), (2, 1))), (3, ((2, 0), (0, 1), (1, 1), (2, 1))))  # (the long one, square, T, S, Z, J, L)
PTS, DAS, ARR = (0, 100, 300, 500, 800), 16, 3  # points for 1-4 rows (x level); a held move repeats after DAS key reads, then every ARR
THEMES = ("0a0e1c 3cdcd2 f5c832 b45ae6 50c850 eb4650 3c78dc f0962d", "faf6ee 2aa198 d4a017 8e5aa8 4e9a3c c83c3c 3c64b4 e07828", "1e160f 78c8b4 f0c850 c8828c 9cbe5a e65a46 6e96c8 f0a040",  # own colours: well, then the 7 pieces
          "0c1810 64c8a0 f0dc50 b48cdc 8cc83c eb5a46 5a96c8 f0a03c", "06182a 3cdcd2 f0d250 a08cf0 64d28c ff6e6e 5aa0f0 ffaa50", "fff4f8 50c8c8 f0c83c c878d2 78c878 e65a78 6e8cdc f09650",
          "1e0e24 50c8c8 ffd250 c864c8 8cd264 ff4664 6e78e6 ff8c50", "000000 50ff78 b4ff3c 32b446 78ff96 ff5032 289646 c8ff64", "000000 f0f0f0 d2d2d2 b4b4b4 969696 787878 dcdcdc aaaaaa")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, WELL, PC, LITE, GHOST, SEL
    th = n; TN, c = colours(n); BG, PANEL, TEXT, DIM, ACCENT, BAD, WELL = c[:7]; PC = [WELL] + c[7:]  # PC: the well's colour for 0, then each piece's
    LITE, GHOST = [mix(x, WHITE, 0.4) for x in PC], [mix(WELL, x, 0.45) for x in PC]  # each piece's lit top edge, and its faint landing spot
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
K = [0, 0, 1]  # best score, last score, the level picked to start on (kept between games, and in save codes)
SAVE = ("K", "th")  # what the home screen's save code keeps
def cell(x, y, v, ghost=0):  # cell x, y of the well: empty (0), piece v, or the faint spot where piece v will land
    a, b = BX + x * C, BY + y * C
    if y < 0: return
    if ghost: rect(a, b, C - 1, C - 1, WELL); rect(a + 2, b + 2, C - 5, C - 5, GHOST[v]); return
    rect(a, b, C - 1, C - 1, PC[v])
    if v: rect(a, b, C - 1, 1, LITE[v]); rect(a, b + 1, 1, C - 2, LITE[v])
def well(B):  # the whole well: its frame, the empty well, then every settled cell
    rect(BX - 2, BY - 2, NW * C + 3, NH * C + 3, DIM); rect(BX - 1, BY - 1, NW * C + 1, NH * C + 1, WELL)
    for y in range(NH):
        for x in range(NW):
            if B[y][x]: cell(x, y, B[y][x])
def turned(t, r):  # piece t's cells after r quarter turns right
    n, P = SHAPES[t]
    for i in range(r % 4): P = [(n - 1 - y, x) for x, y in P]
    return P
def cells(p): return [(p[2] + x, p[3] + y) for x, y in turned(p[0], p[1])]  # p: (piece, turns, x, y) -> the well cells it covers
def fits(B, p): return all([0 <= x < NW and y < NH and (y < 0 or not B[y][x]) for x, y in cells(p)])
def drop_to(B, p):  # where p lands, dropped straight down
    while fits(B, (p[0], p[1], p[2], p[3] + 1)): p = (p[0], p[1], p[2], p[3] + 1)
    return p
def show(B, p, D):  # draw piece p and its landing spot, changing only cells that differ from what's drawn (D: cell -> look)
    N = {}
    if p:
        for c in cells(drop_to(B, p)): N[c] = (p[0] + 1, 1)
        for c in cells(p): N[c] = (p[0] + 1, 0)
    for c in D:
        if c not in N: cell(c[0], c[1], B[c[1]][c[0]] if c[1] >= 0 else 0)  # what's under it: the well, or a settled cell
    for c in N:
        if D.get(c) != N[c]: cell(c[0], c[1], N[c][0], N[c][1])
    D.clear(); D.update(N)
def side(t, nx, sc, ln, lv):  # the panel in play: title, score and rows, the next piece, the level and best
    rect(PX - 4, 0, W - PX + 4, H, BG); ctext(PX + PW // 2, 6, t, TEXT, fit(t, PW)); stat(0, "SCORE", sc); stat(1, "ROWS", ln)
    rbox(PX, ROW, PW, 48, PANEL); draw_string(PX + 6, ROW + 4, "NEXT", DIM, "small"); n, P = SHAPES[nx]; w = max([x for x, y in P]) + 1; h = max([y for x, y in P]) - min([y for x, y in P]) + 1
    for x, y in P:
        a, b = PX + PW // 2 - w * C // 2 + x * C, ROW + 24 - h * C // 2 + (y - min([y for x, y in P])) * C; rect(a, b, C - 1, C - 1, PC[nx + 1]); rect(a, b, C - 1, 1, LITE[nx + 1])
    status("LEVEL %d" % lv, ACCENT, 2); status("BEST %d" % max(K[0], sc), TEXT, 3)
def hud(a, b, la, lb):  # a little well with a few pieces in a window, the title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); rect(8, 10, 172, BOT - 10, WELL)
    for i in range(len(DEMO)):
        for j in range(len(DEMO[i])):
            v = int(DEMO[i][j], 16)
            if v: rect(31 + j * 13, 48 + i * 13, 12, 12, PC[v]); rect(31 + j * 13, 48 + i * 13, 12, 2, LITE[v])
    frame("BLOCK FALL", a, b, la, lb)
DEMO = ("0000033000", "0000330000", "0000000000", "0000000000", "7000000040", "7700001444", "7552661224", "0552266224", "3333066222", "1111015555")  # the menu's picture: rows of cells (0: empty)
def bag(Q):  # the next piece: each of the 7 comes once in every 7, in a shuffled order
    if not Q:
        Q[:] = list(range(7))
        for i in range(6, 0, -1): j = randint(0, i); Q[i], Q[j] = Q[j], Q[i]
    return Q.pop()
def play(lv):  # one game; returns the score, or -1 if left from the pause menu
    B, Q, D, sc, ln = [[0] * NW for i in range(NH)], [], {}, 0, 0
    def new(t): n = SHAPES[t][0]; return (t, 0, (NW - n) // 2, -1 if t == 0 else 0)  # a piece at the top, in the middle
    nx = bag(Q); p = new(bag(Q))
    def draw(): clear_screen(); rect(0, 0, PX - 4, H, BG); well(B); D.clear(); show(B, p, D); side("BLOCK FALL", nx, sc, ln, lv)
    again = keep(draw, 1); again(); show_screen(); L, n, t = [getkey()], 0, 0  # L: the last key read; n: reads it's been held; t: reads since the piece last fell
    while True:
        k = rd(); g = max(3, 48 - 5 * (lv - 1) if lv < 10 else 6 - (lv - 10) // 3)  # g: reads between steps down (it gets quicker every level)
        new_key = k != L[0]; n = 0 if new_key else n + 1; L[0] = k; q = p
        if k in BACK and new_key:
            if pause(again): return -1
            again(); show_screen(); L[0] = getkey(); continue
        if k in LEFT + RIGHT and (new_key or n >= DAS and (n - DAS) % ARR == 0): q = (p[0], p[1], p[2] + (1 if k in RIGHT else -1), p[3])
        elif k in TURN and new_key:  # turn right, nudged sideways (or up) if it hits something
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (-2, 0), (2, 0), (0, -1)):
                if fits(B, (p[0], p[1] + 1, p[2] + dx, p[3] + dy)): q = (p[0], p[1] + 1, p[2] + dx, p[3] + dy); break
        elif k in DROP and new_key: q = drop_to(B, p); sc += 2 * (q[3] - p[3]); t = g
        if q != p and fits(B, q): p = q; show(B, p, D); show_screen()
        t += 1 + (k in SOFT) * g // 3  # drop faster: three times the speed, a point a row
        if t < g: sleep(0.008 * PACE); continue
        t, q = 0, (p[0], p[1], p[2], p[3] + 1)
        if fits(B, q): sc += k in SOFT; p = q; show(B, p, D); show_screen(); continue
        for x, y in cells(p):  # it can't go down: it settles
            if y < 0: show_screen(); return sc  # settled above the top: game over
            B[y][x] = p[0] + 1
        D.clear(); full = [y for y in range(NH) if all(B[y])]
        if full:
            for i in range(4):  # the full rows flash, then go
                for y in full: rect(BX, BY + y * C, NW * C - 1, C - 1, (WHITE, ACCENT)[i % 2])
                show_screen(); sleep(0.06)
            for y in full: B.pop(y); B.insert(0, [0] * NW)
            ln += len(full); sc += PTS[len(full)] * lv; lv = max(lv, K[2] + ln // 10); well(B)
        p, nx = new(nx), bag(Q); side("BLOCK FALL", nx, sc, ln, lv)
        if not fits(B, p): show(B, p, D); show_screen(); return sc  # no room for the next piece: game over
        show(B, p, D); show_screen(); n = 0
def pause(again):  # returns True to leave the game; again: draws the game as it is (in a new theme)
    sel = 0
    while True:
        keep(rect)(PX - 4, ROW, W - PX + 4, H - ROW, BG); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); again()
def game():  # one game; True to play again
    sc = play(K[2])
    if sc < 0: return False
    new = sc > K[0]; K[1] = sc
    if new: K[0] = sc
    hud(sc, K[0], "SCORE", "BEST"); status("NEW BEST!" if new else "GAME OVER", ACCENT, 0); status("Start level %d" % K[2], TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    sel = 0
    while True:
        hud(K[0], K[1], "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            n = 0
            while True:  # pick LEVEL to change it; START to play
                n = menu(("START", "LEVEL: %d" % K[2]), n)
                if n < 1: break
                K[2] = K[2] % 9 + 1
            if n == 0:
                while game(): pass
hud, stat, status, item, controls, side = keep(hud, 1), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls), keep(side)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
