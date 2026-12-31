# Wordle Assistant
#### Video Demo: https://youtu.be/zq9PEppBa8k
#### Description:

In Wordle, you have six tries to find a secret word. Wordle Assistant watches the game on my screen and tells me the best word to type next. I start it by dragging a box over the board. After that, I only play the game: the program reads the letters and colors by itself, and prints its suggestions in the terminal.

I tested it on all 2,309 possible answers. It solved every one of them, in about 3.46 guesses on average.

## How to run it

```
pip install -r requirements.txt
python project.py
```

The first run takes about 1 to 1.5 minutes, because it has to build the pattern table. After that, it loads the saved table.

## How it works

1. **Load the data.** The program loads a table containing the color patterns for every guess and answer. Each row is a guess, and each column is an answer. There are 12,953 guesses but only 2,309 answers, because some words can be guessed but are never the answer.
2. **Read the board.** Every second, it takes a picture of the board and cuts it into 30 tiles. It finds the color of each tile, and compares each letter with saved pictures of A to Z. The picture with the smallest difference wins.
3. **Remove words.** When there is a new row, it keeps only the words with the same pattern number. This is also how "Winnable" works: it says yes if the guess is still one of the possible answers.
4. **Rank the guesses.** It scores every guess by its expected bits, and shows the best five. One bit of information cuts the list in half, so more bits usually means fewer words left.

Steps 2 to 4 repeat until one word is left.

### What a pattern number is

Gray is 0, yellow is 1, and green is 2. The five tiles are worth 1, 3, 9, 27 and 81. For example, if I guess SOARE and the answer is SMILE, the S and the E are green, so the number is 2×1 + 2×81 = 164. Every pattern gets its own number, from 0 to 242.

## Files

| File | What it does |
|---|---|
| `project.py` | The main program: loads the data, then watches the board in a loop |
| `benchmark.py` | Plays every possible answer and prints the results |
| `solver/feedback.py` | Gives the colors of a guess against an answer, as a pattern number |
| `solver/matrix.py` | Builds, saves and loads the pattern table |
| `solver/ranker.py` | Removes the words that don't fit, and ranks the guesses |
| `vision/screen.py` | Lets me drag a box over the board, and takes pictures of it |
| `vision/tiles.py` | Cuts the picture into tiles and finds their colors |
| `vision/letters.py` | Reads the letter in a tile, and records the letters of a new site |
| `vision/reader.py` | Puts the letters and colors together into rows |
| `vision/templates/` | The saved pictures of A to Z, one set for each Wordle site |
| `data/build_db.py` | Puts the two word lists into a SQLite database |
| `data/raw/` | The two word lists |
| `tests/` | The tests, which run with `python -m pytest` |

## Design choices

**A saved table instead of working out the colors each time.** Ranking compares every guess with every answer that is still possible, which can be about 30 million pairs. Looking them up in a table is much faster than working them out again on every turn.

**Suggesting words that can't be the answer.** Sometimes the best guess is a word that can't win. If I guess SOARE and 23 words are left, the program suggests PLING. It is not one of the 23, but it splits them into 16 groups, while SMILE splits them into only 8.

**Reading the board twice.** The tiles flip when a guess is entered, so a picture can catch them halfway. The program waits until it reads the same thing two times in a row before it uses a new row.

**One set of letters for each site.** Different Wordle sites use different fonts. The program tries every saved set, and prefers the one that reads a real word.

## AI use

I built this project with help from Claude, an AI assistant. The comment at the top of each file says how AI was used in it.
