
import tkinter as tk
from tkinter import messagebox
from datetime import datetime, date, timedelta
from pathlib import Path
import json
import sys
import uuid

# =========================
# MY LITTLE REMINDER
# =========================

APP_NAME = "My Little Reminder"
CHECK_INTERVAL = 10       # cek tugas setiap 10 detik
REPEAT_MINUTES = 5        # ulangi popup setiap 5 menit

PASTELS = [
    {"bg": "#FCE4EC", "accent": "#E78BA8", "title": "#9C526C"},
    {"bg": "#EDE7F6", "accent": "#A58AC7", "title": "#70558F"},
    {"bg": "#E3F2FD", "accent": "#80B6DC", "title": "#47799E"},
    {"bg": "#E8F5E9", "accent": "#8DBD96", "title": "#527D5A"},
    {"bg": "#FFF3E0", "accent": "#E8B36F", "title": "#966C38"},
]

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

DATA_FILE = APP_DIR / "my_little_tasks.json"


def today_string():
    return date.today().isoformat()


def load_tasks():
    if not DATA_FILE.exists():
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            raw = json.load(file)
    except Exception:
        messagebox.showwarning(
            "Oops!",
            "File data tugas tidak bisa dibaca. Data lama tidak akan diubah."
        )
        return []

    if not isinstance(raw, list):
        return []

    tasks = []
    changed = False

    for old in raw:
        if not isinstance(old, dict):
            continue

        task = dict(old)

        # Migrasi format lama
        if "id" not in task:
            task["id"] = str(uuid.uuid4())
            changed = True

        if "type" not in task:
            task["type"] = "once"
            changed = True

        if "time" not in task:
            old_due = str(task.get("due", ""))
            try:
                parsed = datetime.fromisoformat(old_due)
                task["time"] = parsed.strftime("%H:%M")
                task["date"] = parsed.strftime("%Y-%m-%d")
            except ValueError:
                task["time"] = "09:00"
                task["date"] = today_string()
            changed = True

        if task["type"] == "once":
            if "date" not in task:
                task["date"] = today_string()
                changed = True
            if "done" not in task:
                task["done"] = False
                changed = True
        else:
            task["type"] = "daily"
            if "completed_on" not in task:
                task["completed_on"] = ""
                changed = True

        tasks.append(task)

    # Tugas sekali pakai yang tanggalnya sudah lewat tidak ditampilkan lagi.
    before = len(tasks)
    tasks = [
        task for task in tasks
        if task.get("type") != "once"
        or task.get("date", today_string()) >= today_string()
    ]
    if len(tasks) != before:
        changed = True

    if changed:
        save_tasks(tasks)

    return tasks


def save_tasks(tasks):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=2, ensure_ascii=False)
    except Exception as error:
        messagebox.showerror(
            "Gagal menyimpan",
            f"Tugas belum berhasil disimpan.\n\n{error}"
        )


class LittleReminder:
    def __init__(self, root):
        self.root = root
        self.root.title("My Little Reminder ♡")
        self.root.geometry("520x620")
        self.root.minsize(460, 560)
        self.root.configure(bg="#FFF8FC")

        self.tasks = load_tasks()
        self.popup_times = {}
        self.open_popups = {}
        self.color_index = 0

        self.build_ui()
        self.refresh_list()
        self.check_reminders()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#FFF8FC")
        header.pack(fill="x", padx=24, pady=(22, 8))

        tk.Label(
            header,
            text="my little reminder ♡",
            font=("Segoe UI", 21, "bold"),
            fg="#B66D91",
            bg="#FFF8FC"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="little steps, lovely days ✿",
            font=("Segoe UI", 10),
            fg="#A58A9A",
            bg="#FFF8FC"
        ).pack(anchor="w", pady=(2, 0))

        form = tk.Frame(
            self.root,
            bg="#FFFFFF",
            highlightbackground="#F2DCE8",
            highlightthickness=1
        )
        form.pack(fill="x", padx=22, pady=12)

        tk.Label(
            form, text="Tambah tugas baru",
            font=("Segoe UI", 12, "bold"),
            fg="#98627D", bg="white"
        ).pack(anchor="w", padx=15, pady=(13, 8))

        self.name_entry = tk.Entry(
            form, font=("Segoe UI", 11),
            relief="flat", bg="#FFF7FB",
            fg="#604D59"
        )
        self.name_entry.pack(fill="x", padx=15, ipady=8)

        options = tk.Frame(form, bg="white")
        options.pack(fill="x", padx=15, pady=10)

        tk.Label(
            options, text="Jenis:",
            bg="white", fg="#806A78",
            font=("Segoe UI", 9)
        ).grid(row=0, column=0, sticky="w")

        self.type_var = tk.StringVar(value="daily")

        tk.Radiobutton(
            options, text="Daily Task ♡",
            variable=self.type_var, value="daily",
            bg="white", fg="#806A78",
            activebackground="white",
            font=("Segoe UI", 9),
            command=self.update_date_state
        ).grid(row=0, column=1, padx=5)

        tk.Radiobutton(
            options, text="One-Time Task ✿",
            variable=self.type_var, value="once",
            bg="white", fg="#806A78",
            activebackground="white",
            font=("Segoe UI", 9),
            command=self.update_date_state
        ).grid(row=0, column=2, padx=5)

        tk.Label(
            options, text="Jam (HH:MM):",
            bg="white", fg="#806A78",
            font=("Segoe UI", 9)
        ).grid(row=1, column=0, sticky="w", pady=(10, 0))

        self.time_entry = tk.Entry(
            options, width=9, font=("Segoe UI", 10),
            relief="flat", bg="#FFF7FB"
        )
        self.time_entry.insert(0, "09:00")
        self.time_entry.grid(row=1, column=1, sticky="w", pady=(10, 0))

        tk.Label(
            options, text="Tanggal:",
            bg="white", fg="#806A78",
            font=("Segoe UI", 9)
        ).grid(row=2, column=0, sticky="w", pady=(10, 0))

        self.date_entry = tk.Entry(
            options, width=13, font=("Segoe UI", 10),
            relief="flat", bg="#FFF7FB"
        )
        self.date_entry.insert(0, today_string())
        self.date_entry.grid(row=2, column=1, sticky="w", pady=(10, 0))

        tk.Label(
            options, text="(YYYY-MM-DD, untuk One-Time)",
            bg="white", fg="#B6A3AF",
            font=("Segoe UI", 8)
        ).grid(row=2, column=2, sticky="w", pady=(10, 0))

        self.add_button = tk.Button(
            form, text="＋ Tambahkan tugas",
            command=self.add_task,
            bg="#EBC5D8", fg="#70475D",
            activebackground="#DFAFC7",
            relief="flat", bd=0,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )
        self.add_button.pack(fill="x", padx=15, pady=(0, 15), ipady=7)

        self.update_date_state()

        list_header = tk.Frame(self.root, bg="#FFF8FC")
        list_header.pack(fill="x", padx=25, pady=(12, 5))

        tk.Label(
            list_header, text="My little tasks",
            font=("Segoe UI", 13, "bold"),
            fg="#98627D", bg="#FFF8FC"
        ).pack(side="left")

        tk.Button(
            list_header, text="Hapus yang dipilih",
            command=self.delete_selected,
            bg="#F8E5ED", fg="#98627D",
            relief="flat", bd=0,
            font=("Segoe UI", 8),
            cursor="hand2"
        ).pack(side="right")

        list_frame = tk.Frame(self.root, bg="#FFF8FC")
        list_frame.pack(fill="both", expand=True, padx=22, pady=(4, 8))

        self.task_list = tk.Listbox(
            list_frame,
            font=("Segoe UI", 10),
            bg="white", fg="#685563",
            selectbackground="#EBC5D8",
            selectforeground="#604354",
            relief="flat", bd=0,
            activestyle="none",
            highlightthickness=1,
            highlightbackground="#F2DCE8"
        )
        self.task_list.pack(fill="both", expand=True, ipady=8)

        tk.Label(
            self.root,
            text="♡ stay soft, stay on track ♡",
            font=("Segoe UI", 9),
            fg="#B99EAE", bg="#FFF8FC"
        ).pack(pady=(0, 12))

    def update_date_state(self):
        if self.type_var.get() == "daily":
            self.date_entry.configure(state="disabled")
        else:
            self.date_entry.configure(state="normal")

    def add_task(self):
        name = self.name_entry.get().strip()
        time_text = self.time_entry.get().strip()
        task_type = self.type_var.get()

        if not name:
            messagebox.showinfo("Oops!", "Isi nama tugasnya dulu ya ♡")
            return

        try:
            datetime.strptime(time_text, "%H:%M")
        except ValueError:
            messagebox.showinfo("Format jam", "Tulis jam dengan format HH:MM, contoh 08:30.")
            return

        task = {
            "id": str(uuid.uuid4()),
            "name": name,
            "time": time_text,
            "type": task_type
        }

        if task_type == "daily":
            task["completed_on"] = ""
        else:
            date_text = self.date_entry.get().strip()
            try:
                selected_date = datetime.strptime(date_text, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showinfo(
                    "Format tanggal",
                    "Tulis tanggal dengan format YYYY-MM-DD."
                )
                return

            if selected_date < date.today():
                messagebox.showinfo("Tanggal", "Pilih hari ini atau tanggal setelahnya ya.")
                return

            task["date"] = date_text
            task["done"] = False

        self.tasks.append(task)
        save_tasks(self.tasks)
        self.name_entry.delete(0, "end")
        self.refresh_list()

    def is_done(self, task):
        if task.get("type") == "daily":
            return task.get("completed_on") == today_string()
        return bool(task.get("done", False))

    def refresh_list(self):
        self.task_list.delete(0, "end")

        for task in self.tasks:
            done = self.is_done(task)
            mark = "☑" if done else "☐"
            kind = "Daily" if task.get("type") == "daily" else "One-Time"

            if task.get("type") == "daily":
                detail = f"Every day • {task.get('time', '09:00')}"
            else:
                detail = f"{task.get('date', '')} • {task.get('time', '09:00')}"

            status = "Done ♡" if done else "To do"
            line = f"{mark}  {task.get('name', 'Untitled')}   |   {kind}   |   {detail}   |   {status}"
            self.task_list.insert("end", line)

    def delete_selected(self):
        selection = self.task_list.curselection()
        if not selection:
            messagebox.showinfo("Pilih tugas", "Pilih tugas yang mau dihapus dulu ya.")
            return

        index = selection[0]
        task = self.tasks[index]

        if messagebox.askyesno("Hapus tugas", f"Hapus '{task.get('name', 'tugas ini')}'?"):
            self.tasks.remove(task)
            save_tasks(self.tasks)
            self.refresh_list()

            popup = self.open_popups.pop(task["id"], None)
            if popup and popup.winfo_exists():
                popup.destroy()

    def complete_task(self, task):
        if task.get("type") == "daily":
            task["completed_on"] = today_string()
        else:
            task["done"] = True

        save_tasks(self.tasks)
        self.refresh_list()

        popup = self.open_popups.pop(task["id"], None)
        if popup and popup.winfo_exists():
            popup.destroy()

    def task_due_datetime(self, task):
        try:
            task_time = datetime.strptime(task.get("time", "09:00"), "%H:%M").time()

            if task.get("type") == "daily":
                due_date = date.today()
            else:
                due_date = datetime.strptime(
                    task.get("date", today_string()), "%Y-%m-%d"
                ).date()

            return datetime.combine(due_date, task_time)
        except ValueError:
            return None

    def check_reminders(self):
        now = datetime.now()
        today = today_string()

        # Bersihkan tugas One-Time yang tanggalnya sudah lewat.
        old_count = len(self.tasks)
        self.tasks = [
            task for task in self.tasks
            if task.get("type") != "once"
            or task.get("date", today) >= today
        ]
        if len(self.tasks) != old_count:
            save_tasks(self.tasks)
            self.refresh_list()

        for task in self.tasks:
            if self.is_done(task):
                continue

            due = self.task_due_datetime(task)
            if due is None or now < due:
                continue

            key = f"{task['id']}_{today}"
            last_popup = self.popup_times.get(key)

            should_show = (
                last_popup is None
                or now - last_popup >= timedelta(minutes=REPEAT_MINUTES)
            )

            if should_show and task["id"] not in self.open_popups:
                self.popup_times[key] = now
                self.show_cute_popup(task)

        self.root.after(CHECK_INTERVAL * 1000, self.check_reminders)

    def rounded_card(self, canvas, x1, y1, x2, y2, radius, color):
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1
        ]
        return canvas.create_polygon(
            points, smooth=True, splinesteps=24,
            fill=color, outline=color
        )

    def show_cute_popup(self, task):
        index = self.color_index % len(PASTELS)
        self.color_index += 1
        colors = PASTELS[index]

        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)

        width, height = 330, 205
        screen_w = popup.winfo_screenwidth()
        screen_h = popup.winfo_screenheight()
        offset = (self.color_index - 1) % 4

        x = screen_w - width - 28
        y = screen_h - height - 65 - (offset * 22)
        popup.geometry(f"{width}x{height}+{x}+{y}")

        # Transparansi sudut untuk Windows.
        transparent = "#FF00FF"
        try:
            popup.configure(bg=transparent)
            popup.wm_attributes("-transparentcolor", transparent)
        except tk.TclError:
            popup.configure(bg=colors["bg"])

        canvas = tk.Canvas(
            popup, width=width, height=height,
            bg=transparent, highlightthickness=0
        )
        canvas.pack(fill="both", expand=True)

        self.rounded_card(
            canvas, 5, 5, width - 5, height - 5,
            28, colors["bg"]
        )

        canvas.create_text(
            width // 2, 32,
            text="♡  little reminder  ♡",
            font=("Segoe UI", 12, "bold"),
            fill=colors["title"]
        )

        name = task.get("name", "Your task")
        canvas.create_text(
            width // 2, 83,
            text=name,
            width=270,
            font=("Segoe UI", 15, "bold"),
            fill="#66515E",
            justify="center"
        )

        canvas.create_text(
            width // 2, 119,
            text="It's time! You can do it ✿",
            font=("Segoe UI", 9),
            fill="#987F8D"
        )

        button = self.rounded_card(
            canvas, 65, 145, width - 65, 184,
            15, colors["accent"]
        )
        button_text = canvas.create_text(
            width // 2, 164,
            text="Sudah dikerjakan! ♡",
            font=("Segoe UI", 10, "bold"),
            fill="white"
        )

        def finish(event=None):
            self.complete_task(task)

        canvas.tag_bind(button, "<Button-1>", finish)
        canvas.tag_bind(button_text, "<Button-1>", finish)

        # Klik area popup selain tombol juga menutupnya.
        canvas.bind("<Escape>", lambda event: popup.destroy())
        popup.bind("<Escape>", lambda event: popup.destroy())

        self.open_popups[task["id"]] = popup

        def on_close():
            if self.open_popups.get(task["id"]) is popup:
                self.open_popups.pop(task["id"], None)
            popup.destroy()

        popup.protocol("WM_DELETE_WINDOW", on_close)


if __name__ == "__main__":
    root = tk.Tk()
    app = LittleReminder(root)
    root.mainloop()
