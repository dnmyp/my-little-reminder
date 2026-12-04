import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
import json, os, sys

BASE = os.path.dirname(os.path.abspath(
    sys.executable if getattr(sys, "frozen", False) else __file__
))
DATA = os.path.join(BASE, "my_little_tasks.json")

BG = "#EAF6FF"
WHITE = "#FFFFFF"
BLUE = "#8CC8EC"
DARK = "#426A85"

tasks = []
last_popup = {}

def save():
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

def load():
    global tasks
    try:
        with open(DATA, "r", encoding="utf-8") as f:
            tasks = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        tasks = []

def add_task():
    name = name_entry.get().strip()
    date = date_entry.get().strip()
    time = time_entry.get().strip()

    if not name:
        messagebox.showwarning("Oops ♡", "Isi nama tugas dulu!")
        return

    try:
        due = datetime.strptime(date + " " + time, "%Y-%m-%d %H:%M")
    except ValueError:
        messagebox.showwarning(
            "Format salah", "Tanggal: YYYY-MM-DD\nJam: HH:MM"
        )
        return

    tasks.append({
        "name": name,
        "due": due.strftime("%Y-%m-%d %H:%M"),
        "done": False
    })
    save()
    name_entry.delete(0, tk.END)
    refresh()

def finish(index):
    tasks[index]["done"] = True
    save()
    refresh()

def delete(index):
    if messagebox.askyesno("Hapus tugas?", "Yakin ingin menghapus?"):
        tasks.pop(index)
        save()
        refresh()

def refresh():
    for w in task_frame.winfo_children():
        w.destroy()

    for i, task in enumerate(tasks):
        row = tk.Frame(task_frame, bg=WHITE, padx=8, pady=8)
        row.pack(fill="x", pady=4)

        status = "✓" if task["done"] else "○"
        color = "#77A995" if task["done"] else DARK

        tk.Label(
            row, text=status, bg=WHITE, fg=color,
            font=("Segoe UI", 13, "bold")
        ).pack(side="left", padx=5)

        tk.Label(
            row,
            text=task["due"] + "  |  " + task["name"],
            bg=WHITE, fg=color,
            font=("Segoe UI", 10),
            wraplength=260, justify="left"
        ).pack(side="left", fill="x", expand=True)

        if not task["done"]:
            tk.Button(
                row, text="Selesai ♡",
                bg="#D7F1E5", fg=DARK,
                relief="flat",
                command=lambda n=i: finish(n)
            ).pack(side="right", padx=3)

        tk.Button(
            row, text="×", bg="#FCE5EF",
            fg="#A45C7A", relief="flat",
            command=lambda n=i: delete(n)
        ).pack(side="right", padx=3)

def popup(task):
    win = tk.Toplevel(root)
    win.title("Little Reminder ♡")
    win.geometry("350x200")
    win.configure(bg=BG)
    win.attributes("-topmost", True)
    win.resizable(False, False)

    tk.Label(
        win, text="☁ LITTLE REMINDER ♡",
        bg=BG, fg=DARK,
        font=("Segoe UI", 16, "bold")
    ).pack(pady=(18, 10))

    tk.Label(
        win, text="Waktunya menyelesaikan tugas:",
        bg=BG, fg=DARK
    ).pack()

    tk.Label(
        win, text=task["name"],
        bg=BG, fg="#397CA5",
        font=("Segoe UI", 13, "bold"),
        wraplength=310
    ).pack(pady=12)

    def done():
        task["done"] = True
        save()
        refresh()
        win.destroy()

    tk.Button(
        win, text="Sudah selesai ♡",
        bg=BLUE, fg="white",
        relief="flat", padx=15, pady=8,
        command=done
    ).pack()

    win.lift()

def check_reminders():
    now = datetime.now()

    for task in tasks:
        if task["done"]:
            continue

        try:
            due = datetime.strptime(task["due"], "%Y-%m-%d %H:%M")
        except ValueError:
            continue

        if now >= due:
            key = task["due"] + task["name"]
            previous = last_popup.get(key)

            if previous is None or now - previous >= timedelta(minutes=5):
                last_popup[key] = now
                popup(task)

    root.after(10000, check_reminders)

root = tk.Tk()
root.title("My Little Reminder ♡")
root.geometry("530x650")
root.minsize(450, 450)
root.configure(bg=BG)

tk.Label(
    root, text="☁ My Little Reminder ♡",
    bg=BG, fg=DARK,
    font=("Segoe UI", 23, "bold")
).pack(pady=(20, 3))

tk.Label(
    root, text="Your little productivity buddy 🌷",
    bg=BG, fg="#759BB5"
).pack(pady=(0, 15))

form = tk.Frame(root, bg=WHITE, padx=15, pady=15)
form.pack(fill="x", padx=20)

tk.Label(form, text="Nama pekerjaan", bg=WHITE, fg=DARK).pack(anchor="w")
name_entry = tk.Entry(form, font=("Segoe UI", 11), bg=BG, relief="flat")
name_entry.pack(fill="x", ipady=7, pady=5)

tk.Label(form, text="Tanggal (YYYY-MM-DD)", bg=WHITE, fg=DARK).pack(anchor="w")
date_entry = tk.Entry(form, font=("Segoe UI", 11), bg=BG, relief="flat")
date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
date_entry.pack(fill="x", ipady=7, pady=5)

tk.Label(form, text="Jam (HH:MM)", bg=WHITE, fg=DARK).pack(anchor="w")
time_entry = tk.Entry(form, font=("Segoe UI", 11), bg=BG, relief="flat")
time_entry.insert(0, "07:30")
time_entry.pack(fill="x", ipady=7, pady=5)

tk.Button(
    form, text="+ Tambahkan tugas ♡",
    bg=BLUE, fg="white",
    font=("Segoe UI", 11, "bold"),
    relief="flat", pady=9,
    command=add_task
).pack(fill="x", pady=(10, 0))

tk.Label(
    root, text="♡ MY DAILY TASKS ♡",
    bg=BG, fg=DARK,
    font=("Segoe UI", 14, "bold")
).pack(pady=15)

container = tk.Frame(root, bg=BG)
container.pack(fill="both", expand=True, padx=15, pady=(0, 10))

canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
scroll = tk.Scrollbar(container, command=canvas.yview)
task_frame = tk.Frame(canvas, bg=BG)

task_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=task_frame, anchor="nw", width=470)
canvas.configure(yscrollcommand=scroll.set)

canvas.pack(side="left", fill="both", expand=True)
scroll.pack(side="right", fill="y")

tk.Label(
    root, text="Made with love ♡",
    bg=BG, fg="#83A9C2"
).pack(pady=8)

load()
refresh()
root.after(1000, check_reminders)
root.mainloop()
