"""
Tiles: cuts the board picture into tiles and finds the color of each tile.

How it works:
  1. Cut the picture into 6 rows of 5 tiles   (split_tiles)
  2. Find the background color of a tile      (tile_color)
  3. Match it to the nearest Wordle color     (color_distance)

Run: python -m vision.tiles   (test: prints the colors it sees)

AI use: This code was drafted by me and written by Claude (AI).
"""
import sys
import time

import numpy as np

from vision.screen import grab, select_region

SWATCHES = [
    ((255, 255, 255), None),
    ((18, 18, 19), None),
    ((120, 124, 126), 0),
    ((58, 58, 60), 0),
    ((201, 180, 88), 1),
    ((181, 159, 59), 1),
    ((106, 170, 100), 2),
    ((83, 141, 78), 2),
]

EMOJI = {None: "⬜", 0: "⬛", 1: "🟨", 2: "🟩"}


# Cut the board picture into 6 rows of 5 tiles
def split_tiles(image, rows=6, cols=5):
    width, height = image.size
    cell_w = width / cols
    cell_h = height / rows
    tiles = []
    for r in range(rows):
        row = []
        for c in range(cols):
            box = (round(c * cell_w), round(r * cell_h), round((c + 1) * cell_w), round((r + 1) * cell_h))
            row.append(image.crop(box))
        tiles.append(row)
    return tiles


# Measure how different two colors are (0 means the same color)
def color_distance(a, b):
    return sum((float(x) - float(y)) ** 2 for x, y in zip(a, b))


# Find the tile's color: 0 grey, 1 yellow, 2 green, or None if it is not colored yet
def tile_color(tile):
    width, height = tile.size
    inside = tile.convert("RGB").crop((width // 8, height // 8, width - width // 8, height - height // 8))
    rgb = np.median(np.array(inside).reshape(-1, 3), axis=0)

    nearest = None
    nearest_distance = float("inf")
    for swatch, color in SWATCHES:
        distance = color_distance(rgb, swatch)
        if distance < nearest_distance:
            nearest = color
            nearest_distance = distance
    return nearest


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    box = select_region()
    if box is None:
        print("No box selected.")
    else:
        time.sleep(0.5)
        for row in split_tiles(grab(box)):
            print("".join(EMOJI[tile_color(tile)] for tile in row))
