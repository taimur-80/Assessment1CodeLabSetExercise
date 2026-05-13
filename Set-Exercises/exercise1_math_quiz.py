"""
Exercise 1 - Math Quiz
A Tkinter GUI math quiz with multiple difficulty levels and score tracking.
"""

import tkinter as tk
from tkinter import ttk
import random
import time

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

HEADING_FONT = ("Georgia", 14, "bold")
BODY_FONT    = ("Helvetica", 11)
SMALL_FONT   = ("Helvetica", 9)
BIG_FONT     = ("Georgia", 32, "bold")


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

    def update_text(self, text):
        self._text = text
        self._draw(self._bg)


class Separator(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, height=1, bg=BORDER, **kw)


# ── Pages ────────────────────────────────────
class MenuPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=DARK_BG)
        self.controller = controller
        self._build()

    def _build(self):
        tk.Label(self, text="🧮", font=("Helvetica", 64),
                 bg=DARK_BG, fg=TEXT_PRI).pack(pady=(40, 4))
        tk.Label(self, text="Math Quiz",
                 font=("Georgia", 26, "bold"), bg=DARK_BG, fg=TEXT_PRI).pack()
        tk.Label(self, text="Test your arithmetic skills!",
                 font=BODY_FONT, bg=DARK_BG, fg=TEXT_SEC).pack(pady=4)
        Separator(self).pack(fill="x", padx=80, pady=16)

        tk.Label(self, text="Select Difficulty",
                 font=HEADING_FONT, bg=DARK_BG, fg=TEXT_PRI).pack(pady=8)

        difficulties = [
            ("🟢 Easy",   "easy",   "Addition & Subtraction (1–20)",   SUCCESS),
            ("🟡 Medium", "medium", "All ops, numbers up to 50",        ACCENT2),
            ("🔴 Hard",   "hard",   "All ops including large numbers",  DANGER),
        ]
        for label, level, desc, color in difficulties:
            card = tk.Frame(self, bg=CARD_BG, padx=20, pady=12)
            card.pack(fill="x", padx=100, pady=6)
            tk.Label(card, text=label, font=HEADING_FONT,
                     bg=CARD_BG, fg=color).pack(anchor="w")
            tk.Label(card, text=desc, font=SMALL_FONT,
                     bg=CARD_BG, fg=TEXT_SEC).pack(anchor="w", pady=2)
            lv = level
            RoundedButton(card, "Start →",
                          command=lambda d=lv: self.controller.start_quiz(d),
                          width=100, height=30, bg=color, fg=DARK_BG
                          ).pack(anchor="w", pady=4)

        # High score
        self.hs_label = tk.Label(self, text="", font=SMALL_FONT,
                                 bg=DARK_BG, fg=TEXT_SEC)
        self.hs_label.pack(pady=10)

    def refresh_scores(self):
        scores = self.controller.high_scores
        if scores:
            parts = [f"{k}: {v}" for k, v in scores.items()]
            self.hs_label.config(text="🏆 Best scores — " + "  |  ".join(parts))


class QuizPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=DARK_BG)
        self.controller = controller
        self._answer = None
        self._build()

    def _build(self):
        # Top bar
        top = tk.Frame(self, bg=DARK_BG, pady=10)
        top.pack(fill="x", padx=20)
        RoundedButton(top, "← Menu",
                      command=self.controller.go_menu,
                      width=90, height=30, bg=BORDER, fg=TEXT_PRI).pack(side="left")
        self.progress_lbl = tk.Label(top, text="", font=BODY_FONT,
                                     bg=DARK_BG, fg=TEXT_SEC)
        self.progress_lbl.pack(side="left", padx=20)
        self.score_lbl = tk.Label(top, text="Score: 0", font=HEADING_FONT,
                                  bg=DARK_BG, fg=ACCENT)
        self.score_lbl.pack(side="right")

        Separator(self).pack(fill="x", padx=20, pady=4)

        # Question
        q_frame = tk.Frame(self, bg=CARD_BG, padx=30, pady=30)
        q_frame.pack(fill="x", padx=40, pady=20)
        self.question_lbl = tk.Label(q_frame, text="",
                                     font=BIG_FONT, bg=CARD_BG, fg=TEXT_PRI)
        self.question_lbl.pack()
        self.timer_lbl = tk.Label(q_frame, text="",
                                  font=SMALL_FONT, bg=CARD_BG, fg=TEXT_SEC)
        self.timer_lbl.pack(pady=4)

        # Multiple choice buttons
        self.choice_frame = tk.Frame(self, bg=DARK_BG)
        self.choice_frame.pack(pady=10)
        self.choice_btns = []
        for i in range(4):
            btn = tk.Frame(self.choice_frame, bg=CARD_BG,
                           padx=20, pady=12, cursor="hand2")
            btn.grid(row=i//2, column=i%2, padx=10, pady=8, sticky="ew")
            self.choice_frame.columnconfigure(i%2, weight=1)
            lbl = tk.Label(btn, text="", font=("Helvetica", 13, "bold"),
                           bg=CARD_BG, fg=TEXT_PRI)
            lbl.pack()
            self.choice_btns.append((btn, lbl))

        self.feedback_lbl = tk.Label(self, text="",
                                     font=("Helvetica", 13, "bold"),
                                     bg=DARK_BG, fg=SUCCESS)
        self.feedback_lbl.pack(pady=6)

    def load_question(self, question, answer, choices, q_num, total, score):
        self._answer = answer
        self.progress_lbl.config(text=f"Question {q_num} of {total}")
        self.score_lbl.config(text=f"Score: {score}")
        self.question_lbl.config(text=question)
        self.feedback_lbl.config(text="")
        self.timer_lbl.config(text="")

        for (btn, lbl), choice in zip(self.choice_btns, choices):
            c = choice
            btn.config(bg=CARD_BG)
            lbl.config(text=str(c), bg=CARD_BG, fg=TEXT_PRI)
            for w in [btn, lbl]:
                w.bind("<Button-1>", lambda e, ans=c: self.controller.submit_answer(ans))
                w.bind("<Enter>", lambda e, b=btn, l=lbl: (b.config(bg=BORDER), l.config(bg=BORDER)))
                w.bind("<Leave>", lambda e, b=btn, l=lbl: (b.config(bg=CARD_BG), l.config(bg=CARD_BG)))

    def show_feedback(self, correct, correct_answer):
        if correct:
            self.feedback_lbl.config(text="✅ Correct!", fg=SUCCESS)
        else:
            self.feedback_lbl.config(
                text=f"❌ Wrong! Answer was {correct_answer}", fg=DANGER)

    def highlight_answer(self, chosen, correct_answer):
        for (btn, lbl) in self.choice_btns:
            val = lbl.cget("text")
            try:
                val_num = int(val)
            except:
                val_num = val
            if val_num == correct_answer:
                btn.config(bg="#1a3a2a")
                lbl.config(bg="#1a3a2a", fg=SUCCESS)
            elif val_num == chosen:
                btn.config(bg="#3a1a1a")
                lbl.config(bg="#3a1a1a", fg=DANGER)


class ResultPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=DARK_BG)
        self.controller = controller
        self._build()

    def _build(self):
        self.emoji_lbl = tk.Label(self, text="", font=("Helvetica", 60),
                                  bg=DARK_BG)
        self.emoji_lbl.pack(pady=(60, 4))
        self.title_lbl = tk.Label(self, text="", font=("Georgia", 24, "bold"),
                                  bg=DARK_BG, fg=TEXT_PRI)
        self.title_lbl.pack()
        self.score_lbl = tk.Label(self, text="", font=BIG_FONT,
                                  bg=DARK_BG, fg=ACCENT)
        self.score_lbl.pack(pady=10)
        self.detail_lbl = tk.Label(self, text="", font=BODY_FONT,
                                   bg=DARK_BG, fg=TEXT_SEC)
        self.detail_lbl.pack()
        self.hs_lbl = tk.Label(self, text="", font=BODY_FONT,
                               bg=DARK_BG, fg=ACCENT2)
        self.hs_lbl.pack(pady=6)

        btn_row = tk.Frame(self, bg=DARK_BG)
        btn_row.pack(pady=20)
        RoundedButton(btn_row, "Play Again",
                      command=self.controller.play_again,
                      width=130, height=40, bg=SUCCESS, fg=DARK_BG
                      ).pack(side="left", padx=10)
        RoundedButton(btn_row, "Main Menu",
                      command=self.controller.go_menu,
                      width=130, height=40, bg=BORDER, fg=TEXT_PRI
                      ).pack(side="left", padx=10)

    def load(self, score, total, difficulty, is_new_hs):
        pct = score / total
        if pct == 1.0:
            emoji, title = "🏆", "Perfect Score!"
        elif pct >= 0.7:
            emoji, title = "🎉", "Great Job!"
        elif pct >= 0.4:
            emoji, title = "📚", "Keep Practicing!"
        else:
            emoji, title = "💪", "Don't Give Up!"

        self.emoji_lbl.config(text=emoji)
        self.title_lbl.config(text=title)
        self.score_lbl.config(text=f"{score} / {total}")
        self.detail_lbl.config(
            text=f"Difficulty: {difficulty.title()}  •  {int(pct*100)}% correct")
        if is_new_hs:
            self.hs_lbl.config(text="🌟 New high score!", fg=ACCENT2)
        else:
            self.hs_lbl.config(text="")


# ── Controller ───────────────────────────────
class MathQuizApp(tk.Tk):
    QUESTIONS_PER_QUIZ = 10

    def __init__(self):
        super().__init__()
        self.title("🧮 Math Quiz")
        self.geometry("700x600")
        self.minsize(600, 500)
        self.configure(bg=DARK_BG)

        self.high_scores = {}
        self._difficulty = "easy"
        self._score = 0
        self._q_index = 0
        self._questions = []
        self._current_answer = None

        self.container = tk.Frame(self, bg=DARK_BG)
        self.container.pack(fill="both", expand=True)
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self.menu_page  = MenuPage(self.container, self)
        self.quiz_page  = QuizPage(self.container, self)
        self.result_page = ResultPage(self.container, self)

        for f in [self.menu_page, self.quiz_page, self.result_page]:
            f.grid(row=0, column=0, sticky="nsew")

        self.menu_page.tkraise()

    def _generate_questions(self, difficulty):
        questions = []
        ops = {
            "easy":   [("+", 1, 20), ("-", 1, 20)],
            "medium": [("+", 1, 50), ("-", 1, 50), ("×", 1, 12), ("÷", 1, 12)],
            "hard":   [("+", 10, 200), ("-", 10, 200), ("×", 2, 25), ("÷", 1, 20)],
        }[difficulty]

        for _ in range(self.QUESTIONS_PER_QUIZ):
            op_sym, lo, hi = random.choice(ops)
            if op_sym == "+":
                a, b = random.randint(lo, hi), random.randint(lo, hi)
                ans = a + b
            elif op_sym == "-":
                a, b = random.randint(lo, hi), random.randint(lo, hi)
                a, b = max(a, b), min(a, b)
                ans = a - b
            elif op_sym == "×":
                a, b = random.randint(lo, hi), random.randint(lo, hi)
                ans = a * b
            else:  # ÷
                b = random.randint(1, hi)
                ans = random.randint(1, hi)
                a = ans * b
            q = f"{a}  {op_sym}  {b}  =  ?"
            # Generate wrong choices
            wrongs = set()
            while len(wrongs) < 3:
                delta = random.randint(1, max(5, abs(ans)//5 + 2))
                wrong = ans + random.choice([-1, 1]) * delta
                if wrong != ans:
                    wrongs.add(wrong)
            choices = list(wrongs) + [ans]
            random.shuffle(choices)
            questions.append((q, ans, choices))
        return questions

    def start_quiz(self, difficulty):
        self._difficulty = difficulty
        self._score = 0
        self._q_index = 0
        self._questions = self._generate_questions(difficulty)
        self._load_question()
        self.quiz_page.tkraise()

    def _load_question(self):
        q, ans, choices = self._questions[self._q_index]
        self._current_answer = ans
        self.quiz_page.load_question(
            q, ans, choices,
            self._q_index + 1,
            self.QUESTIONS_PER_QUIZ,
            self._score)

    def submit_answer(self, chosen):
        correct = (chosen == self._current_answer)
        if correct:
            self._score += 1
        self.quiz_page.show_feedback(correct, self._current_answer)
        self.quiz_page.highlight_answer(chosen, self._current_answer)
        self.after(1200, self._next_question)

    def _next_question(self):
        self._q_index += 1
        if self._q_index >= self.QUESTIONS_PER_QUIZ:
            self._finish()
        else:
            self._load_question()

    def _finish(self):
        d = self._difficulty
        prev_best = self.high_scores.get(d, 0)
        is_new = self._score > prev_best
        if is_new:
            self.high_scores[d] = self._score
        self.result_page.load(self._score, self.QUESTIONS_PER_QUIZ, d, is_new)
        self.result_page.tkraise()

    def play_again(self):
        self.start_quiz(self._difficulty)

    def go_menu(self):
        self.menu_page.refresh_scores()
        self.menu_page.tkraise()


if __name__ == "__main__":
    app = MathQuizApp()
    app.mainloop()