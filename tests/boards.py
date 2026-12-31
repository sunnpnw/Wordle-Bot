"""
Test helpers written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
from PIL import Image, ImageDraw, ImageFont

from vision.letters import LETTERS, letter_mask

FILL = {None: (255, 255, 255), 0: (120, 124, 126), 1: (201, 180, 88), 2: (106, 170, 100)}


def draw_tile(letter, color, size=40):
    tile = Image.new("RGB", (size, size), FILL[color])
    if letter:
        ink = (0, 0, 0) if color is None else (255, 255, 255)
        font = ImageFont.load_default(size=int(size * 0.55))
        ImageDraw.Draw(tile).text((size / 2, size / 2), letter.upper(), font=font, fill=ink, anchor="mm")
    return tile


def draw_board(rows, cell=44):
    board = Image.new("RGB", (5 * cell, 6 * cell), (255, 255, 255))
    for r in range(6):
        word, colors = rows[r] if r < len(rows) else ("", None)
        for c in range(5):
            letter = word[c] if c < len(word) else None
            color = colors[c] if colors else None
            board.paste(draw_tile(letter, color, cell - 6), (c * cell + 3, r * cell + 3))
    return board


def make_templates(size=38):
    return {letter: letter_mask(draw_tile(letter, None, size)) for letter in LETTERS}
