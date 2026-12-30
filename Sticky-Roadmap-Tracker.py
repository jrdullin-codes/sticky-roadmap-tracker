"""Sticky Roadmap Tracker: several editable roadmaps with progress bars."""
import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog

try:  # sharp text on Windows
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except (ImportError, AttributeError, OSError):
    pass

FILE = Path(__file__).with_name("roadmaps.json")
OLD_FILE = Path(__file__).with_name("roadmap.json")  # your ticks from the old version
BG, CARD, TEXT, GREY = "#151618", "#1f2023", "#ffffff", "#8b8d91"
BLUE, GREEN, RED, FONT = "#2f7de0", "#27b347", "#e0282f", "Segoe UI"

AI = {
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
AUTOMATE = {
    "1. Automation Basics": ["Trigger, action and rule", "Pick a repeated task",
                             "Write down the steps", "Decide what a human checks"],
    "2. First Automation": ["Draft captions with AI", "Edit in your own voice", "Test on sample data"],
    "3. Antigravity": ["Make a practice folder", "Turn on strict mode", "Check the agent's plan",
                       "Build a one-page website"],
    "4. Review and Safety": ["Check changed files", "Protect private data", "Back up first",
                             "Fix and test again"],
}


def build(name, stages, done=()):
    return {"name": name, "stages": [
        {"name": s, "steps": [{"name": t, "done": t in done} for t in steps]}
        for s, steps in stages.items()]}


def load():
    if FILE.exists():
        return json.loads(FILE.read_text(encoding="utf-8"))
    done = json.loads(OLD_FILE.read_text(encoding="utf-8")) if OLD_FILE.exists() else []
    return {"current": 1, "roadmaps": [build("AI Roadmap", AI, done),
                                       build("Learning to Automate AI Roadmap", AUTOMATE)]}


def save():
    temp = FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(FILE)


def px(number):
    return int(number * scale)


def text(x, y, words, action=None, size=10, color=TEXT, anchor="w", bold=False, width=0):
    item = canvas.create_text(px(x), px(y), text=words, anchor=anchor, fill=color, width=px(width),
                              font=(FONT, size, "bold" if bold else "normal"))
    click(item, action)
    return item


def box(x1, y1, x2, y2, color, action=None):
    item = canvas.create_rectangle(px(x1), px(y1), px(x2), px(y2), fill=color, outline="")
    click(item, action)


def click(item, action):
    if action:
        canvas.tag_bind(item, "<Button-1>", lambda e: window.after_idle(action))


def draw(event=None):
    canvas.delete("all")
    width = canvas.winfo_width() / scale
    roadmap = data["roadmaps"][data["current"]]
    steps = [t for s in roadmap["stages"] for t in s["steps"]]
    finished = sum(t["done"] for t in steps)

    text(14, 18, "✓ Finish editing" if editing else "✎ Edit", toggle_edit)
    text(width - 14, 18, ("☑" if on_top else "☐") + " Pin on top", toggle_top, anchor="e")
    text(18, 52, "◀", lambda: switch(-1), 12)
    text(width - 18, 52, "▶", lambda: switch(1), 12, anchor="e")
    box(36, 36, width - 36, 68, BG, choose_roadmap)
    text(width / 2, 52, roadmap["name"] + "  ▾", choose_roadmap, 11,
         anchor="center", bold=True, width=width - 80)

    box(12, 80, width - 12, 90, CARD)
    if finished:
        box(12, 80, 12 + (width - 24) * finished / len(steps), 90, BLUE)
    percent = finished * 100 // len(steps) if steps else 0
    text(width / 2, 106, f"{finished} of {len(steps)} done ({percent}%)", size=9,
         color=GREY, anchor="center")

    y = 138
    for stage in roadmap["stages"]:
        toggle = lambda s=stage: toggle_stage(s)
        count = sum(t["done"] for t in stage["steps"])
        box(10, y - 16, width - 10, y + 16, CARD, toggle)
        arrow = "▼  " if id(stage) in opened else "▶  "
        text(18, y, arrow + stage["name"], toggle, bold=True, width=width - 100)
        if editing:
            text(width - 44, y, "✎", lambda s=stage: rename(s), anchor="e")
            text(width - 20, y, "✕", lambda s=stage: delete(roadmap["stages"], s),
                 color=RED, anchor="e")
        else:
            done_all = stage["steps"] and count == len(stage["steps"])
            text(width - 20, y, f"{count}/{len(stage['steps'])}",
                 color=GREEN if done_all else GREY, anchor="e")
        y += 36

        if id(stage) not in opened:
            continue
        for step in stage["steps"]:
            tick = lambda t=step: toggle_step(t)
            text(28, y, "☑" if step["done"] else "☐", tick, 12, GREEN if step["done"] else GREY)
            text(52, y, step["name"], tick, color=GREY if step["done"] else TEXT, width=width - 110)
            if editing:
                text(width - 44, y, "✎", lambda t=step: rename(t), anchor="e")
                text(width - 20, y, "✕", lambda s=stage, t=step: delete(s["steps"], t),
                     color=RED, anchor="e")
            y += 30
        if editing:
            text(52, y, "+ Add step", lambda s=stage: add_step(s), color=BLUE)
            y += 30
        y += 6

    if editing:
        text(18, y + 4, "+ Add stage", lambda: add_stage(roadmap), color=BLUE)
        text(18, y + 32, "+ New roadmap", add_roadmap, color=BLUE)
        text(18, y + 60, "✎ Rename this roadmap", lambda: rename(roadmap))
        text(18, y + 88, "✕ Delete this roadmap", delete_roadmap, color=RED)
        y += 108
    canvas.config(scrollregion=(0, 0, canvas.winfo_width(), max(px(y), canvas.winfo_height())))


def choose_roadmap():
    menu = tk.Menu(window, tearoff=False)
    for index, roadmap in enumerate(data["roadmaps"]):
        steps = [t for s in roadmap["stages"] for t in s["steps"]]
        finished = sum(t["done"] for t in steps)
        percent = finished * 100 // len(steps) if steps else 0
        mark = "✓  " if index == data["current"] else "     "
        menu.add_command(label=f"{mark}{roadmap['name']}  ({percent}%)",
                         command=lambda i=index: show_roadmap(i))
    menu.tk_popup(window.winfo_pointerx(), window.winfo_pointery())


def show_roadmap(index):
    data["current"] = index
    canvas.yview_moveto(0)
    changed()


def ask(prompt, start=""):
    answer = simpledialog.askstring("Roadmap", prompt, initialvalue=start, parent=window)
    return answer.strip() if answer else ""


def changed():
    save()
    draw()


def rename(item):
    name = ask("New name:", item["name"])
    if name:
        item["name"] = name
        changed()


def delete(items, item):
    if messagebox.askyesno("Delete", f"Delete '{item['name']}'?", parent=window):
        items.remove(item)
        changed()


def add_step(stage):
    name = ask("Step name:")
    if name:
        stage["steps"].append({"name": name, "done": False})
        changed()


def add_stage(roadmap):
    name = ask("Stage name:")
    if name:
        stage = {"name": name, "steps": []}
        roadmap["stages"].append(stage)
        opened.add(id(stage))
        changed()


def add_roadmap():
    name = ask("Roadmap name:")
    if name:
        data["roadmaps"].append({"name": name, "stages": []})
        show_roadmap(len(data["roadmaps"]) - 1)


def delete_roadmap():
    if len(data["roadmaps"]) == 1:
        messagebox.showinfo("Roadmap", "Keep at least one roadmap.", parent=window)
        return
    name = data["roadmaps"][data["current"]]["name"]
    if messagebox.askyesno("Delete", f"Delete the whole '{name}'?", parent=window):
        del data["roadmaps"][data["current"]]
        show_roadmap(0)


def switch(move):
    show_roadmap((data["current"] + move) % len(data["roadmaps"]))


def toggle_stage(stage):
    opened.symmetric_difference_update({id(stage)})
    draw()


def toggle_step(step):
    step["done"] = not step["done"]
    changed()


def toggle_edit():
    global editing
    editing = not editing
    draw()


def toggle_top():
    global on_top
    on_top = not on_top
    window.attributes("-topmost", on_top)
    draw()


window = tk.Tk()
window.title("Roadmap Tracker")
scale = window.winfo_fpixels("1i") / 96
window.geometry(f"{px(350)}x{px(420)}")
window.minsize(px(320), px(290))
data = load()
save()
opened, editing, on_top = set(), False, False
canvas = tk.Canvas(window, bg=BG, highlightthickness=0)
canvas.pack(fill="both", expand=True)
canvas.bind("<Configure>", draw)
canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-e.delta // 120, "units"))
window.mainloop()