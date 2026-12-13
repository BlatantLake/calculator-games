# BOOM VALLEY (fx-CG100) 1 player or 2 (take turns). arrows: aim/power  4/6 8/2: x5  x: black screen
# |< >|: drive  1: heavy shell  OK/EXE: fire  DEL: pause (in menu: quit)
from casioplot import *
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from math import sin, cos, sqrt, pi; from random import randint, random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > ^ v", "aim, power"), ("4 6 8 2", "steps of 5"), ("|< >|", "drive"), ("1", "heavy shell"), ("OK EXE", "fire"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("The wind pushes shells!",); PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
W, H, TOP, G, K, WK, DT = 384, 192, 28, 0.15, 0.085, 0.003, 0.25  # screen, top bar, physics
PX, PW, BOT, ROW = 188, 188, 182, 82  # menus: panel x and width, window bottom, top button row
OK, BACK, BLACK, GREY, SKY = (95, 24), (64, 22), (0, 0, 0), (120, 120, 120), (255, 255, 255)
YELLOW, ORANGE, RED = (255, 220, 0), (255, 140, 0), (235, 50, 50); COL = ((50, 130, 255), RED)  # COL: tanks
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
THEMES = ("28aa3c 8c5a28 5a3719", "78a550 af8255 785537", "64aa3c a0703c 5a3c1e", "1e8c3c 6e5a32 3c3219", "3cb48c c8b482 8c7850",  # this game's own colours, in COMMON's order: grass, dirt, dark dirt (the sky stays white)
    "78d296 eb96b9 be6491", "c8a03c c86446 8c3c32", "50ff78 1e6e28 0c3c14", "505050 969696 646464")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, SOIL, DIRT2, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, grass, dirt, DIRT2) = t[0], c; SOIL = (grass,) * 3 + (dirt,) * 6; SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # SOIL: ground colour by depth; SEL: text on a picked item
set_theme(0)
ground, tx, ty, sun, score = [0] * W, [0, 0], [0, 0], [352, 0], [0] * 4  # score: won, lost, P1, P2; sun: x, hidden
hp, aim, pw, heavy, wind, two, trail = [100, 100], [45, 135], [60, 60], [3, 3], [0], [0], []  # trail: shell path
STEP = {23: (1, 0), 25: (-1, 0), 14: (0, 1), 34: (0, -1), 13: (0, 0), 15: (0, 0),
        71: (5, 0), 73: (-5, 0), 62: (0, 5), 82: (0, -5)}  # aim/power keys, all auto-repeat
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def disc(cx, cy, r, c):  # (pixels: the explosion has no pause between rings, so it keeps its speed)
    for y in range(max(TOP, cy - r), min(H, cy + r + 1)): w = int(sqrt(r * r - (y - cy) ** 2)); rect(cx - w, y, 2 * w + 1, 1, c, 1)
def gcol(x, y):
    d = y - ground[x]; sun[1] |= d < 0 and y < 56 and abs(x - sun[0]) < 10  # painted over the sun?
    return SKY if d < 0 else SOIL[d] if d < 9 else SKY if (x + y) % 6 else DIRT2
def col(x, a, b, sp=set_pixel):  # paint rows a to b-1 of column x like draw(1) does, as runs of one colour
    g = ground[x]; sun[1] |= a < 56 and abs(x - sun[0]) < 10
    for lo, hi, c in ((a, g, SKY), (g, g + 3, SOIL[0]), (g + 3, g + 9, SOIL[3])):
        for y in range(max(a, lo), min(b, hi)): sp(x, y, c)
    for y in range(max(a, g + 9), b): sp(x, y, SKY if (x + y) % 6 else DIRT2)  # below the soil: a dot of dark dirt on every sixth row
def sunny():  # draw the sun if something was painted over it
    for r, c in ((9, ORANGE), (7, YELLOW)) if sun[1] else (): disc(sun[0], 46, r, c)
    sun[1] = 0
def foot(x): return min(ground[max(0, x - 5):x + 6])
def make_terrain(game):  # game 0: for the menus, tanks and sun in the window
    p1, p2, p3, f1 = random() * 6.28, random() * 6.28, random() * 6.28, 0.008 + random() * 0.01
    f2, base, hill = 0.02 + random() * 0.02, 125 + randint(-8, 8), 28 * (p3 > 3)
    for x in range(W):
        y = base + 22 * sin(x * f1 + p1) + 10 * sin(x * f2 + p2) + 3 * sin(x * 0.09 + p3)
        ground[x] = int(min(H - 12, max(TOP + 45, y - hill * max(0, 1 - abs(x - 192) / 70.0))))
    tx[0], tx[1], sun[0] = (randint(25, 110), randint(W - 110, W - 25), 352) if game else (40, 132, 160)
    for t in (0, 1): ty[t], hp[t], aim[t] = foot(tx[t]), 100, 45 + 90 * t
def draw(level, a=0, b=W, e=H):  # 0: the tanks, 1: also sky and ground (columns a to b-1, above e), 2: all
    if level:
        clear_screen(); sun[1] = sun[0] < b; sunny(); sp, s, d, k = set_pixel, SOIL[0], SOIL[3], DIRT2
        for x in range(a, b):
            g = ground[x]
            for y in range(g, min(e, g + 3)): sp(x, y, s)
            for y in range(g + 3, min(e, g + 9)): sp(x, y, d)
            for y in range(g + 9 + (-x - g) % 6, e, 6): sp(x, y, k)
    for t in (0, 1):
        c, x, y = COL[t] if hp[t] > 0 else GREY, tx[t], ty[t]
        for a, b, k in (6, 3, BLACK), (7, 5, c), (3, 8, c): rect(x - a, y - b, 2 * a + 1, 3, k)
        for i in (-4, 0, 4): set_pixel(x + i, y - 1, GREY)
        aim_line(t, 0, BLACK)
    if level > 1: rect(0, TOP - 2, W, 2, ACCENT); top(7)  # the message rows are left to bar()
def top(m):  # repaint part of the top bar: 1 left tank's health, 2 right tank's, 4 the wind
    for t in (0, 1):
        if m >> t & 1:  # BG all around the health bar, then the bar in two parts
            x, h = 262 * t, max(0, hp[t]) // 2
            rect(x, 0, 116 + 6 * t, 13, BG)  # (one block: fewer draws; the bar goes over it)
            draw_string(4 + x, 0, ("YOU %d", "CPU %d", "P1 %d", "P2 %d")[t + 2 * two[0]] % max(0, hp[t]), TEXT, "small")
            rect(66 + x, 4, h, 6, COL[t]); rect(66 + x + h, 4, 50 - h, 6, PANEL)
    if m & 4: rect(116, 0, 146, 13, BG); ctext(W // 2, 0, "WIND %s %d" % ("<>"[wind[0] > 0] * ((abs(wind[0]) + 3) // 4), abs(wind[0])), TEXT, "small")
def aim_line(t, line, c):  # barrel (line 0) or dotted aim guide (1), c None: erase
    ca, sa, x0, y0 = cos(aim[t] * pi / 180), sin(aim[t] * pi / 180), tx[t], ty[t] - 6
    for i in range(12, int(15 + pw[t] * 0.45), 3) if line else range(10):
        x, y = int(x0 + ca * i), int(y0 - sa * i)
        if 0 <= x < W and TOP <= y < H: set_pixel(x, y, c or gcol(x, y))
def wipe(t):  # paint tank t and its barrel out
    aim_line(t, 0, None); x, y = tx[t], ty[t]
    for i in range(x - 7, x + 8): col(i, y - (8 if -4 < i - x < 4 else 5), y)
def move(t, d):
    nx = tx[t] + d
    if nx < 8 or nx > W - 9 or abs(nx - tx[1 - t]) < 18 or foot(nx) < ty[t] - 3: return False
    wipe(t); tx[t], ty[t] = nx, foot(nx); return True
def bar(s, c, wait=0):  # message line in the top bar
    rect(0, 13, W, TOP - 15, BG); ctext(W // 2, 13, s.strip(), c, "small"); show_screen()
    for i in range(int(wait * 20)): sleep(0.05); getkey()  # (reading the keys while it waits lets the killswitch work)
def shoot(t, ang, p, show):  # fly a shell: where it stops, and what it hit (g, t, o: off screen)
    ca, sa, acc = cos(ang * pi / 180), sin(ang * pi / 180), wind[0] * WK
    x, y, vx, vy = tx[t] + ca * 10, ty[t] - 6 - sa * 10, ca * p * K, -sa * p * K
    ax, ay, gr, c, add, (x0, x1), (y0, y1) = acc * DT, G * DT, ground, COL[t], trail.append, tx, ty
    for n in range(1, 4001):  # (gravity takes it below the screen long before 4000 steps)
        vx, vy = vx + ax, vy + ay; x, y = x + vx * DT, y + vy * DT
        if x < 0 or x >= W or y >= H: return x, y, 'o'
        if n > 12 and (abs(x - x0) <= 7 and y0 - 9 <= y <= y0 or abs(x - x1) <= 7 and y1 - 9 <= y <= y1): return x, y, 't'
        if y >= gr[int(x)]: return x, y, 'g'
        if show and y >= TOP: set_pixel(int(x), int(y), c); add((int(x), int(y))); n % 8 or show_screen()
    return x, y, 'o'
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6); rbox(x, 34, w, ROW - 38, PANEL); ctext(x + w // 2, 38, label, DIM, "small"); ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # valley window, title and two numbers in boxes; callers fill menu rows 0-3
    draw(1, 8, 180, BOT)
    for x, y, w, h in ((0, 0, W, 10), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, W - 180, BOT - 10)):  # BG around the window, and the whole panel:
        rect(x, y, w, h, BG)  # its boxes all get drawn over it next (one big block draws fastest); then BG in the window's round corners
    for x, y, w, h in ((8, 10, 172, 172),):
        for j, k in ((0, 2), (1, 1), (h - 2, 1), (h - 1, 2)): rect(x, y + j, k, 1, BG); rect(x + w - k, y + j, k, 1, BG)
    ctext(PX + PW // 2, 6, "BOOM VALLEY", TEXT, fit("BOOM VALLEY", PW)); stat(0, la, a); stat(1, lb, b)
def status(s, c, r):  # one line of info on row r, in a hollow box the shape of a button
    y, d = ROW + r * 26, mix(DIM, BG, 0.5); rect(PX - 4, y, W - PX + 4, 22, BG); rect(PX + 2, y, PW - 4, 1, d); rect(PX + 2, y + 21, PW - 4, 1, d)  # the outline: top, bottom, then each side
    for i, a, e in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, e - a, d); rect(PX + PW - 1 - i, y + a, 1, e - a, d)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def rd(): k = getkey(); k and sleep(HELD); return k  # read the keys; on the calculator a key down reads faster than none, so wait the difference (HELD)
def press(ok, k=0, n=0):  # wait for a new press of one of the ok keys
    if AGAIN[0]: return ok[0]  # drawing the screen again after the killswitch: no wait
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02 * PACE)  # up 4 reads in a row: keys bounce
    while k not in ok: k = getkey()
    return k
def item(y, s, on): rbox(PX, y, PW, 22, ACCENT if on else PANEL); ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the valley window
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0); sel = (sel + (1 if k in (34, 82) else -1)) % len(items); item(y0 + sel * 26, items[sel], 1)
def controls():  # each key as keycaps with what it does beside it, then tips
    f, z = FM["small"], "small"  # the panel box covers the old menu, all but BG corners
    def sw(s): return 0, tw(s, z) - 1  # (left, width) of the ink of s
    if "K" not in FM: FM["K"] = [([(k, sw(k)) for k in s.split()], a, sw(a)) for s, a in KEYS], [(t, sw(t)) for t in TIPS]
    K, T = FM["K"]; kw = max(sum(w + 11 for k, (l, w) in r) for r, a, b in K); x = x0 = PX + (PW - kw - 6 - max(b[1] for r, a, b in K)) // 2  # a cap is ink + 8 wide, then a gap of 3; centre the whole block
    rbox(PX, 34, PW, BOT - 34, PANEL); c, m = mix(PANEL, TEXT, 0.15), (14 - f[2]) // 2 - f[1]; y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2
    for r, a, (l, w) in K:
        for k, (kl, kw2) in r:
            rbox(x, y, kw2 + 8, 16, mix(c, (0, 0, 0), 0.4)); rbox(x, y, kw2 + 8, 14, c)  # darker bottom edge
            draw_string(x + 4 - kl, y + m, k, ACCENT, z); x += kw2 + 11
        draw_string(x0 + kw + 6 - l, y + m, a, TEXT, z); x, y = x0, y + 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(T)): draw_string(PX + (PW - T[i][1][1]) // 2 - T[i][1][0], y + 5 + 14 * i, T[i][0], DIM, z)
    show_screen(); press(OK + BACK)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(max(0, hp[0]), max(0, hp[1]), ("YOU", "P1")[two[0]], ("CPU", "P2")[two[0]]); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: break
        set_theme((th + 1) % len(THEMES))
    if sel != 2: full()
    return sel == 2
def wins():  # menu screen with the win counts of the last mode played
    m = 2 * two[0]; hud(score[m], score[m + 1], ("WON", "P1 WINS")[two[0]], ("LOST", "P2 WINS")[two[0]])
def play(skill, turn):  # skill: CPU spread; turn: who goes first; returns True to play again
    make_terrain(1)
    for t in (0, 1): heavy[t], pw[t] = 3, 60
    wind[0], shots = randint(-10, 10), 0; full()
    while hp[0] > 0 and hp[1] > 0:
        if two[0]: bar("PLAYER %d - YOUR TURN" % (turn + 1), COL[turn], 1)
        if two[0] or turn == 0:
            t, px, big, held, last, fuel, k = turn, tx[0], False, 0, getkey(), 20, 0
            while k not in OK:  # k = 0 at first: nothing to change, just draw
                if k in BACK:
                    if pause(): return False
                    last = getkey()  # the key that picked RESUME: wait for a new press
                for i in (0, 1): aim_line(t, i, None)
                a, p = STEP.get(k, (0, 0)); aim[t], pw[t] = max(0, min(180, aim[t] + a)), max(1, min(100, pw[t] + p))
                if k == 81 and heavy[t] > 0: big = not big
                if k in (13, 15) and fuel > 0 and move(t, k - 14): fuel -= 1
                draw(0); aim_line(t, 1, COL[t])
                s, k = "P%d  " % (t + 1) * two[0] + "ANG %d  POW %d  MOVE %d  " % (aim[t], pw[t], fuel), 0
                bar(s + ("HEAVY!" if big else "heavy x%d" % heavy[t]), COL[t])
                while not (k and (held == 0 or held > 10 and k in STEP)):  # new press, or held
                    sleep(0.03 * PACE); k = rd()
                    held, last = held + 1 if k == last else 0, k
            shots = max(0, shots - (tx[0] != px))
        else:
            if random() < 0.5:
                bar("CPU moving...", RED)
                for d in [1 if random() < 0.5 else -1] * randint(6, 20):
                    if not move(1, d): break
                    draw(0); show_screen(); sleep(0.02 * PACE)
                shots = max(0, shots - 1)
            bar("CPU aiming...", RED)
            ang, lo, hi = 180 - randint(40, 68), 5, 100
            for i in range(9):  # try shots without drawing them until one lands on you
                best = (lo + hi) / 2
                x, y, h = shoot(1, ang, best, False)
                if h == 't' and abs(x - tx[0]) < 8: break
                lo, hi = (lo, best) if x < tx[0] else (best, hi)
            p = best + (random() * 2 - 1) * (skill * 0.7 ** shots) + (random() - 0.5) * 2; aim_line(1, 0, None)
            aim[1], pw[1], big = ang, max(1, min(100, p)), heavy[1] > 0 and random() < 0.3
            draw(0); aim_line(1, 1, RED)
            bar("CPU fires!", RED, 0.7)
        aim_line(turn, 1, None); draw(0); rect(0, 13, W, TOP - 15, BG); sunny()  # guide and message out
        trail.clear(); x, y, h = shoot(turn, aim[turn], pw[turn], True)
        dealt, heavy[turn] = [0, 0], heavy[turn] - big
        d = int(x - tx[1 - turn]) * (1 - 2 * turn)  # how far past (+) or short of (-) the other tank
        if h != 'o':
            (r, R, k), cx, cy = ((24, 34, 55) if big else (15, 25, 45)), int(x), int(y)
            for rr, c in ((r // 3, YELLOW), (2 * r // 3, ORANGE), (r, RED), (r, YELLOW)):
                disc(cx, cy, rr, c); show_screen()
            for i in range(max(0, cx - r), min(W, cx + r + 1)):  # dig, and paint the blast and crater out
                e, g = sqrt(r * r - (i - cx) ** 2), ground[i]
                ground[i] = n = int(min(H - 1, g + max(0, cy + e - max(g, cy - e)))); a, b = max(TOP, cy - int(e)), cy + int(e) + 1
                col(i, min(a, g) if n > g else a, min(H, max(b, n + 9) if n > g else b))
            for t in (0, 1):  # blast damage, and fall damage as the tank settles
                o, e = ty[t], sqrt((tx[t] - x) ** 2 + (ty[t] - 4 - y) ** 2)
                if foot(tx[t]) != o: wipe(t)  # it falls
                ty[t] = foot(tx[t])
                dealt[t] = max(0, ty[t] - o - 8) // 2 + (e < R and int(k * (1 - e / R)) + 5); hp[t] -= dealt[t]
        sleep(0.4); w = wind[0]
        if randint(0, 2) == 0: wind[0] = randint(-10, 10)
        for i, j in trail: set_pixel(i, j, gcol(i, j))
        sunny(); draw(0); top((dealt[0] > 0) + 2 * (dealt[1] > 0) + 4 * (wind[0] != w))
        bar("".join(("You -%d  ", "CPU -%d  ", "P1 -%d  ", "P2 -%d  ")[o + 2 * two[0]] % dealt[o] for o in (0, 1) if dealt[o])
            + ("" if dealt[1 - turn] else "CPU missed!" if turn > two[0] else "Off screen!" if h == 'o'
               else ("Short by %d" if d < 0 else "Long by %d") % abs(d)), COL[turn], 1.5)
        shots, turn = shots + turn * (1 + (dealt[0] > 0)), 1 - turn
    w = (hp[0] > 0) + 2 * (hp[1] > 0)  # 1: left tank won, 2: right tank won, 0: draw
    if w: score[2 * two[0] + w - 1] += 1
    wins(); status((("DRAW!", "YOU WIN!", "YOU LOSE"), ("DRAW!", "P1 WINS!", "P2 WINS!"))[two[0]][w], ACCENT, 0)
    status("Health: %s %d, %s %d" % (("you", "P1")[two[0]], max(0, hp[0]), ("CPU", "P2")[two[0]], max(0, hp[1])), TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel, lvl, first = 0, 1, 0; make_terrain(0)
    while True:
        wins()
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            keep(rect)(PX - 4, ROW, W - PX + 4, 26, BG)  # rows below: covered by the next boxes
            status("How many players?", ACCENT, 1)
            n = menu(("1 PLAYER", "2 PLAYERS"), two[0])
            if n == 0:
                status("How good is the CPU?", ACCENT, 0)
                k = menu(("EASY", "NORMAL", "HARD"), lvl)
                n, lvl = (0, k) if k >= 0 else (-1, lvl)
            if n >= 0: two[0] = n
            while n >= 0:  # in 2 player games, the players take turns going first
                n, first = 0 if play((40, 20, 8)[lvl], first * two[0]) else -1, first ^ two[0]
            make_terrain(0)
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
hud, status, item = keep(hud, 1), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0])  # the draws the killswitch logs
controls, bar, aim_line = keep(controls), keep(bar, re=lambda s, c, w=0: bar(s, c)), keep(aim_line, 0, lambda a: a[:2], lambda t, i, c: c and aim_line(t, i, c)); full = keep(lambda: draw(2), 1)
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
