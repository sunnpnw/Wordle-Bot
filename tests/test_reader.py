"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
from boards import draw_board, make_templates

from vision.letters import LETTERS
from vision.reader import finished_rows, read_word
from vision.tiles import split_tiles

TEMPLATES = make_templates(38)
SETS = {"test": TEMPLATES}
ALLOWED = {"soare", "ditch"}
SOARE = ("soare", [0, 0, 2, 1, 2])

WRONG = {letter: TEMPLATES[LETTERS[(i + 1) % 26]] for i, letter in enumerate(LETTERS)}


def first_row(*rows):
    return split_tiles(draw_board(list(rows)))[0]


def test_finished_rows_on_an_empty_board():
    assert finished_rows(split_tiles(draw_board([])), SETS, ALLOWED) == []


def test_finished_rows_gives_word_and_pattern():
    board = draw_board([SOARE, ("ditch", [0, 0, 0, 1, 0])])
    assert finished_rows(split_tiles(board), SETS, ALLOWED) == [("soare", 207), ("ditch", 27)]


def test_a_typed_row_that_is_not_submitted_is_left_out():
    board = draw_board([SOARE, ("dit", None)])
    assert finished_rows(split_tiles(board), SETS, ALLOWED) == [("soare", 207)]


def test_the_wrong_set_reads_a_word_that_is_not_allowed():
    assert read_word(first_row(SOARE), {"wrong": WRONG}, ALLOWED) == ("rnzqd", [0, 0, 2, 1, 2])


def test_tries_the_next_set_when_the_word_is_not_allowed():
    sets = {"a_wrong": WRONG, "b_right": TEMPLATES}
    assert read_word(first_row(SOARE), sets, ALLOWED) == ("soare", [0, 0, 2, 1, 2])


def test_the_closer_set_wins_even_when_both_read_a_real_word():
    other_font = make_templates(60)
    other_font["s"], other_font["e"] = other_font["e"], other_font["s"]
    sets = {"a_other_font": other_font, "b_this_font": TEMPLATES}
    assert read_word(first_row(SOARE), sets, {"soare", "eoars"}) == ("soare", [0, 0, 2, 1, 2])


def test_keeps_the_closest_reading_when_no_set_gives_an_allowed_word():
    sets = {"a_other_font": make_templates(60), "b_this_font": TEMPLATES}
    assert read_word(first_row(SOARE), sets, set()) == ("soare", [0, 0, 2, 1, 2])


def test_skips_a_set_that_does_not_have_all_26_letters():
    part = {letter: TEMPLATES[letter] for letter in "abcde"}
    assert read_word(first_row(SOARE), {"a_part": part, "b_right": TEMPLATES}, set()) == ("soare", [0, 0, 2, 1, 2])
