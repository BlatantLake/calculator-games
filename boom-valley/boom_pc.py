# BOOM VALLEY - artillery duel (PC version, needs only Python + tkinter)
# Run:  python3 boom_pc.py
# 1 player against the CPU, or 2 players taking turns at the same keyboard
# A/D: aim   W/S: power   (hold SHIFT for steps of 5)
# Q/E: drive left/right (20 fuel per turn)
# 1: weapon (shell, heavy, triple)   SPACE: fire
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# Menus: W/S or arrows to move, SPACE or ENTER to pick
# X: killswitch: the screen goes black at once, until you press X again
#
# This plays boom.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Boom Valley",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,                   # HOME: back to the home screen (when opened from it)
              "a": 23, "d": 25, "w": 14, "s": 34,              # aim / power
              "x": 74, "X": 74,                                # killswitch: black screen until X is pressed again
              "A": 71, "D": 73, "W": 62, "S": 82,              # SHIFT: x5
              "q": 13, "e": 15, "Q": 13, "E": 15,              # drive
              "1": 81, "exclam": 81, "KP_1": 81,               # weapon
              "space": 95, "Return": 95, "KP_Enter": 95,       # fire / pick
              "Escape": 64, "BackSpace": 64,                   # pause / quit
              "Left": 23, "Right": 25, "Up": 14, "Down": 34})
pcplot.run(os.path.join(_here, "boom.py"), "boom",  # the PC's own key names and help on the controls screen
           KEYS=(("W A S D", "aim, power"), ("SHIFT", "steps of 5"), ("Q E", "drive"),
                ("1", "weapon"), ("SPACE", "fire"), ("ESC", "pause / quit")),
           TIPS=("Wind pushes shells. TRIPLE: 3 shots.",))
