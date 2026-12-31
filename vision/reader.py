"""
Reader: reads the finished rows on the board as words and colors.

How it works:
  1. Find the 5 colors of a row                              (read_word)
  2. Read the word with every letter set and keep the best   (read_word)
  3. Go down the board until a row is not finished           (finished_rows)

Run: python -m vision.reader   (test: prints the rows it reads)

AI use: This code was drafted by me and written by Claude (AI).
"""
import sys
import time

from solver.feedback import to_pattern
from solver.matrix import load_words
from vision.letters import TEMPLATES, closest_letter, load_templates
from vision.screen import grab, select_region
from vision.tiles import EMOJI, split_tiles, tile_color


# Read the word and colors of one row, or return None if the row is not finished
def read_word(row, template_sets, allowed):
    colors = [tile_color(tile) for tile in row]
    if None in colors:
        return None

    readings = []
    for templates in template_sets.values():
        if len(templates) < 26:
            continue
        found = [closest_letter(tile, templates) for tile in row]
        if any(letter is None for letter, difference in found):
            return None
        word = "".join(letter for letter, difference in found)
        total = sum(difference for letter, difference in found)
        readings.append((word not in allowed, total, word))
    if not readings:
        return None

    not_allowed, total, word = min(readings)
    return word, colors


# Read the rows from the top and stop at the first one that is not finished
def finished_rows(tiles, template_sets, allowed):
    rows = []
    for row in tiles:
        read = read_word(row, template_sets, allowed)
        if read is None:
            break
        word, colors = read
        rows.append((word, to_pattern(colors)))
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    template_sets = load_templates(TEMPLATES)
    guesses, answers = load_words("data/words.db")
    box = select_region()
    if box is None:
        print("No box selected.")
    else:
        time.sleep(0.5)
        picture = grab(box)
        picture.save("data/board.png")
        for word, pattern in finished_rows(split_tiles(picture), template_sets, set(guesses)):
            print("".join(EMOJI[pattern // 3**i % 3] for i in range(5)), word.upper())
        print("(The picture I read is saved in data/board.png)")
