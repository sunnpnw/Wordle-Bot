"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
from vision.screen import box_from_drag, grab


def test_drag_down_and_right():
    assert box_from_drag(100, 200, 400, 600) == (100, 200, 400, 600)


def test_drag_up_and_left():
    assert box_from_drag(400, 600, 100, 200) == (100, 200, 400, 600)


def test_drag_down_and_left():
    assert box_from_drag(400, 200, 100, 600) == (100, 200, 400, 600)


def test_drag_up_and_right():
    assert box_from_drag(100, 600, 400, 200) == (100, 200, 400, 600)


def test_grab_returns_a_picture_the_size_of_the_box():
    assert grab((0, 0, 50, 40)).size == (50, 40)
