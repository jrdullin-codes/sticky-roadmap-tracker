"""Sticky AI Roadmap: tick off lessons and watch your progress."""
import json
import tkinter as tk
from pathlib import Path

try:  # sharp text on Windows
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except (ImportError, AttributeError, OSError):
    pass

FILE = Path(__file__).with_name("roadmap.json")
BG, CARD, TEXT, GREY = "#151618", "#1f2023", "#ffffff", "#8b8d91"
BLUE, GREEN, FONT = "#2f7de0", "#27b347", "Segoe UI"

ROADMAP = {
    "1. AI Basics": ["What is AI?", "Machine learning", "Generative AI", "Why AI makes mistakes"],
    "2. Prompting": ["Give a clear task", "Add context and examples", "Ask for a format",
                     "Improve with follow-ups"],
    "3. Checking and Safety": ["Verify facts and sources", "Protect private data",
                               "Honest use in school", "Spot bias"],
    "4. Build with Python": ["Sets and dictionaries", "Functions and files", "Learn what an API is",
                             "Build a small AI project"],
    "5. Automation": ["What is an AI agent?", "Explore Antigravity", "Automate one small task",
                      "Review results safely"],
}


def load():
    if FILE.exists():
        return set(json.loads(FILE.read_text(encoding="utf-8")))
    return set()


def save():
    FILE.write_text(json.dumps(sorted(done), indent=2), encoding="utf-8")


def px(number):
    return int(number * scale)


def text(x, y, words, size=10, color=TEXT, anchor="w", bold=False, tag=""):
    canvas.create_text(px(x), px(y), text=words, anchor=anchor, fill=color, tags=tag,
                       font=(FONT, size, "bold" if bold else "normal"))


def box(x1, y1, x2, y2, color, tag=""):
    canvas.create_rectangle(px(x1), px(y1), px(x2), px(y2), fill=color, outline="", tags=tag)


def on_click(tag, action):
    canvas.tag_bind(tag, "<Button-1>", lambda e: window.after_idle(action))


def draw(event=None):
    canvas.delete("all")
    width = canvas.winfo_width() / scale
    total = sum(len(steps) for steps in ROADMAP.values())
    finished = sum(step in done for steps in ROADMAP.values() for step in steps)

    text(14, 20, "AI Roadmap", 12, bold=True)
    text(width - 14, 20, ("☑" if on_top else "☐") + " Pin on top", anchor="e", tag="pin")
    on_click("pin", toggle_top)
    box(12, 40, width - 12, 50, CARD)
    if finished:
        box(12, 40, 12 + (width - 24) * finished / total, 50, BLUE)
    text(width / 2, 66, f"{finished} of {total} done ({finished * 100 // total}%)", 9, GREY, "center")

    y = 98
    for number, (stage, steps) in enumerate(ROADMAP.items()):
        count = sum(step in done for step in steps)
        tag = f"stage{number}"
        box(10, y - 16, width - 10, y + 16, CARD, tag)
        arrow = "▼  " if stage in opened else "▶  "
        text(18, y, arrow + stage, bold=True, tag=tag)
        text(width - 20, y, f"{count}/{len(steps)}", color=GREEN if count == len(steps) else GREY,
             anchor="e", tag=tag)
        on_click(tag, lambda s=stage: toggle_stage(s))
        y += 36

        if stage in opened:
            for index, step in enumerate(steps):
                tag = f"step{number}_{index}"
                checked = step in done
                box(14, y - 13, width - 14, y + 13, BG, tag)
                text(30, y, "☑" if checked else "☐", 12, GREEN if checked else GREY, tag=tag)
                text(54, y, step, color=GREY if checked else TEXT, tag=tag)
                on_click(tag, lambda s=step: toggle_step(s))
                y += 28
            y += 8

    canvas.config(scrollregion=(0, 0, canvas.winfo_width(), max(px(y), canvas.winfo_height())))


def toggle_stage(stage):
    opened.symmetric_difference_update({stage})
    draw()


def toggle_step(step):
    done.symmetric_difference_update({step})
    save()
    draw()


def toggle_top():
    global on_top
    on_top = not on_top
    window.attributes("-topmost", on_top)
    draw()


window = tk.Tk()
window.title("AI Roadmap")
scale = window.winfo_fpixels("1i") / 96
window.geometry(f"{px(350)}x{px(360)}")
window.minsize(px(320), px(290))
done, opened, on_top = load(), set(), False
canvas = tk.Canvas(window, bg=BG, highlightthickness=0)
canvas.pack(fill="both", expand=True)
canvas.bind("<Configure>", draw)
canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-e.delta // 120, "units"))
window.mainloop()