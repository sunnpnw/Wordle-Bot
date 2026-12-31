"""
Letters: reads the letter in a tile by comparing it with saved pictures of A to Z.

How it works:
  1. Record the pictures of A to Z, once per site         (record_templates)
  2. Turn a tile into a 20 x 20 picture of its letter     (letter_mask)
  3. Pick the saved letter with the smallest difference   (closest_letter)

Run: python -m vision.letters SITE_NAME   (records the letters of a new site)

AI use: This code was drafted by me and written by Claude (AI).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from vision.screen import grab, select_region
from vision.tiles import split_tiles, tile_color

LETTERS = "abcdefghijklmnopqrstuvwxyz"
TEMPLATES = "vision/templates"


# Cut the letter out of a tile as a 20 x 20 picture, or return None if there is no letter
def letter_mask(tile, size=20):
    rgb = np.array(tile.convert("RGB")).astype(float)
    height, width, _ = rgb.shape
    inner = rgb[height // 5: height - height // 5, width // 5: width - width // 5]
    background = np.median(inner.reshape(-1, 3), axis=0)
    distance = np.sqrt(np.sum((inner - background) ** 2, axis=2))
    if distance.max() < 80:
        return None
    ink = distance > distance.max() / 2
    if ink.sum() < ink.size * 0.02:
        return None

    rows = np.where(ink.any(axis=1))[0]
    cols = np.where(ink.any(axis=0))[0]
    letter = ink[rows[0]: rows[-1] + 1, cols[0]: cols[-1] + 1]
    side = max(letter.shape)
    square = np.zeros((side, side), dtype=bool)
    top = (side - letter.shape[0]) // 2
    left = (side - letter.shape[1]) // 2
    square[top: top + letter.shape[0], left: left + letter.shape[1]] = letter

    picture = Image.fromarray(square.astype(np.uint8) * 255).resize((size, size), Image.BILINEAR)
    picture = picture.filter(ImageFilter.BoxBlur(1))
    return np.array(picture) / 255


# Save one letter picture as a .png file
def save_template(mask, path):
    Image.fromarray(np.round(mask * 255).astype(np.uint8)).save(path)


# Load the saved letter pictures, one set per site
def load_templates(folder):
    sets = {}
    for path in sorted(Path(folder).glob("*/*.png")):
        if path.stem in LETTERS:
            sets.setdefault(path.parent.name, {})[path.stem] = np.array(Image.open(path)) / 255
    return sets


# Find the saved letter that looks most like the tile, and how different it is
def closest_letter(tile, templates):
    mask = letter_mask(tile)
    if mask is None:
        return None, None

    best = None
    fewest = float("inf")
    for letter, template in templates.items():
        different = np.sum(np.abs(mask - template))
        if different < fewest:
            best = letter
            fewest = different
    return best, fewest


# Split LETTERS into groups of 5: "abcde", "fghij"
def letter_groups():
    return [LETTERS[i:i + 5] for i in range(0, len(LETTERS), 5)]


# Find the first row with typed letters that are not colored yet
def typed_row(tiles, count):
    for row in tiles:
        if all(tile_color(t) is None and letter_mask(t) is not None for t in row[:count]):
            return row[:count]
    return None


# Ask the user to type A to Z, 5 letters at a time, and save a picture of each letter
def record_templates(folder):
    Path(folder).mkdir(parents=True, exist_ok=True)
    print("Drag a box over the Wordle board.")
    box = select_region()
    if box is None:
        print("No box selected.")
        return

    for group in letter_groups():
        while True:
            input(f"In Wordle, clear the current row and type {group.upper()} (don't press Enter there). Then press Enter here.")
            picture = grab(box)
            row = typed_row(split_tiles(picture), len(group))
            if row is not None:
                break
            picture.save(Path(folder) / "_last_try.png")
            print("Couldn't find those letters on the board. Try again.")
            print(f"(What I saw is saved in {Path(folder) / '_last_try.png'})")
        for letter, tile in zip(group, row):
            save_template(letter_mask(tile), Path(folder) / f"{letter}.png")
        print("Saved", group.upper())
    Path(folder, "_last_try.png").unlink(missing_ok=True)
    print(f"All 26 letters saved in {folder}.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m vision.letters SITE_NAME   (for example: wordle)")
    record_templates(Path(TEMPLATES) / sys.argv[1])
