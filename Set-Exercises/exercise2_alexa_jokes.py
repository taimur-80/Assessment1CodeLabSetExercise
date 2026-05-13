"""
Exercise 2 - Alexa Tell Me a Joke
A Tkinter GUI that simulates an Alexa-style joke assistant.
"""

import tkinter as tk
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
PURPLE   = "#8f6ef7"

HEADING_FONT = ("Georgia", 14, "bold")
BODY_FONT    = ("Helvetica", 11)
SMALL_FONT   = ("Helvetica", 9)


# ── Jokes Database ───────────────────────────
JOKES = {
    "General": [
        ("Why don't scientists trust atoms?",
         "Because they make up everything! 😄"),
        ("Why did the scarecrow win an award?",
         "Because he was outstanding in his field! 🌾"),
        ("I told my wife she was drawing her eyebrows too high.",
         "She looked surprised! 😮"),
        ("Why can't you give Elsa a balloon?",
         "Because she'll let it go! 🎈"),
        ("What do you call cheese that isn't yours?",
         "Nacho cheese! 🧀"),
        ("Why did the bicycle fall over?",
         "Because it was two-tired! 🚲"),
        ("What do you call a sleeping dinosaur?",
         "A dino-snore! 🦕"),
        ("Why don't eggs tell jokes?",
         "They'd crack each other up! 🥚"),
    ],
    "Tech": [
        ("Why do programmers prefer dark mode?",
         "Because light attracts bugs! 🐛"),
        ("How many programmers does it take to change a light bulb?",
         "None — that's a hardware problem! 💡"),
        ("Why did the developer go broke?",
         "Because he used up all his cache! 💸"),
        ("A SQL query walks into a bar, walks up to two tables and asks...",
         "Can I join you? 🍺"),
        ("Why was the JavaScript developer sad?",
         "Because he didn't know how to 'null' his feelings! 😢"),
        ("What's a computer's favourite snack?",
         "Microchips! 🍟"),
    ],
    "Animals": [
        ("What do you call a fish without eyes?",
         "A fsh! 🐟"),
        ("Why do cows wear bells?",
         "Because their horns don't work! 🐄"),
        ("What do you call a lazy kangaroo?",
         "A pouch potato! 🦘"),
        ("How do you organize a space party?",
         "You planet! 🪐"),
        ("What do you call a bear with no teeth?",
         "A gummy bear! 🐻"),
    ],
    "Knock Knock": [
        ("Knock knock. Who's there? Cow says. Cow says who?",
         "No silly — cow says MOO! 🐄"),
        ("Knock knock. Who's there? Lettuce. Lettuce who?",
         "Lettuce in, it's cold out here! 🥬"),
        ("Knock knock. Who's there? Nobel. Nobel who?",
         "Nobel, that's why I knocked! 🚪"),
        ("Knock knock. Who's there? Interrupting cow. Interrupting cow wh—",
         "MOO! 🐮"),
    ],
}

ALEXA_RESPONSES = [
    "Haha! Here's one for you…",
    "Oh, I've got a great one!",
    "Sure! Ready for this?",
    "Here comes a good one…",
    "Okay okay, listen to this!",
]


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


class AlexaRing(tk.Canvas):
    """Animated Alexa-style ring widget."""
    def __init__(self, parent, size=120, **kw):
        bg = kw.pop("bg", parent["bg"] if hasattr(parent, "__getitem__") else DARK_BG)
        super().__init__(parent, width=size, height=size,
                         bg=bg,
                         highlightthickness=0, **kw)
        self._size = size
        self._active = False
        self._angle = 0
        self._draw_idle()

    def _draw_idle(self):
        self.delete("all")
        s = self._size
        pad = 8
        self.create_oval(pad, pad, s-pad, s-pad,
                         outline=BORDER, width=4, fill=CARD_BG)
        self.create_text(s//2, s//2, text="🔵", font=("Helvetica", 36))

    def _draw_active(self, angle):
        self.delete("all")
        s = self._size
        pad = 8
        self.create_oval(pad, pad, s-pad, s-pad,
                         outline=ACCENT, width=6, fill=CARD_BG)
        # spinning arc
        self.create_arc(pad, pad, s-pad, s-pad,
                        start=angle, extent=120,
                        outline=ACCENT2, width=6, style="arc")
        self.create_text(s//2, s//2, text="🔵", font=("Helvetica", 36))

    def activate(self):
        self._active = True
        self._spin()

    def deactivate(self):
        self._active = False
        self._draw_idle()

    def _spin(self):
        if not self._active:
            return
        self._angle = (self._angle + 12) % 360
        self._draw_active(self._angle)
        self.after(40, self._spin)


# ── Main App ─────────────────────────────────
class AlexaJokeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🔵 Alexa — Tell Me a Joke")
        self.geometry("700x700")
        self.minsize(600, 580)
        self.configure(bg=DARK_BG)
        self._current_joke = None
        self._showing_punchline = False
        self._category = "General"
        self._joke_count = 0
        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=CARD_BG, pady=10)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🔵  Alexa",
                 font=("Georgia", 16, "bold"), bg=CARD_BG, fg=ACCENT).pack()
        tk.Label(hdr, text="Your personal joke assistant",
                 font=SMALL_FONT, bg=CARD_BG, fg=TEXT_SEC).pack()

        Separator(self).pack(fill="x")

        # Alexa ring
        ring_frame = tk.Frame(self, bg=DARK_BG, pady=16)
        ring_frame.pack()
        self.ring = AlexaRing(ring_frame, size=130, bg=DARK_BG)
        self.ring.pack()

        # Alexa speech bubble
        bubble_outer = tk.Frame(self, bg=DARK_BG)
        bubble_outer.pack(fill="x", padx=60, pady=4)
        self.bubble = tk.Frame(bubble_outer, bg=ACCENT, padx=16, pady=10)
        self.bubble.pack(fill="x")
        self.alexa_lbl = tk.Label(self.bubble,
                                  text="\"Alexa, tell me a joke!\"",
                                  font=("Helvetica", 12, "italic"),
                                  bg=ACCENT, fg=DARK_BG, wraplength=500,
                                  justify="left")
        self.alexa_lbl.pack(anchor="w")

        Separator(self).pack(fill="x", padx=60, pady=8)

        # Category selector
        cat_frame = tk.Frame(self, bg=DARK_BG)
        cat_frame.pack(pady=4)
        tk.Label(cat_frame, text="Category:", font=BODY_FONT,
                 bg=DARK_BG, fg=TEXT_SEC).pack(side="left", padx=8)
        colors = [ACCENT, SUCCESS, ACCENT2, PURPLE]
        for i, cat in enumerate(JOKES.keys()):
            c = cat
            col = colors[i % len(colors)]
            btn = tk.Label(cat_frame, text=cat, font=SMALL_FONT,
                           bg=CARD_BG, fg=TEXT_SEC, cursor="hand2",
                           padx=10, pady=4)
            btn.pack(side="left", padx=4)
            btn.bind("<Button-1>", lambda e, cat=c, b=btn, cl=col: self._set_cat(cat, b, cl))
            btn.bind("<Enter>", lambda e, b=btn: b.config(fg=ACCENT))
            btn.bind("<Leave>", lambda e, b=btn: b.config(
                fg=TEXT_PRI if b.cget("relief") == "solid" else TEXT_SEC))

        # Joke area
        joke_card = tk.Frame(self, bg=CARD_BG, padx=24, pady=20)
        joke_card.pack(fill="x", padx=60, pady=12)
        self.setup_lbl = tk.Label(joke_card, text="Press the button to hear a joke!",
                                  font=("Helvetica", 13), bg=CARD_BG, fg=TEXT_PRI,
                                  wraplength=500, justify="center")
        self.setup_lbl.pack()
        self.punchline_lbl = tk.Label(joke_card, text="",
                                      font=("Helvetica", 13, "bold"),
                                      bg=CARD_BG, fg=ACCENT2,
                                      wraplength=500, justify="center")
        self.punchline_lbl.pack(pady=4)

        # Buttons
        btn_row = tk.Frame(self, bg=DARK_BG)
        btn_row.pack(pady=8)
        RoundedButton(btn_row, "🎤  Tell Me a Joke!",
                      command=self._ask_joke,
                      width=180, height=42, bg=ACCENT, fg=DARK_BG
                      ).pack(side="left", padx=10)
        RoundedButton(btn_row, "😄  Punchline!",
                      command=self._reveal_punchline,
                      width=140, height=42, bg=ACCENT2, fg=DARK_BG
                      ).pack(side="left", padx=10)
        RoundedButton(btn_row, "🔀  Random Category",
                      command=self._random_category,
                      width=160, height=42, bg=PURPLE, fg=TEXT_PRI
                      ).pack(side="left", padx=10)

        # Counter
        self.count_lbl = tk.Label(self, text="Jokes told: 0",
                                  font=SMALL_FONT, bg=DARK_BG, fg=TEXT_SEC)
        self.count_lbl.pack(pady=4)

        # Reaction buttons
        react_frame = tk.Frame(self, bg=DARK_BG)
        react_frame.pack(pady=4)
        tk.Label(react_frame, text="React:", font=SMALL_FONT,
                 bg=DARK_BG, fg=TEXT_SEC).pack(side="left")
        reactions = [("😂 Hilarious", SUCCESS), ("😐 Meh", TEXT_SEC),
                     ("🙄 Terrible", DANGER)]
        for emoji, col in reactions:
            em, cl = emoji, col
            lbl = tk.Label(react_frame, text=em, font=BODY_FONT,
                           bg=DARK_BG, fg=cl, cursor="hand2", padx=8)
            lbl.pack(side="left")
            lbl.bind("<Button-1>", lambda e, txt=em: self._react(txt))

        self.react_lbl = tk.Label(self, text="", font=SMALL_FONT,
                                  bg=DARK_BG, fg=TEXT_SEC)
        self.react_lbl.pack()

    def _set_cat(self, cat, btn_widget, color):
        self._category = cat
        self.alexa_lbl.config(
            text=f"\"Alexa, tell me a {cat.lower()} joke!\"")

    def _ask_joke(self):
        jokes = JOKES[self._category]
        self._current_joke = random.choice(jokes)
        self._showing_punchline = False
        self.punchline_lbl.config(text="")
        self.setup_lbl.config(text=self._current_joke[0], fg=TEXT_PRI)
        resp = random.choice(ALEXA_RESPONSES)
        self.alexa_lbl.config(text=f"Alexa: \"{resp}\"")
        self.ring.activate()
        self.after(1500, self.ring.deactivate)
        self.react_lbl.config(text="")

    def _reveal_punchline(self):
        if not self._current_joke:
            self.alexa_lbl.config(text="Alexa: \"Ask me a joke first!\"")
            return
        if not self._showing_punchline:
            self.punchline_lbl.config(text=self._current_joke[1], fg=ACCENT2)
            self._showing_punchline = True
            self._joke_count += 1
            self.count_lbl.config(text=f"Jokes told: {self._joke_count}")
            self.alexa_lbl.config(text="Alexa: \"Ba dum tss! 🥁\"")
            self.ring.activate()
            self.after(1000, self.ring.deactivate)

    def _random_category(self):
        cats = list(JOKES.keys())
        self._category = random.choice(cats)
        self.alexa_lbl.config(
            text=f"Alexa: \"How about a {self._category.lower()} joke?\"")

    def _react(self, reaction):
        responses = {
            "😂 Hilarious": "Alexa: \"Ha! I thought you'd like that one! 😄\"",
            "😐 Meh": "Alexa: \"I'll try harder next time... 🤔\"",
            "🙄 Terrible": "Alexa: \"Hey, I thought it was funny! 😅\"",
        }
        self.react_lbl.config(text=f"You reacted: {reaction}")
        self.alexa_lbl.config(text=responses.get(reaction, ""))


if __name__ == "__main__":
    app = AlexaJokeApp()
    app.mainloop()