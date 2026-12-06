# Calc Chat

A tiny offline chat helper for the **Casio fx-CG100** graphing calculator. It isn't an AI model: it is a few hundred lines of Python rules plus a small knowledge file, so it understands only the kinds of messages described below. It runs with no internet connection. The idea was inspired by AI chat assistants such as Claude, but Calc Chat says plainly that it isn't one.

## Files

| File | What it is |
|---|---|
| `chat.py` | The chat program. It runs in the calculator's Python Shell, and also in a terminal on PC. |
| `know.py` | Its knowledge: about 200 topics, world capitals, chat replies, jokes, riddles, quiz questions and more. |
| `chat_pc.py` | The PC version: the same chat in its own window. Needs only Python 3 with `tkinter`. |

## Running it

**Calculator:** copy **both** `chat.py` and `know.py` onto the calculator, in the same place. Open the **Python** app, pick `chat.py` and run it. Type a message at the `>` prompt and press **EXE**. Use **SHIFT** then **ALPHA** to lock the letter keys while you type words.

`chat.py` loads `know.py` with an import, which the Python app supports. If `know.py` is missing (or the calculator runs out of memory loading it), Calc Chat still starts, says "know.py is missing, so I know less", and can still do maths, units, jokes and games. To check the import on its own, open the Shell and type `import know` and then `len(know.KB)`, which should show `216`.

**PC:** run `python3 calc-chat/chat_pc.py`. Type in the box at the bottom of the window and press **Enter**. Your messages show in orange. Saying **bye** or closing the window stops it. To chat in a terminal instead, run `python3 calc-chat/chat.py`.

Type **help** to see what it can do, and **bye** to stop.

If the replies wrap in the middle of words on your screen, change `COLS` at the top of the chat code to the number of characters that fit on a line.

## How it reads your messages

- It ignores capitals and punctuation.
- It understands common slang and short forms: `u`, `r`, `ur`, `im`, `whats`, `dont`, `thx`, `idk`, `hru` and more.
- It fixes small typos in words of 5 letters or more: one wrong, missing or extra letter, or two letters swapped. For example `einstien`, `photosynthsis` and `gravty` all work.
- It matches phrases anywhere in a message, so `hey, can you tell me a joke please` works as well as `joke`.

## What it can do

| Type | It does |
|---|---|
| `2(3+4)^2`, `3x4`, `sqrt 16`, `sin(pi/6)`, `log10(1000)` | Maths. Trig uses radians, `log` and `ln` are natural logs, `fact(5)` is 5!, and `ans` is the last answer. |
| `five plus three`, `20 percent of 80`, `two hundred times 3`, `what percent is 3 of 12` | Maths in words. |
| `solve 2x+3=11`, `solve x^2-5x+6=0` | Solves equations in `x`, up to `x^2`, including answers that aren't real numbers. |
| `factor 360`, `is 97 prime`, `10 in binary`, `255 in hex`, `ff hex to decimal` | Primes, factors and number bases. |
| `average 3 4 5`, `median 1 9 3`, `sum 1 2 3`, `7 times table` | Averages and times tables. |
| `5 km to mi`, `100 f to c`, `how many cm in a metre` | Converts length, mass, volume, time, speed and temperature units. |
| `what is gravity`, `who was newton`, `tell me about the moon`, `black holes` | Explains about 200 topics in science, maths, history, people, geography, tech and English. `more` gives extra detail on some topics. |
| `capital of japan`, `paris is the capital of what` | Capitals of about 75 countries. |
| `joke`, `fact`, `story`, `poem`, `cheer me up`, `should i ...` | Jokes, fun facts, tiny stories, poems, compliments and a magic 8-ball. |
| `guess`, `riddle`, `quiz`, `rock` / `paper` / `scissors`, `flip`, `roll 2d6` | Games. Say `stop` or `give up` to end one early. |
| `what should i play` | Suggests one of the calculator games in this collection. |
| `my name is ...`, `i like ...`, `remember ...` | It remembers your name, what you like and notes until you stop it. Ask `what do you remember`. |
| `reverse hello`, `how many letters in banana`, `random number between 1 and 6` | Small word and number tricks. |

It also answers lots of everyday chat: greetings, how it's doing, how you feel, homework and sleep tips, favourite things, and questions about itself. If it doesn't understand a message, it says so and suggests what to try.

## Making changes

Like the games, `chat_pc.py` is the calculator file with a section at the top that sends `input()` and `print()` through a `tkinter` window. Everything below the line containing `chat (same as` matches `chat.py`, so apply chat changes to **both** files.

To teach it more, add lines to `know.py`:

- A topic goes in `KB` as `'/topic/other name/=answer~more detail'`.
- A chat reply goes in `TALK` as `'trigger;another trigger|reply|another reply'`. A trigger starting with `=` must be the whole message, and `{n}` in a reply becomes the user's name.

Keep both calculator files under 300 lines of at most 255 characters each. That's the most the calculator's Python app can open.

## Disclaimer

Calc Chat is an independent hobby project. It isn't affiliated with, endorsed by or connected to Anthropic or Casio. Claude is a trademark of Anthropic, and Casio and fx-CG100 are trademarks of Casio Computer Co., Ltd. Calc Chat doesn't use Claude or any other AI model.
