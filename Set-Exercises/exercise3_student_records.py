"""
Exercise 3 - Student Records System
A Tkinter GUI for managing student records with full CRUD operations.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random

# ── Palette ──────────────────────────────────
DARK_BG  = "#0f1117"
CARD_BG  = "#1a1d27"
ACCENT   = "#4f8ef7"
ACCENT2  = "#f7a24f"
SUCCESS  = "#4caf7d"
DANGER   = "#e05c5c"
TEXT_PRI = "#e8eaf6"
TEXT_SEC = "#9ea8c4"
BORDER   = "#2d3250"
HOVER_BG = "#252840"

HEADING_FONT = ("Georgia", 14, "bold")
BODY_FONT    = ("Helvetica", 11)
SMALL_FONT   = ("Helvetica", 9)


# ── Sample Data ──────────────────────────────
SAMPLE_STUDENTS = [
    {"id": 1,  "name": "Alice Johnson",   "age": 20, "course": "Computer Science", "mark": 92},
    {"id": 2,  "name": "Bob Smith",       "age": 22, "course": "Mathematics",      "mark": 78},
    {"id": 3,  "name": "Clara Lee",       "age": 19, "course": "Physics",          "mark": 85},
    {"id": 4,  "name": "David Brown",     "age": 21, "course": "Chemistry",        "mark": 63},
    {"id": 5,  "name": "Eva Martinez",    "age": 20, "course": "Biology",          "mark": 91},
    {"id": 6,  "name": "Frank Wilson",    "age": 23, "course": "Computer Science", "mark": 55},
    {"id": 7,  "name": "Grace Kim",       "age": 18, "course": "Mathematics",      "mark": 88},
    {"id": 8,  "name": "Henry Davis",     "age": 22, "course": "Physics",          "mark": 74},
    {"id": 9,  "name": "Ivy Chen",        "age": 20, "course": "Chemistry",        "mark": 96},
    {"id": 10, "name": "James Taylor",    "age": 21, "course": "Biology",          "mark": 42},
]


# ── Helpers ───────────────────────────────────
def grade(mark):
    if mark >= 90: return "A+"
    if mark >= 80: return "A"
    if mark >= 70: return "B"
    if mark >= 60: return "C"
    if mark >= 50: return "D"
    return "F"

def mark_color(mark):
    if mark >= 80: return SUCCESS
    if mark >= 60: return ACCENT2
    return DANGER


# ── Reusable Widgets ─────────────────────────
class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, width=160, height=38,
                 bg=ACCENT, fg=DARK_BG, **kwargs):
        super().__init__(parent, width=width, height=height,
                         bg=parent["bg"] if hasattr(parent, "__getitem__") else DARK_BG,
                         highlightthickness=0, cursor="hand2", **kwargs)
        self._bg = bg
        self._hover = self._lighten(bg)
        self._fg = fg
        self._text = text
        self._cmd = command
        self._width = width
        self._height = height
        self._draw(self._bg)
        self.bind("<Enter>", lambda e: self._draw(self._hover))
        self.bind("<Leave>", lambda e: self._draw(self._bg))
        self.bind("<Button-1>", lambda e: command())

    def _lighten(self, hex_color):
        r = min(255, int(hex_color[1:3], 16) + 30)
        g = min(255, int(hex_color[3:5], 16) + 30)
        b = min(255, int(hex_color[5:7], 16) + 30)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _draw(self, color):
        self.delete("all")
        r = self._height // 2
        w, h = self._width, self._height
        self.create_oval(0, 0, 2*r, h, fill=color, outline=color)
        self.create_oval(w-2*r, 0, w, h, fill=color, outline=color)
        self.create_rectangle(r, 0, w-r, h, fill=color, outline=color)
        self.create_text(w//2, h//2, text=self._text,
                         fill=self._fg, font=("Helvetica", 10, "bold"))


class Separator(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, height=1, bg=BORDER, **kw)


# ── Dialog for Add/Update ────────────────────
class StudentDialog(tk.Toplevel):
    def __init__(self, parent, title, student=None, on_save=None):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=DARK_BG)
        self.resizable(False, False)
        self.on_save = on_save
        self.result = None
        self._build(student)
        self.grab_set()
        self.geometry("420x360")

    def _build(self, student):
        tk.Label(self, text=self.title(), font=HEADING_FONT,
                 bg=DARK_BG, fg=TEXT_PRI, pady=12).pack()
        Separator(self).pack(fill="x", padx=20)

        form = tk.Frame(self, bg=DARK_BG, pady=10)
        form.pack(fill="x", padx=30)

        fields = [
            ("Full Name",  "name",   student.get("name", "")   if student else ""),
            ("Age",        "age",    str(student.get("age", "")) if student else ""),
            ("Course",     "course", student.get("course", "")  if student else ""),
            ("Mark (0-100)","mark",  str(student.get("mark", "")) if student else ""),
        ]
        self.entries = {}
        for i, (label, key, default) in enumerate(fields):
            tk.Label(form, text=label, font=SMALL_FONT,
                     bg=DARK_BG, fg=TEXT_SEC, anchor="w",
                     width=14).grid(row=i, column=0, pady=8, sticky="w")
            ent = tk.Entry(form, font=BODY_FONT, bg=CARD_BG,
                           fg=TEXT_PRI, insertbackground=TEXT_PRI,
                           relief="flat", bd=6, width=22)
            ent.insert(0, default)
            ent.grid(row=i, column=1, pady=8, padx=8, ipady=5)
            self.entries[key] = ent

        self.err_lbl = tk.Label(self, text="", font=SMALL_FONT,
                                bg=DARK_BG, fg=DANGER)
        self.err_lbl.pack()

        btn_row = tk.Frame(self, bg=DARK_BG)
        btn_row.pack(pady=10)
        RoundedButton(btn_row, "💾 Save", self._save,
                      width=100, height=34, bg=SUCCESS, fg=DARK_BG
                      ).pack(side="left", padx=8)
        RoundedButton(btn_row, "Cancel", self.destroy,
                      width=100, height=34, bg=BORDER, fg=TEXT_PRI
                      ).pack(side="left", padx=8)

    def _save(self):
        try:
            name = self.entries["name"].get().strip()
            age  = int(self.entries["age"].get().strip())
            course = self.entries["course"].get().strip()
            mark = int(self.entries["mark"].get().strip())
            if not name:
                raise ValueError("Name cannot be empty.")
            if not (0 <= mark <= 100):
                raise ValueError("Mark must be between 0 and 100.")
            if age < 1 or age > 120:
                raise ValueError("Age seems invalid.")
            self.result = {"name": name, "age": age,
                           "course": course, "mark": mark}
            if self.on_save:
                self.on_save(self.result)
            self.destroy()
        except ValueError as e:
            self.err_lbl.config(text=str(e))


# ── Main Application ──────────────────────────
class StudentRecordsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("📚 Student Records System")
        self.geometry("1100x700")
        self.minsize(900, 580)
        self.configure(bg=DARK_BG)
        self.students = [dict(s) for s in SAMPLE_STUDENTS]
        self._next_id = max(s["id"] for s in self.students) + 1
        self._sort_key = "name"
        self._sort_asc = True
        self._filter_text = ""
        self._build()
        self.refresh_table()

    def _build(self):
        # Nav bar
        nav = tk.Frame(self, bg=CARD_BG, pady=10)
        nav.pack(fill="x")
        tk.Label(nav, text="📚  Student Records System",
                 font=("Georgia", 15, "bold"), bg=CARD_BG, fg=TEXT_PRI
                 ).pack(side="left", padx=16)
        self.stats_lbl = tk.Label(nav, text="", font=SMALL_FONT,
                                  bg=CARD_BG, fg=TEXT_SEC)
        self.stats_lbl.pack(side="right", padx=16)

        Separator(self).pack(fill="x")

        # Toolbar
        toolbar = tk.Frame(self, bg=DARK_BG, pady=8)
        toolbar.pack(fill="x", padx=16)

        actions = [
            ("➕ Add Student",      self.add_student,      ACCENT,  DARK_BG),
            ("✏️ Update",           self.update_student,   ACCENT2, DARK_BG),
            ("🗑️ Delete",           self.delete_student,   DANGER,  TEXT_PRI),
            ("👁️ View Individual",  self.view_individual,  SUCCESS, DARK_BG),
            ("🥇 Highest Mark",     self.show_highest,     ACCENT,  DARK_BG),
            ("🥉 Lowest Mark",      self.show_lowest,      ACCENT2, DARK_BG),
        ]
        for label, cmd, bg, fg in actions:
            RoundedButton(toolbar, label, cmd,
                          width=130, height=34, bg=bg, fg=fg
                          ).pack(side="left", padx=4)

        # Sort buttons
        sort_frame = tk.Frame(self, bg=DARK_BG, pady=4)
        sort_frame.pack(fill="x", padx=16)
        tk.Label(sort_frame, text="Sort by:", font=SMALL_FONT,
                 bg=DARK_BG, fg=TEXT_SEC).pack(side="left")
        for key, label in [("name","Name"), ("age","Age"),
                            ("course","Course"), ("mark","Mark")]:
            k = key
            btn = tk.Label(sort_frame, text=label, font=SMALL_FONT,
                           bg=CARD_BG, fg=TEXT_SEC, cursor="hand2",
                           padx=10, pady=3)
            btn.pack(side="left", padx=4)
            btn.bind("<Button-1>", lambda e, sk=k: self.sort_students(sk))
            btn.bind("<Enter>", lambda e, b=btn: b.config(fg=ACCENT))
            btn.bind("<Leave>", lambda e, b=btn: b.config(fg=TEXT_SEC))

        # Search bar
        search_frame = tk.Frame(self, bg=DARK_BG, pady=4)
        search_frame.pack(fill="x", padx=16)
        tk.Label(search_frame, text="🔍 Search:", font=SMALL_FONT,
                 bg=DARK_BG, fg=TEXT_SEC).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._on_search)
        search_ent = tk.Entry(search_frame, textvariable=self.search_var,
                              font=BODY_FONT, bg=CARD_BG, fg=TEXT_PRI,
                              insertbackground=TEXT_PRI, relief="flat",
                              bd=6, width=30)
        search_ent.pack(side="left", padx=8, ipady=4)

        Separator(self).pack(fill="x", padx=16, pady=4)

        # Table area
        table_frame = tk.Frame(self, bg=DARK_BG)
        table_frame.pack(fill="both", expand=True, padx=16, pady=4)

        # Table header
        header = tk.Frame(table_frame, bg=BORDER)
        header.pack(fill="x")
        cols = [("ID", 50), ("Name", 200), ("Age", 60),
                ("Course", 160), ("Mark", 70), ("Grade", 70)]
        for col_name, width in cols:
            tk.Label(header, text=col_name, font=("Helvetica", 9, "bold"),
                     bg=BORDER, fg=TEXT_SEC, width=width//8,
                     anchor="w", padx=8).pack(side="left")

        # Scrollable rows
        scroll_container = tk.Frame(table_frame, bg=DARK_BG)
        scroll_container.pack(fill="both", expand=True)
        vscroll = tk.Scrollbar(scroll_container)
        vscroll.pack(side="right", fill="y")
        self.table_canvas = tk.Canvas(scroll_container, bg=DARK_BG,
                                      highlightthickness=0,
                                      yscrollcommand=vscroll.set)
        self.table_canvas.pack(fill="both", expand=True)
        vscroll.config(command=self.table_canvas.yview)
        self.rows_frame = tk.Frame(self.table_canvas, bg=DARK_BG)
        self.rows_frame.bind("<Configure>",
                             lambda e: self.table_canvas.configure(
                                 scrollregion=self.table_canvas.bbox("all")))
        self.table_canvas.create_window((0, 0), window=self.rows_frame,
                                        anchor="nw")
        self.table_canvas.bind_all(
            "<MouseWheel>",
            lambda e: self.table_canvas.yview_scroll(
                -1 * (e.delta // 120), "units"))

        self._selected_id = None

        # Status bar
        self.status_lbl = tk.Label(self, text="", font=SMALL_FONT,
                                   bg=CARD_BG, fg=TEXT_SEC, anchor="w",
                                   pady=4)
        self.status_lbl.pack(fill="x", padx=16)

    def _on_search(self, *args):
        self._filter_text = self.search_var.get().lower()
        self.refresh_table()

    def _filtered_students(self):
        if not self._filter_text:
            return list(self.students)
        ft = self._filter_text
        return [s for s in self.students
                if ft in s["name"].lower()
                or ft in s["course"].lower()
                or ft in str(s["mark"])]

    def refresh_table(self):
        for w in self.rows_frame.winfo_children():
            w.destroy()
        data = self._filtered_students()
        data.sort(key=lambda s: s[self._sort_key],
                  reverse=not self._sort_asc)
        for i, student in enumerate(data):
            bg = CARD_BG if i % 2 == 0 else HOVER_BG
            row = tk.Frame(self.rows_frame, bg=bg, pady=4)
            row.pack(fill="x")
            sid = student["id"]
            vals = [
                (str(student["id"]),    50,  TEXT_SEC),
                (student["name"],       200, TEXT_PRI),
                (str(student["age"]),   60,  TEXT_SEC),
                (student["course"],     160, TEXT_PRI),
                (str(student["mark"]),  70,  mark_color(student["mark"])),
                (grade(student["mark"]),70,  mark_color(student["mark"])),
            ]
            for val, width, fg in vals:
                lbl = tk.Label(row, text=val, font=BODY_FONT,
                               bg=bg, fg=fg, width=width//8,
                               anchor="w", padx=8)
                lbl.pack(side="left")
                lbl.bind("<Button-1>",
                         lambda e, s=student: self._select(s))
            row.bind("<Button-1>", lambda e, s=student: self._select(s))

        # Stats
        all_marks = [s["mark"] for s in self.students]
        avg = sum(all_marks) / len(all_marks) if all_marks else 0
        self.stats_lbl.config(
            text=f"Total: {len(self.students)}  |  Avg Mark: {avg:.1f}  |  Showing: {len(data)}")
        self._update_status()

    def _select(self, student):
        self._selected_id = student["id"]
        self.status_lbl.config(
            text=f"Selected: {student['name']}  |  Mark: {student['mark']}  |  Grade: {grade(student['mark'])}",
            fg=ACCENT)
        self.refresh_table()

    def _get_student_by_id(self, sid):
        for s in self.students:
            if s["id"] == sid:
                return s
        return None

    def _update_status(self, msg=None):
        if msg:
            self.status_lbl.config(text=msg, fg=SUCCESS)

    # ── CRUD Operations ───────────────────────
    def view_all_students(self):
        self._filter_text = ""
        self.search_var.set("")
        self.refresh_table()
        self._update_status("Showing all students.")

    def view_individual(self):
        if not self._selected_id:
            messagebox.showinfo("No Selection",
                                "Please click on a student row first.")
            return
        s = self._get_student_by_id(self._selected_id)
        if not s:
            return
        win = tk.Toplevel(self)
        win.title(f"📋 {s['name']}")
        win.configure(bg=DARK_BG)
        win.geometry("360x340")
        win.resizable(False, False)

        tk.Label(win, text="👤", font=("Helvetica", 48),
                 bg=DARK_BG).pack(pady=(20, 4))
        tk.Label(win, text=s["name"], font=HEADING_FONT,
                 bg=DARK_BG, fg=TEXT_PRI).pack()

        card = tk.Frame(win, bg=CARD_BG, padx=20, pady=16)
        card.pack(fill="x", padx=30, pady=12)
        mc = mark_color(s["mark"])
        details = [
            ("Student ID", str(s["id"]), TEXT_SEC),
            ("Age",        str(s["age"]), TEXT_PRI),
            ("Course",     s["course"],  TEXT_PRI),
            ("Mark",       f"{s['mark']} / 100", mc),
            ("Grade",      grade(s["mark"]), mc),
        ]
        for label, val, fg in details:
            row = tk.Frame(card, bg=CARD_BG)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label + ":", font=SMALL_FONT,
                     bg=CARD_BG, fg=TEXT_SEC, width=12,
                     anchor="w").pack(side="left")
            tk.Label(row, text=val, font=("Helvetica", 11, "bold"),
                     bg=CARD_BG, fg=fg).pack(side="left")
        win.grab_set()

    def show_highest(self):
        if not self.students:
            return
        top = max(self.students, key=lambda s: s["mark"])
        messagebox.showinfo("🥇 Highest Mark",
                            f"Top student: {top['name']}\n"
                            f"Mark: {top['mark']} ({grade(top['mark'])})\n"
                            f"Course: {top['course']}")

    def show_lowest(self):
        if not self.students:
            return
        bot = min(self.students, key=lambda s: s["mark"])
        messagebox.showinfo("🥉 Lowest Mark",
                            f"Student: {bot['name']}\n"
                            f"Mark: {bot['mark']} ({grade(bot['mark'])})\n"
                            f"Course: {bot['course']}")

    def sort_students(self, key):
        if self._sort_key == key:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_key = key
            self._sort_asc = True
        self.refresh_table()
        direction = "↑" if self._sort_asc else "↓"
        self._update_status(f"Sorted by {key} {direction}")

    def add_student(self):
        def on_save(data):
            data["id"] = self._next_id
            self._next_id += 1
            self.students.append(data)
            self.refresh_table()
            self._update_status(f"Added: {data['name']}")
        StudentDialog(self, "➕ Add Student", on_save=on_save)

    def delete_student(self):
        if not self._selected_id:
            messagebox.showinfo("No Selection",
                                "Please select a student row to delete.")
            return
        s = self._get_student_by_id(self._selected_id)
        if not s:
            return
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete {s['name']}? This cannot be undone.")
        if confirm:
            self.students = [x for x in self.students
                             if x["id"] != self._selected_id]
            self._selected_id = None
            self.refresh_table()
            self._update_status("Student deleted.")

    def update_student(self):
        if not self._selected_id:
            messagebox.showinfo("No Selection",
                                "Please select a student row to update.")
            return
        s = self._get_student_by_id(self._selected_id)
        if not s:
            return
        def on_save(data):
            s.update(data)
            self.refresh_table()
            self._update_status(f"Updated: {s['name']}")
        StudentDialog(self, "✏️ Update Student",
                      student=s, on_save=on_save)


if __name__ == "__main__":
    app = StudentRecordsApp()
    app.mainloop()