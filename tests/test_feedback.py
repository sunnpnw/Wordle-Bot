"""
Test cases written with help from Claude (an AI tool by Anthropic),
cited as the CS50x final project rules require.
"""
import pytest

from solver.feedback import feedback, to_pattern


def p(digits):
    """Turn '20110' into a pattern number. Digit i is the color of letter i:
    0 = grey, 1 = yellow, 2 = green."""
    return sum(int(d) * 3**i for i, d in enumerate(digits))


@pytest.mark.parametrize("guess, answer, expected", [
    ("crane", "crane", "22222"),  # all green
    ("crane", "moist", "00000"),  # nothing in common
    ("crane", "react", "11201"),  # A green; C, R, E are elsewhere
    ("speed", "abide", "00101"),  # answer has one E: first E yellow, second grey
    ("speed", "shred", "20022"),  # the green E uses the only E: other E grey
    ("llama", "hello", "11000"),  # answer has two Ls: both Ls yellow
    ("eerie", "there", "10102"),  # three Es: one green, one yellow, one grey
])
def test_feedback(guess, answer, expected):
    assert feedback(guess, answer) == p(expected)


def test_all_green_is_242():
    assert feedback("crane", "crane") == 242


def test_to_pattern():
    assert to_pattern("20110") == 38
    assert to_pattern([2, 0, 1, 1, 0]) == 38
    assert to_pattern("00000") == 0
    assert to_pattern("22222") == 242
