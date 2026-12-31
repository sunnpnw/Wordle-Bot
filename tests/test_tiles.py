"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
from PIL import Image, ImageDraw

from vision.tiles import split_tiles, tile_color

WHITE, GREY, YELLOW, GREEN = (255, 255, 255), (120, 124, 126), (201, 180, 88), (106, 170, 100)
DARK_EMPTY, DARK_GREY, DARK_YELLOW, DARK_GREEN = (18, 18, 19), (58, 58, 60), (181, 159, 59), (83, 141, 78)


def solid(rgb, letter=None):
    tile = Image.new("RGB", (40, 40), rgb)
    if letter:
        ImageDraw.Draw(tile).rectangle((16, 12, 23, 27), fill=letter)
    return tile


def make_board(colors, background=WHITE, width=221, height=266):
    board = Image.new("RGB", (width, height), background)
    draw = ImageDraw.Draw(board)
    cell_w, cell_h = width / 5, height / 6
    for r, row in enumerate(colors):
        for c, rgb in enumerate(row):
            left, top = c * cell_w + 3, r * cell_h + 3
            draw.rectangle((left, top, left + cell_w - 6, top + cell_h - 6), fill=rgb)
    return board


def test_light_mode_colors():
    assert [tile_color(solid(rgb)) for rgb in (WHITE, GREY, YELLOW, GREEN)] == [None, 0, 1, 2]


def test_dark_mode_colors():
    assert [tile_color(solid(rgb)) for rgb in (DARK_EMPTY, DARK_GREY, DARK_YELLOW, DARK_GREEN)] == [None, 0, 1, 2]


def test_a_white_letter_does_not_change_the_color():
    assert tile_color(solid(GREEN, letter=WHITE)) == 2
    assert tile_color(solid(DARK_GREY, letter=WHITE)) == 0


def test_a_bold_letter_does_not_change_the_color():
    # As wide and tall as a bold M: it covers the whole middle of the tile
    for rgb, color in ((GREY, 0), (YELLOW, 1), (GREEN, 2)):
        tile = solid(rgb)
        ImageDraw.Draw(tile).rectangle((9, 10, 30, 29), fill=WHITE)
        assert tile_color(tile) == color


def test_a_black_letter_on_an_empty_tile_is_still_empty():
    assert tile_color(solid(WHITE, letter=(0, 0, 0))) is None


def test_colors_close_to_a_swatch_still_match():
    assert tile_color(solid((110, 165, 105))) == 2
    assert tile_color(solid((195, 175, 95))) == 1


def test_split_tiles_gives_6_rows_of_5():
    tiles = split_tiles(make_board([[WHITE] * 5] * 6))
    assert len(tiles) == 6
    assert all(len(row) == 5 for row in tiles)
    assert tiles[0][0].size == (44, 44)


def test_split_tiles_then_tile_color_reads_the_board():
    colors = [
        [GREY, GREY, GREEN, YELLOW, GREEN],
        [GREY, GREY, GREY, YELLOW, GREY],
        [GREEN] * 5,
        [WHITE] * 5,
        [WHITE] * 5,
        [WHITE] * 5,
    ]
    tiles = split_tiles(make_board(colors))
    assert [[tile_color(t) for t in row] for row in tiles] == [
        [0, 0, 2, 1, 2],
        [0, 0, 0, 1, 0],
        [2, 2, 2, 2, 2],
        [None] * 5,
        [None] * 5,
        [None] * 5,
    ]
