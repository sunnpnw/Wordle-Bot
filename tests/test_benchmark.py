"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
import benchmark
from solver.matrix import build_matrix

ANSWERS = ["aback", "cater", "crane", "plant", "react", "slate", "stale", "trace"]
GUESSES = sorted(ANSWERS + ["aahed", "cloth", "pious"])
TABLE = build_matrix(GUESSES, ANSWERS)
ALL = list(range(len(ANSWERS)))

AKER = ["baker", "faker", "maker", "taker", "waker"]
AKER_TABLE = build_matrix(AKER, AKER)


def flat(text):
    return " ".join(text.split())


def test_best_guess_is_the_top_ranked_word():
    g = benchmark.best_guess(ALL, GUESSES, ANSWERS, TABLE, {})
    assert GUESSES[g] == "stale"


def test_best_guess_with_one_answer_left_is_that_answer():
    memo = {}
    g = benchmark.best_guess([ANSWERS.index("react")], GUESSES, ANSWERS, TABLE, memo)
    assert GUESSES[g] == "react"
    assert memo == {}


def test_best_guess_remembers_each_ranking():
    memo = {}
    benchmark.best_guess(ALL, GUESSES, ANSWERS, TABLE, memo)
    benchmark.best_guess(ALL, GUESSES, ANSWERS, TABLE, memo)
    assert len(memo) == 1


def test_play_wins_in_1_when_the_first_guess_is_the_answer():
    assert benchmark.play(ANSWERS.index("stale"), GUESSES, ANSWERS, TABLE, {}) == 1


def test_play_takes_2_when_the_first_guess_leaves_one_answer():
    assert benchmark.play(ANSWERS.index("crane"), GUESSES, ANSWERS, TABLE, {}) == 2


def test_play_keeps_narrowing_row_after_row():
    assert benchmark.play(AKER.index("baker"), AKER, AKER, AKER_TABLE, {}) == 5


def test_run_all_plays_every_answer():
    assert benchmark.run_all(GUESSES, ANSWERS, TABLE) == [2, 2, 2, 2, 2, 2, 1, 2]
    assert benchmark.run_all(AKER, AKER, AKER_TABLE) == [5, 4, 3, 2, 1]


def test_print_report(capsys):
    benchmark.print_report([1, 2, 2, 3, 7], ["aaaaa", "bbbbb", "ccccc", "ddddd", "eeeee"], 12.3)
    out = flat(capsys.readouterr().out)
    assert "Played 5 games in 12 seconds" in out
    assert "Average: 3.0000 guesses" in out
    assert "2: 2 " + "#" * 20 + " 3: 1 " in out
    assert "Lost (more than 6): 1 eeeee" in out
