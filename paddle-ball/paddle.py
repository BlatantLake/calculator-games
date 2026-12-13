# PADDLE BALL (fx-CG100) ^/v or 8/2: move your paddle  2 players: SHIFT/0 left, TOOLS/EXE right  DEL: pause (in menu: quit)  x: black screen
from casioplot import *
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from math import sin, cos
from random import random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("^ v 8 2", "move paddle"), ("SHIFT 0", "2P: left paddle"), ("TOOLS EXE", "2P: right paddle"),
        ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Where the ball hits the paddle", "sets the angle it flies off at.")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
TICK = 0.01  # the wait after each frame of play (times PACE): raise it to slow the game down, lower it to speed it up
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
STRIP, PH, NX, WIN = 14, 32, 191, 7  # top bar height, paddle height, net's left column, points to win
XS, MIDY, OK, BACK, WHITE = (6, 374), 103, (95, 24), (64, 22), (255, 255, 255)  # each paddle's left column, middle of the court
UP, DN = ((31, 14, 62), (36,)), ((91, 34, 82), (95,))  # up, down: P1 SHIFT 0 (or ^ v 8 2), P2 TOOLS EXE; with the CPU, any
LV = (("EASY", 1.5, 16, 0), ("MEDIUM", 2.2, 12, 1), ("HARD", 3.0, 21, 2))  # CPU: name, paddle speed, aim error, how it aims
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("0a0c1a 50b4ff eb4650 ffffff 3a4066", "ffffff 3c78b4 c8505a 463a30 c8beb0", "140e0a 78b4ff ff7864 fff0dc 4a3628",  # this game's own colours, in COMMON's order: field, left paddle, right paddle, ball, net
    "08120c 78c8ff f0c850 ffffff 284230", "04121e 3cdcd2 ffaa5a ffffff 1e4660", "fff4f8 3c64d2 c8326e 782850 f0b4cc",
    "1e0e24 ffd25a ff4664 ffffff 5a2d50", "000000 50ff78 50ff78 b4ff3c 145a1e", "000000 e6e6e6 e6e6e6 ffffff 505050")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD, PADC, BALL, NET, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD), PADC, BALL, NET = t[0], c[:7], c[7:9], c[9], c[10]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
score, stats, SHOWN = [0, 0], [0, 0], [0, 0, 0]  # score: left, right; stats: wins, losses against the CPU; top bar
SHB = [(i, j) for j in range(5) for i in range(5) if (i in (0, 4)) + (j in (0, 4)) < 2]  # the ball: 5x5, corners cut
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def scene(a, b, t, e, nx):  # paint the field in columns a to b-1, rows t to e-1, with the dashed net in columns nx, nx+1, just after clear_screen
    if FIELD != WHITE: rect(a, t, b - a, e - t, FIELD)  # (white needs no painting)
    for y in range(t - t % 12 + 6, e, 12): rect(max(a, nx), max(t, y), min(b, nx + 2) - max(a, nx), min(e, y + 6) - max(t, y), NET)  # a dash: rows 6-11 of every 12
def bg(x, y): return NET if NX <= x < NX + 2 and y // 6 % 2 else FIELD  # what lies under the ball
def paddle(x, a, b, c, sp=set_pixel):  # move the paddle in columns x to x+3 from top a to b (a < 0: just draw it); only changed rows
    for y in (range(b, b + PH) if a < 0 else range(min(a, b), max(a, b) + PH)):
        if b <= y < b + PH:
            if a < 0 or not a <= y < a + PH or y in (a, a + PH - 1, b, b + PH - 1):  # new, or an end (ends are rounded)
                e = FIELD if y == b or y == b + PH - 1 else c
                sp(x, y, e); sp(x + 1, y, c); sp(x + 2, y, c); sp(x + 3, y, e)
        else:
            for i in range(x, x + 4): sp(i, y, FIELD)
def ball(o, n, sp=set_pixel):  # move the ball from top left o to n (0: off screen), painting only the pixels that change
    O, N = {}, {}
    if o:
        for i, j in SHB: O[(o[0] + i, o[1] + j)] = 1
    if n:
        for i, j in SHB: N[(n[0] + i, n[1] + j)] = 1
    for p in O:
        if p not in N: sp(p[0], p[1], bg(p[0], p[1]))
    for p in N:
        if p not in O: sp(p[0], p[1], BALL)
def bar():  # the top bar: both scores and the game in the middle; only what changed
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s, c in ((0, "%s %d" % (NAMES[0], score[0]), PADC[0]), (1, MID, TEXT), (2, "%s %d" % (NAMES[1], score[1]), PADC[1])):
        if not SHOWN[k] or SHOWN[k][0] != s:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w)
def redraw(P):  # the whole play screen
    clear_screen(); scene(0, W, STRIP, H, NX); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0]; bar()
    for p in (0, 1): paddle(XS[p], -1, int(P[p][0]), PADC[p])
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # a little court in a window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT, 93); paddle(16, -1, 50, PADC[0]); paddle(168, -1, 112, PADC[1]); ball(0, (128, 76))
    for x, y, w, h in ((0, 0, W, 10), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, W - 180, BOT - 10)):  # (one big block is quicker than strips round the boxes)
        rect(x, y, w, h, BG)  # BG around the window and all over the panel: its boxes all go on top, leaving BG in their round corners
    for j, k in ((0, 2), (1, 1), (170, 1), (171, 2)): rect(8, 10 + j, k, 1, BG); rect(180 - k, 10 + j, k, 1, BG)  # the window's round corners
    ctext(PX + PW // 2, 6, "PADDLE BALL", TEXT, fit("PADDLE BALL", PW))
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
def aim(cpu, fx, fy, vx, vy):  # where the CPU wants its paddle's middle
    L = LV[cpu]
    if vx <= 0 or not L[3] and fx < NX: return MIDY  # the ball is going away (easy: or is still in your half)
    if L[3] < 2: return fy + 2.5  # medium: follow the ball
    y, h = fy + vy * (XS[1] - 5 - fx) / vx - STRIP, H - 5 - STRIP  # hard: work out where it will arrive, bounces and all
    y %= 2 * h
    return STRIP + (2 * h - y if y > h else y) + 2.5
def play(cpu):  # one game, first to WIN points; cpu: CPU level for the right paddle, -1 for 2 players; returns the winner, -1: quit
    P = [[MIDY - PH / 2, 0], [MIDY - PH / 2, 0]]  # each paddle: top, frames its keys have been held
    score[0] = score[1] = 0; srv, ob, err = int(random() * 2), 0, 0.0  # srv: the side the next serve goes to
    fx, fy, vx, vy, t, spd = NX - 1.5, 60 + random() * 80, 0.0, 0.0, 0, 0
    redraw(P)
    while True:
        k = rd(); t += 1
        if k in BACK:
            if pause(): return -1
            redraw(P); ob = 0
        side = srv if not spd else int(fx + 2.5 >= W / 2)  # the half the ball is in (waiting: the half it will go to)
        for p in (0, 1):
            q = P[p]; n = q[0]
            if p and cpu >= 0:  # the CPU heads for the ball at its own speed, a little off target
                d = aim(cpu, fx, fy, vx, vy) + err - n - PH / 2
                if abs(d) > 2: n += max(-LV[cpu][1], min(LV[cpu][1], d))
            else:  # held a while: a paddle speeds up; 2 players: only one key reads at a time, so only the side the ball is on moves
                u, v = (UP[0] + UP[1], DN[0] + DN[1]) if cpu >= 0 else (UP[p], DN[p]) if p == side else ((), ())
                q[1] = q[1] + 1 if k in u + v else 0
                n += (4 if q[1] < 6 else 7) * ((k in v) - (k in u))
            n = max(STRIP, min(H - PH, n))
            if int(n) != int(q[0]): paddle(XS[p], int(q[0]), int(n), PADC[p])
            q[0] = n
        if not spd:  # the ball waits by the net a moment, then goes to srv's side
            if t > 45: spd = 2.6; a = random() - 0.5; vx, vy = spd * cos(a) * (2 * srv - 1), spd * sin(a); err = (random() * 2 - 1) * LV[cpu][2]
        else:
            if spd < 5.5: a = min(5.5, spd + 0.002) / spd; spd, vx, vy = spd * a, vx * a, vy * a  # the ball speeds up as it goes
            nx, ny = fx + vx, fy + vy
            if ny < STRIP: ny, vy = 2 * STRIP - ny, -vy
            elif ny > H - 5: ny, vy = 2 * (H - 5) - ny, -vy
            m = 0 if vx < 0 and nx < XS[0] + 4 <= fx else 1 if vx > 0 and fx + 5 <= XS[1] < nx + 5 else -1  # a paddle's face reached
            if m >= 0 and ny + 5 > P[m][0] and ny < P[m][0] + PH:  # off at an angle set by where it hit: up to 57 degrees
                a = max(-1.0, min(1.0, (ny + 2.5 - P[m][0] - PH / 2) / (PH / 2 + 2))); spd = min(5.5, spd + 0.1)
                vx, vy, nx = spd * cos(a) * (1 - 2 * m), spd * sin(a), (XS[0] + 4.0, XS[1] - 5.0)[m]
                err = (random() * 2 - 1) * LV[cpu][2]
            fx, fy = nx, ny
            if fx < -5 or fx > W:  # out: a point to the other side, who then gets served at
                w = int(fx < 0); ball(ob, 0); ob = 0; score[w] += 1; bar()
                for p in (0, 1): paddle(XS[p], -1, int(P[p][0]), PADC[p])  # (the ball may have run over one)
                show_screen(); sleep(0.5)
                if score[w] >= WIN: return w
                srv, fx, fy, vx, vy, t, spd = 1 - w, NX - 1.5, 60 + random() * 80, 0.0, 0.0, 0, 0
        n = (int(fx), int(fy))
        if n != ob: ball(ob, n); ob = n
        show_screen(); sleep(TICK * PACE)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], score[1], NAMES[0], NAMES[1]); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def mode(cpu):  # who plays the right paddle: the CPU at level cpu, or (-1) player 2
    global NAMES, MID
    NAMES, MID = (("YOU", "CPU"), "%s - FIRST TO %d" % (LV[cpu][0], WIN)) if cpu >= 0 else (("P1", "P2"), "FIRST TO %d" % WIN)
def game(cpu):  # one game; True to play again
    w = play(cpu)
    if w < 0: return False
    if cpu >= 0: stats[w] += 1
    hud(score[0], score[1], NAMES[0], NAMES[1])
    status(("YOU WIN!", "CPU WINS!")[w] if cpu >= 0 else "P%d WINS!" % (w + 1), ACCENT, 0); status(MID, TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel, cs = 0, 1
    while True:
        hud(stats[0], stats[1], "WINS", "LOSSES")  # against the CPU, this session
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            n = menu(("CPU: EASY", "CPU: MEDIUM", "CPU: HARD", "2 PLAYERS"), cs)
            if n >= 0:
                cs, c = n, (n if n < 3 else -1); mode(c)
                while game(c): pass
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
redraw, hud, ball, status, item, controls = keep(redraw, 1), keep(hud, 1), keep(ball, re=lambda o, n: ball(0, n)), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
