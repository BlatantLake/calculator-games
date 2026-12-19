# Calc Chat

A tiny offline chat helper for the **Casio fx-CG100** graphing calculator. It isn't an AI model: it is a few hundred lines of Python rules, a small knowledge file and a tiny next-word guesser, so it understands only the kinds of messages described below. It runs with no internet connection. The idea was inspired by AI chat assistants such as Claude, but Calc Chat says plainly that it isn't one.

## Files

| File | What it is |
|---|---|
| `chat.py` | The chat program. On the calculator it uses `chatui.py`'s screen (without it, it runs in the Python Shell); it also runs in a terminal on PC. |
| `chatui.py` | The calculator's chat screen: the chat above, the line you type at the bottom, the calculator's keys (letters, maths keys, the CATALOG) and the home screen's `HOME` key. |
| `mathui.py` | Draws the maths in replies like a textbook, on the calculator and on PC: a square-root sign over its number, any root (`nroot(4,5)`: a 4 on the root sign), log to a base (`logb(2,8)`: a small 2), raised powers (`x²`, `10⁴`), `×`, `±`, `π`, and short fractions like `11/12` stacked. It also draws the maths templates in the line you're typing, with their empty boxes and the cursor. Without it, maths shows and is typed as plain text (`6sqrt2`, `x^2`, `nroot(`). |
| `brain.py` | Finds the topic that best fits a question, and the next-word guesser behind `babble`. |
| `alg.py` | Maths, loaded when a message has a number: exact algebra (expand, factorise, solve linear/quadratic/simultaneous, complete the square), surds, fractions, prime factors, HCF/LCM, and the calculator's functions (trig in degrees, log, 5!, 10C3, cbrt, standard form). Without it, chat does plain maths only. |
| `alg2.py` | More maths for `alg.py`: percentages (increase 80 by 15%, 3/4 as a percentage, 45% as a fraction), mod, factors of 24, cube root of 64, areas and volumes (area of a circle with radius 5), mixed numbers (3 1/2), 1e5, two-letter difference of two squares, Syntax ERROR for things like `2+`, and derivatives and integrals of polynomials. |
| `know.py` | Its knowledge: about 260 topics, world capitals, chat replies, jokes, riddles, quiz questions and more. |
| `cat.py` | The **CATALOG** (accents, functions, symbols to pick), the `n~`-style accent shortcuts, and the door to the translator. |
| `idx.py`, `bio.py`, `bio2.py`, `chem.py`, `chem2.py`, `phys.py`, `phys2.py`, `maths.py`, `geo.py`, `stats.py` | A GCSE dictionary: about 870 terms in biology, chemistry, physics, maths, geography and statistics, with short definitions and the key equations. `idx.py` lists every key word and loads just the one subject file that holds the answer, then frees it. |
| `tr.py`, `es1.py`-`es4.py` | Spanish <-> English: the translator and about 1,600 GCSE words and phrases, loaded only when you ask for a translation. |
| `chat_pc.py` | The PC version: the same chat in its own window. Needs only Python 3 with `tkinter`. |

## Running it

**Calculator:** copy `chat.py`, `chatui.py`, `mathui.py`, `know.py`, `brain.py`, `alg.py`, `alg2.py`, `cat.py`, `tr.py`, `es1.py` to `es4.py`, and `idx.py` with its subject files (`bio.py`, `bio2.py`, `chem.py`, `chem2.py`, `phys.py`, `phys2.py`, `maths.py`, `geo.py`, `stats.py`) onto the calculator, in the same place. Open the **Python** app, pick `chat.py` and run it (or open **Calc Chat** from the [home screen](../home/)). The chat fills the screen and you type on the calculator's own keys, on the line at the bottom:

| Key | What it does |
|---|---|
| Letter keys | Type the orange letter on the key (A on `x`, up to Z on `0`; `.` is a space). The chat starts with letters locked in lower case: **abc** shows top right. |
| `SHIFT`, then `ALPHA` | Lock the letters on (**abc**) or off (**123**: numbers and maths), like the calculator's alpha lock |
| `ALPHA` (letters locked) | Swap between lower case (**abc**) and capitals (**ABC**) |
| `ALPHA` (letters not locked) | The next key types one letter: press once for lower case (**a**), twice for a capital (**A**), three times to cancel (**123**) |
| `0`-`9` `.` `+` `-` `×` `÷` (in **123**) | Type that character |
| Maths keys (in **123**) | Like the calculator's maths input, these put in a template with empty boxes to fill in, drawn as it will look: the fraction key (a stacked fraction), `√` (a square root), the power key (a raised box), `x²` (a raised 2), `e^` (e with a raised box), `×10^x` (×10 with a raised box). The cursor goes into the first box. The others type text: `x`, `,`, `sin` `cos` `tan`, `(` `)` and `FORMAT` (`ans`, the orange Ans on it). Brackets you leave open are closed when you send. |
| `SHIFT`, then a key | The key's green function, as on the calculator: on `√`, a root with a box for which root and a box under it (the 4th root of 5, sent as `nroot(4,5)`); on the power key, log with a box for the base and a box for the number (log base 2 of 8 is 3, sent as `logb(2,8)`); `log(` on `x²`, `ln(` on `e^`, `asin(` `acos(` `atan(` on `sin` `cos` `tan`, `pi` on `7`, `=` on `(`, `:` on `,`, `[` `]` on `4` `5`. On a letter key with no green function (with letters on), the letter in the other case: a capital, or lower case when on **ABC**. **SHIFT** shows top right until the next key. |
| `CATALOG` (or `TOOLS`, `VARIABLE`) | Open the catalog: **Accents** (`n~` `a'` `??` and so on, which become ñ á ¿ when you send, as the calculator's screen can only draw plain letters), **Functions** and **Symbols** (`?` `!` `=` `'` and more). The arrows pick (going past the edge moves to the next section), `OK` or `EXE` types it, and `DEL`, `BACK` or `CATALOG` closes it. |
| `^` `v` (up and down arrows) | In a template: go to the box above or below (a fraction's top or bottom, a root's small number or what's under it). Otherwise, up brings back your last message to send again or change. |
| `<` `>` (left and right arrows) | Move the cursor (`\|`) along the line, like on the calculator: whatever you type, or pick from the catalog, goes in at the cursor. Inside a template it steps through each box in turn (press right at the end of the last box to get out). Going past one end takes it round to the other. A long line runs onto more rows (up to about four), so you can see it all. |
| `DEL` (or `BACK`) | Delete the character before the cursor. Just after a template, it steps into it; at the start of a box, it removes the template if all its boxes are empty. On an empty line, it leaves the chat (from the home screen, back to it). Right after you delete the last letter, one more press does nothing, so clearing a line can't throw you out. |
| `EXE` (or `OK`) | Send the message |
| `HOME` (opened from the home screen) | Show the home screen; the chat waits, and opening Calc Chat again carries on. Sending `home` does the same. |
| `HOME` (run on its own) | Leave the chat. |
| `AC` | Stop. Opened from the home screen, this goes back to the Shell; type `R()` and press `EXE` to come back. |

Send **bye** (or `quit`) to end the chat: from the home screen, that goes back to it. If a letter key types the wrong letter, or `SHIFT` and `ALPHA` (or `CATALOG`) do the wrong thing on your calculator, run `keytest.py` (in the home folder) and send the codes, so the letters can be matched up. Without `chatui.py`, the chat runs in the Shell instead: type at the `>` prompt and press **EXE** (**SHIFT** then **ALPHA** locks the letter keys).

`chat.py` loads `know.py`, `brain.py` and `cat.py` with imports, which the Python app supports. So that the chat opens quickly, the screen comes up first and they load a moment later, as soon as no key is down (**loading** shows top right). If you start typing straight away, your first message loads them instead, so its reply takes a little longer. If `know.py` is missing (or the calculator runs out of memory loading it), Calc Chat still starts, says "know.py is missing, so I know less", and can still do maths, units, jokes and games. Without `brain.py` it still answers `what is ...` questions, but can't find topics from other wording or babble. To check the import on its own, open the Shell and type `import know` and then `len(know.KB)`, which should show `259`.

**PC:** run `python3 calc-chat/chat_pc.py`. Type in the box at the bottom of the window and press **Enter**. Your messages show in orange. Saying **bye** or closing the window stops it. Opened from the home screen, **Esc** or sending `home` goes back to it. To chat in a terminal instead, run `python3 calc-chat/chat.py`.

Type **help** to see what it can do, and **bye** to stop.

If the replies wrap in the middle of words on your screen, change `COLS` at the top of the chat code to the number of characters that fit on a line.

## How it reads your messages

- It ignores capitals and punctuation.
- It understands common slang and short forms: `u`, `r`, `ur`, `im`, `whats`, `dont`, `thx`, `idk`, `hru` and more.
- It fixes small typos in words of 5 letters or more: one wrong, missing or extra letter, or two letters swapped. For example `einstien`, `photosynthsis` and `gravty` all work.
- It matches phrases anywhere in a message, so `hey, can you tell me a joke please` works as well as `joke`.
- For questions, it picks the topic that shares the most words with the question, counting rare words most. So `who painted the mona lisa` finds Leonardo da Vinci and `who invented the light bulb` finds Edison, even though neither question names its topic. If too few words match, it says it doesn't know rather than guess.
- It remembers the last topic, so `when was he born` or `how far away is it` asks about the last thing it talked about.

## What it can do

| Type | It does |
|---|---|
| `2(3+4)^2`, `3x4`, `sqrt 16`, `sin 30`, `log 1000`, `ln e` | Maths. Like the calculator, trig is in degrees, `log` is base 10 and `ln` is the natural log; `fact(5)` is 5!, and `ans` is the last answer. Impossible sums like `tan 90`, `sqrt -4` or `log 0` give a Math ERROR. |
| `five plus three`, `20 percent of 80`, `two hundred times 3`, `what percent is 3 of 12` | Maths in words. |
| `solve 2x+3=11`, `solve x^2-5x+6=0` | Solves equations in `x`, up to `x^2`, including answers that aren't real numbers. The word `solve` is optional: `2x+3=11` or `2x+y=7, x-y=2` on its own gets solved too. |
| `derivative of x^3+2x`, `differentiate 2xy+y^2 with respect to y`, `d/dt 4t^3`, `integrate 3x^2`, `integrate x^2 from 0 to 3` | Differentiates and integrates polynomials (any letter, surds like `2sqrt3 x` too). An integral without limits ends `+ c`; with `from a to b` it works out the number. |
| `expand (x-2)(x+2)`, then `factorise it`, then `solve it` | Remembers the last expression, so `it`, `that` or `the answer` carries on from it (`now solve it` works too). |
| `factor 360`, `is 97 prime`, `10 in binary`, `255 in hex`, `ff hex to decimal` | Primes, factors and number bases. |
| `average 3 4 5`, `median 1 9 3`, `sum 1 2 3`, `7 times table` | Averages and times tables. |
| `5 km to mi`, `100 f to c`, `how many cm in a metre` | Converts length, mass, volume, time, speed and temperature units. |
| `what is gravity`, `who was newton`, `tell me about the moon`, `black holes` | Explains about 260 topics in science, maths, history, people, geography, tech and English. `more` gives extra detail on some topics. |
| `define isotope`, `what is osmosis`, `equation for kinetic energy`, `what is meant by a reversible reaction`, `how do you calculate density`, `longshore drift?`, `what is the iqr` | GCSE definitions (UK, AQA/Edexcel/OCR level) of about 870 terms in biology, chemistry, physics, maths, geography and statistics, with key equations. |
| `translate hello to spanish`, `what is cat in spanish`, `how do you say thank you in spanish`, `spanish for dog`, `english for perro`, `what does gato mean`, `translate me gusta el futbol` | Spanish <-> English (GCSE words and phrases), like `hello -> hola`. Phrases it doesn't know are done word by word, with unknown words in `[ ]` and numbers kept (`translate I have 2 dogs` gives `tengo 2 perros`). Accents are optional: `futbol` finds `fútbol`. |
| `catalog` (or `cat menu`; `cat` alone is just the animal) | A menu of characters: 1 Accents (á é í ó ú ü ñ ¿ ¡ and capitals), 2 Functions (`sqrt(`, `cbrt(`, `nroot(`, `^`, `logb(`, `pi`, trig, `log(`, `ln(`, `exp(`, `abs(`, `!`, `nPr`, `nCr`, `gcd(`, `lcm(`, `Ans`), 3 Symbols. Type a section's number, then an item's (`0` or a blank line goes back). The item goes into your next message where you type `_`, or on the end. |
| `n~` `a'` `e'` `i'` `o'` `u'` `u:` `??` `!!` | Shortcuts in any message: typing `nin~o` gives ñ, á, é, í, ó, ú, ü, ¿ and ¡ (capitals too, like `N~`). `??` and `!!` work before a word (`??que'` gives ¿qué); English like `you're` and `o'clock` is left alone. On the calculator, if the Shell can't draw these letters, keep using the shortcuts: the translator understands words with or without accents. |
| `capital of japan`, `paris is the capital of what` | Capitals of about 75 countries. |
| `joke`, `fact`, `story`, `poem`, `cheer me up`, `should i ...` | Jokes, fun facts, tiny stories, poems, compliments and a magic 8-ball. |
| `guess`, `riddle`, `quiz`, `rock` / `paper` / `scissors`, `flip`, `roll 2d6` | Games. Say `stop` or `give up` to end one early. |
| `babble`, `babble about space`, `continue the moon is`, `next word the sun` | A tiny next-word guesser. It writes by picking, over and over, a word that followed the last two words somewhere in `know.py`. `next word` shows its guesses and how often it saw each. LLMs also write one word at a time, but learn from billions of words; this one has a few thousand, so it writes cheerful nonsense. |
| `what should i play` | Suggests one of the calculator games in this collection. |
| `my name is ...`, `i like ...`, `remember ...` | It remembers your name, what you like and notes until you stop it. Ask `what do you remember`. |
| `reverse hello`, `how many letters in banana`, `random number between 1 and 6` | Small word and number tricks. |

It also answers lots of everyday chat: greetings, how it's doing, how you feel, homework and sleep tips, favourite things, and questions about itself. If it doesn't understand a message, it says so and suggests what to try.

## Making changes

Like the games, `chat_pc.py` is the calculator file with a section at the top that sends `input()` and `print()` through a `tkinter` window. Everything below the line containing `chat (same as` matches `chat.py`, so apply chat changes to **both** files.

To teach it more, add lines to `know.py`:

- A topic goes in `KB` as `'/topic/other name/=answer~more detail'`.
- A chat reply goes in `TALK` as `'trigger;another trigger|reply|another reply'`. A trigger starting with `=` must be the whole message, and `{n}` in a reply becomes the user's name.

Topics added to `KB` are found by `brain.py`'s search and used by `babble` automatically.

GCSE dictionary entries go in a subject file (`bio.py` etc.) as `'key/other key|definition'`, in lower case with no punctuation in the keys. Add the new keys to that file's line in `K` in `idx.py` too. `what is ...`, `define ...`, `explain ...`, `what does ... mean`, `equation for ...` and a bare `osmosis?` all look there first (a `know.py` topic with exactly that name still wins), and small typos are forgiven.

Keep the calculator files under 300 lines of at most 255 characters each. That's the most the calculator's Python app can open.

## Disclaimer

Calc Chat is an independent hobby project. It isn't affiliated with, endorsed by or connected to Anthropic or Casio. Claude is a trademark of Anthropic, and Casio and fx-CG100 are trademarks of Casio Computer Co., Ltd. Calc Chat doesn't use Claude or any other AI model.
