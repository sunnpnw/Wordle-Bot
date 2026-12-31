"""
Screen: lets the user drag a box over the board and takes pictures of it.

How it works:
  1. Show a see-through window and wait for a drag   (select_region)
  2. Turn the drag into a box                        (box_from_drag)
  3. Take a picture of the box                       (grab)

Run: python -m vision.screen   (test: saves one picture in data/board.png)

AI use: This code was drafted by me and written by Claude (AI).
"""
import ctypes
import time
import tkinter as tk

from PIL import ImageGrab

# Turn the two corners into (left, top, right, bottom)
def box_from_drag(x1, y1, x2, y2):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    return x1, y1, x2, y2


# Let the user drag a box over the board, or return None if they cancel or the box is too small
def select_region():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        pass

    root = tk.Tk()
    root.attributes("-fullscreen", True)
    root.attributes("-alpha", 0.3)
    root.attributes("-topmost", True)
    canvas = tk.Canvas(root, cursor="cross", bg="grey", highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    canvas.create_text(
        root.winfo_screenwidth() // 2, 60,
        text="Drag a box over the Wordle board (Esc to cancel)",
        fill="white", font=("Segoe UI", 20),
    )
    drag = {}

    def press(event):
        drag["start"] = (event.x_root, event.y_root)
        drag["corner"] = (event.x, event.y)
        drag["rect"] = canvas.create_rectangle(event.x, event.y, event.x, event.y, outline="red", width=3)

    def move(event):
        x, y = drag["corner"]
        canvas.coords(drag["rect"], x, y, event.x, event.y)

    def release(event):
        x, y = drag["start"]
        left, top, right, bottom = box_from_drag(x, y, event.x_root, event.y_root)
        if right - left >= 10 and bottom - top >= 10:
            drag["box"] = (left, top, right, bottom)
        root.destroy()

    canvas.bind("<ButtonPress-1>", press)
    canvas.bind("<B1-Motion>", move)
    canvas.bind("<ButtonRelease-1>", release)
    root.bind("<Escape>", lambda event: root.destroy())
    root.mainloop()
    return drag.get("box")


# Take a picture of the box on the screen
def grab(box):
    return ImageGrab.grab(bbox=box, all_screens=True)


if __name__ == "__main__":
    box = select_region()
    if box is None:
        print("No box selected.")
    else:
        time.sleep(0.5)
        grab(box).save("data/board.png")
        print("Box:", box, "-> saved data/board.png")
