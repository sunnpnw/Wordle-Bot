"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
import pytest

from solver.matrix import build_matrix
from solver.ranker import expected_bits, filter_candidates, rank_guesses

GUESSES = ["aahed", "crane", "slate", "pious", "cloth"]
ANSWERS = ["aback", "crane", "react", "trace", "slate", "stale", "plant", "cater"]
TABLE = build_matrix(GUESSES, ANSWERS)
ALL = list(range(len(ANSWERS)))
AAHED, CRANE, SLATE, PIOUS, CLOTH = range(5)


def words(candidates):
    return [ANSWERS[a] for a in candidates]


def test_crane_103_leaves_only_react():
    assert words(filter_candidates(ALL, CRANE, 103, TABLE)) == ["react"]


def test_aahed_28_leaves_five():
    left = filter_candidates(ALL, AAHED, 28, TABLE)
    assert words(left) == ["crane", "react", "trace", "slate", "stale"]


def test_rows_narrow_it_down_one_after_another():
    left = filter_candidates(ALL, AAHED, 28, TABLE)
    left = filter_candidates(left, CLOTH, 28, TABLE)
    assert words(left) == ["react", "trace"]
    left = filter_candidates(left, CRANE, 187, TABLE)
    assert words(left) == ["trace"]


def test_only_keeps_answers_that_were_still_possible():
    assert words(filter_candidates([1, 2], PIOUS, 0, TABLE)) == ["crane", "react"]


def test_nothing_fits():
    assert filter_candidates(ALL, CRANE, 0, TABLE) == []


def test_slate_splits_all_8_apart_so_3_bits():
    assert expected_bits(SLATE, ALL, TABLE) == pytest.approx(3.0)


def test_aahed_lumps_5_together():
    assert expected_bits(AAHED, ALL, TABLE) == pytest.approx(1.5488, abs=0.0001)


def test_pious():
    assert expected_bits(PIOUS, ALL, TABLE) == pytest.approx(1.2988, abs=0.0001)


def test_same_pattern_for_every_answer_is_0_bits():
    assert expected_bits(AAHED, [1, 2, 3, 4, 5], TABLE) == pytest.approx(0.0)


def test_one_answer_left_is_0_bits():
    assert expected_bits(SLATE, [2], TABLE) == pytest.approx(0.0)


def test_0_bits_prints_without_a_minus_sign():
    assert f"{expected_bits(AAHED, [1, 2, 3, 4, 5], TABLE):.4f}" == "0.0000"
    assert f"{expected_bits(SLATE, [2], TABLE):.4f}" == "0.0000"


def test_rank_puts_the_best_guess_first():
    ranked = rank_guesses(ALL, GUESSES, ANSWERS, TABLE)
    assert ranked[0][-1] == "slate"
    assert ranked[0][0] == pytest.approx(3.0)


def test_rank_gives_only_the_top_n_best_first():
    ranked = rank_guesses(ALL, GUESSES, ANSWERS, TABLE, n=3)
    assert [r[-1] for r in ranked] == ["slate", "crane", "cloth"]


def test_rank_breaks_ties_toward_guesses_that_could_win():
    guesses = ["slate", "react", "cloth"]
    answers = ["react", "trace"]
    table = build_matrix(guesses, answers)
    ranked = rank_guesses([0, 1], guesses, answers, table)
    assert [r[-1] for r in ranked] == ["react", "slate", "cloth"]
