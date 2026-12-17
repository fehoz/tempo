#!/usr/bin/env python3
"""tempo - a pomodoro timer with work/break cycles."""
import json
import os
import sys
import tkinter as tk
from tkinter import messagebox

NAME = "tempo"


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


STATE_FILE = lambda: os.path.join(config_dir(), "state.json")
DEFAULTS = {"work": 25, "short": 5, "long": 15, "every": 4, "sessions": 0, "day": ""}


def today():
    import datetime
    return datetime.date.today().isoformat()


def load_state():
    state = dict(DEFAULTS)
    try:
        with open(STATE_FILE(), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        for k in DEFAULTS:
            if k in data:
                state[k] = data[k]
    except (OSError, ValueError):
        pass
    if state["day"] != today():  # session count restarts each day
        state["sessions"] = 0
        state["day"] = today()
    return state


def save_state(state):
    try:
        with open(STATE_FILE(), "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2)
    except OSError:
        pass


def clamp_int(text, lo, hi, fallback):
    try:
        value = int(float(str(text).strip()))
    except ValueError:
        return fallback
    return max(lo, min(hi, value))


class Tempo:
    COLORS = {"work": "#c0392b", "short": "#27ae60", "long": "#2980b9"}
    LABELS = {"work": "Focus", "short": "Short break", "long": "Long break"}

    def __init__(self, root):
        self.root = root
        self.state = load_state()
        self.mode = "work"
        self.running = False
        self.job = None
        self.remaining = self.state["work"] * 60
        root.title("tempo")
        root.minsize(340, 380)
        root.protocol("WM_DELETE_WINDOW", self.quit)

        self.mode_var = tk.StringVar()
        self.time_var = tk.StringVar()
        self.count_var = tk.StringVar()
        tk.Label(root, textvariable=self.mode_var, font=("Helvetica", 16, "bold")).pack(pady=(14, 0))
        self.time_lbl = tk.Label(root, textvariable=self.time_var, font=("Courier", 54, "bold"))
        self.time_lbl.pack(pady=4)
        tk.Label(root, textvariable=self.count_var).pack()

        bar = tk.Frame(root)
        bar.pack(pady=10)
        self.start_btn = tk.Button(bar, text="Start (Space)", width=13, command=self.toggle)
        self.start_btn.grid(row=0, column=0, padx=3)
        tk.Button(bar, text="Reset (R)", width=9, command=self.reset).grid(row=0, column=1, padx=3)
        tk.Button(bar, text="Skip (S)", width=9, command=self.skip).grid(row=0, column=2, padx=3)

        box = tk.LabelFrame(root, text="Lengths (minutes)")
        box.pack(padx=14, pady=8, fill="x")
        self.vars = {}
        for i, (key, label) in enumerate([("work", "Focus"), ("short", "Short break"),
                                          ("long", "Long break"), ("every", "Long break every")]):
            tk.Label(box, text=label).grid(row=i, column=0, sticky="w", padx=6, pady=2)
            var = tk.StringVar(value=str(self.state[key]))
            sp = tk.Spinbox(box, from_=1, to=180 if key != "every" else 12, width=5,
                            textvariable=var, command=self.apply_settings)
            sp.grid(row=i, column=1, padx=6)
            sp.bind("<FocusOut>", lambda e: self.apply_settings())
            sp.bind("<Return>", lambda e: self.apply_settings())
            self.vars[key] = var
        tk.Button(root, text="Zero today's count (Ctrl+0)", command=self.zero_count).pack(pady=4)

        root.bind("<space>", lambda e: self.toggle() if e.widget.winfo_class() != "Spinbox" else None)
        root.bind("<Key-r>", lambda e: self.reset() if e.widget.winfo_class() != "Spinbox" else None)
        root.bind("<Key-s>", lambda e: self.skip() if e.widget.winfo_class() != "Spinbox" else None)
        root.bind("<Control-Key-0>", lambda e: self.zero_count())
        root.bind("<Control-q>", lambda e: self.quit())
        self.refresh()

    def apply_settings(self):
        s = self.state
        s["work"] = clamp_int(self.vars["work"].get(), 1, 180, s["work"])
        s["short"] = clamp_int(self.vars["short"].get(), 1, 180, s["short"])
        s["long"] = clamp_int(self.vars["long"].get(), 1, 180, s["long"])
        s["every"] = clamp_int(self.vars["every"].get(), 1, 12, s["every"])
        for key in ("work", "short", "long", "every"):
            self.vars[key].set(str(s[key]))
        if not self.running:
            self.remaining = s[self.mode] * 60
        save_state(s)
        self.refresh()

    def refresh(self):
        m, s = divmod(max(0, self.remaining), 60)
        self.time_var.set("%02d:%02d" % (m, s))
        self.mode_var.set(self.LABELS[self.mode])
        self.time_lbl.config(fg=self.COLORS[self.mode])
        self.count_var.set("Focus sessions today: %d" % self.state["sessions"])
        self.start_btn.config(text="Pause (Space)" if self.running else "Start (Space)")
        self.root.title("%s %s - tempo" % (self.time_var.get(), self.LABELS[self.mode]))

    def toggle(self):
        self.running = not self.running
        if self.running:
            self.tick()
        elif self.job:
            self.root.after_cancel(self.job)
            self.job = None
        self.refresh()

    def tick(self):
        if not self.running:
            return
        if self.remaining <= 0:
            self.finish()
            return
        self.remaining -= 1
        self.refresh()
        self.job = self.root.after(1000, self.tick)

    def finish(self):
        self.root.bell()
        if self.mode == "work":
            self.state["sessions"] += 1
            self.state["day"] = today()
            save_state(self.state)
            long_due = self.state["sessions"] % self.state["every"] == 0
            self.set_mode("long" if long_due else "short")
        else:
            self.set_mode("work")

    def set_mode(self, mode):
        self.mode = mode
        self.remaining = self.state[mode] * 60
        self.running = False
        self.job = None
        self.refresh()
        self.toggle()  # roll straight into the next phase

    def skip(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        self.running = False
        if self.mode == "work":
            self.set_mode("short")
        else:
            self.set_mode("work")

    def reset(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        self.running = False
        self.remaining = self.state[self.mode] * 60
        self.refresh()

    def zero_count(self):
        if messagebox.askyesno("tempo", "Reset today's session count to zero?"):
            self.state["sessions"] = 0
            save_state(self.state)
            self.refresh()

    def quit(self):
        save_state(self.state)
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Tempo(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
