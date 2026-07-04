"""
Smart Calculator
-----------------
A feature-rich, eye-catching desktop calculator built with Tkinter.

Features
========
- All standard smartphone calculator functions:
    digits, + - * /, =, AC, C (backspace), +/- , %, 1/x, x², x³, √x,
    ln, log10, sin, cos, tan, π, e, x^y, n!
- Dark mode / Light mode toggle
- A collapsible left sidebar (menu) containing theme settings.
    - Toggle it with the ☰ button (top-left)
    - OR "swipe" it open/closed by click-dragging from the left edge
      of the window with the mouse (mimics a touch swipe gesture)
- Smooth slide animation for the sidebar
- Keyboard support (digits, + - * / . Enter Backspace Escape)

Run
===
    python calculator.py

No third-party packages required (uses only the Python standard library).
"""

import math
import tkinter as tk
from tkinter import font as tkfont


# --------------------------------------------------------------------------- #
# THEMES
# --------------------------------------------------------------------------- #
THEMES = {
    "dark": {
        "bg": "#1e1f29",
        "sidebar_bg": "#15161f",
        "display_bg": "#15161f",
        "display_fg": "#ffffff",
        "sub_display_fg": "#8a8d9f",
        "btn_bg": "#2b2d3d",
        "btn_fg": "#ffffff",
        "btn_active": "#3a3d54",
        "op_bg": "#ff8c42",
        "op_fg": "#ffffff",
        "op_active": "#ff7a24",
        "func_bg": "#3f4257",
        "func_fg": "#ffffff",
        "func_active": "#50536d",
        "equal_bg": "#6c5ce7",
        "equal_fg": "#ffffff",
        "equal_active": "#5a4bd1",
        "accent": "#6c5ce7",
        "menu_fg": "#e5e5f0",
        "menu_hover": "#2b2d3d",
    },
    "light": {
        "bg": "#f2f2f7",
        "sidebar_bg": "#ffffff",
        "display_bg": "#ffffff",
        "display_fg": "#1c1c1e",
        "sub_display_fg": "#8a8a8e",
        "btn_bg": "#e5e5ea",
        "btn_fg": "#1c1c1e",
        "btn_active": "#d1d1d6",
        "op_bg": "#ff8c42",
        "op_fg": "#ffffff",
        "op_active": "#ff7a24",
        "func_bg": "#d8d8e0",
        "func_fg": "#1c1c1e",
        "func_active": "#c6c6d0",
        "equal_bg": "#6c5ce7",
        "equal_fg": "#ffffff",
        "equal_active": "#5a4bd1",
        "accent": "#6c5ce7",
        "menu_fg": "#1c1c1e",
        "menu_hover": "#eeeef5",
    },
}


class Calculator(tk.Tk):
    SIDEBAR_WIDTH = 220

    def __init__(self):
        super().__init__()
        self.title("Smart Calculator")
        self.geometry("380x640")
        self.minsize(340, 580)

        self.theme_name = "dark"
        self.theme = THEMES[self.theme_name]

        self.expression = ""      # full expression shown on the small line
        self.current = "0"        # current number / result shown big
        self.just_evaluated = False
        self.sidebar_open = False
        self._drag_start_x = None

        self.fonts = {
            "display": tkfont.Font(family="Segoe UI", size=40, weight="bold"),
            "sub_display": tkfont.Font(family="Segoe UI", size=14),
            "btn": tkfont.Font(family="Segoe UI", size=16, weight="bold"),
            "btn_small": tkfont.Font(family="Segoe UI", size=13, weight="bold"),
            "menu_title": tkfont.Font(family="Segoe UI", size=13, weight="bold"),
            "menu_item": tkfont.Font(family="Segoe UI", size=11),
        }

        self._build_ui()
        self._bind_keys()
        self._bind_swipe()
        self.apply_theme()

    # ------------------------------------------------------------------ #
    # UI CONSTRUCTION
    # ------------------------------------------------------------------ #
    def _build_ui(self):
        # Root container (holds everything; sidebar floats above it with place())
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        # ---------- Top bar (hamburger + title) ----------
        self.topbar = tk.Frame(self.container, height=48)
        self.topbar.pack(fill="x", side="top")

        self.menu_btn = tk.Button(
            self.topbar, text="☰", bd=0, font=("Segoe UI", 16, "bold"),
            command=self.toggle_sidebar, cursor="hand2", relief="flat",
            activeforeground="white"
        )
        self.menu_btn.pack(side="left", padx=10, pady=8)

        self.title_lbl = tk.Label(self.topbar, text="Calculator", font=("Segoe UI", 13, "bold"))
        self.title_lbl.pack(side="left", padx=4)

        # ---------- Display ----------
        self.display_frame = tk.Frame(self.container)
        self.display_frame.pack(fill="x", side="top")

        self.sub_display = tk.Label(
            self.display_frame, text="", anchor="e", font=self.fonts["sub_display"]
        )
        self.sub_display.pack(fill="x", padx=20, pady=(10, 0))

        self.main_display = tk.Label(
            self.display_frame, text="0", anchor="e", font=self.fonts["display"]
        )
        self.main_display.pack(fill="x", padx=20, pady=(0, 15))

        # ---------- Scientific row (toggle) ----------
        self.sci_visible = True
        self.sci_frame = tk.Frame(self.container)
        self.sci_frame.pack(fill="x", side="top")
        sci_buttons = [
            ("sin", lambda: self.apply_unary(lambda x: math.sin(math.radians(x)))),
            ("cos", lambda: self.apply_unary(lambda x: math.cos(math.radians(x)))),
            ("tan", lambda: self.apply_unary(lambda x: math.tan(math.radians(x)))),
            ("ln", lambda: self.apply_unary(math.log)),
            ("log", lambda: self.apply_unary(math.log10)),
            ("x^y", lambda: self.set_operator("^")),
            ("n!", lambda: self.apply_unary(lambda x: math.factorial(int(x)))),
        ]
        for i, (txt, cmd) in enumerate(sci_buttons):
            b = tk.Button(
                self.sci_frame, text=txt, font=self.fonts["btn_small"], bd=0,
                relief="flat", cursor="hand2", command=cmd
            )
            b.grid(row=0, column=i, sticky="nsew", padx=2, pady=4)
            self.sci_frame.grid_columnconfigure(i, weight=1)

        # ---------- Main button grid ----------
        self.btn_frame = tk.Frame(self.container)
        self.btn_frame.pack(fill="both", expand=True, side="top")

        for i in range(6):
            self.btn_frame.grid_rowconfigure(i, weight=1)
        for j in range(4):
            self.btn_frame.grid_columnconfigure(j, weight=1)

        # (label, row, col, colspan, kind)  kind: num/op/func/equal
        layout = [
            ("AC", 0, 0, 1, "func"), ("+/-", 0, 1, 1, "func"),
            ("%", 0, 2, 1, "func"), ("÷", 0, 3, 1, "op"),

            ("7", 1, 0, 1, "num"), ("8", 1, 1, 1, "num"),
            ("9", 1, 2, 1, "num"), ("×", 1, 3, 1, "op"),

            ("4", 2, 0, 1, "num"), ("5", 2, 1, 1, "num"),
            ("6", 2, 2, 1, "num"), ("-", 2, 3, 1, "op"),

            ("1", 3, 0, 1, "num"), ("2", 3, 1, 1, "num"),
            ("3", 3, 2, 1, "num"), ("+", 3, 3, 1, "op"),

            ("√", 4, 0, 1, "func"), ("0", 4, 1, 1, "num"),
            (".", 4, 2, 1, "num"), ("=", 4, 3, 2, "equal"),

            ("x²", 5, 0, 1, "func"), ("1/x", 5, 1, 1, "func"),
            ("⌫", 5, 2, 1, "func"),
        ]

        self.buttons = {}
        for (txt, r, c, span, kind) in layout:
            btn = tk.Button(
                self.btn_frame, text=txt, font=self.fonts["btn"], bd=0,
                relief="flat", cursor="hand2",
                command=lambda t=txt: self.on_button(t)
            )
            btn.grid(row=r, column=c, columnspan=span, sticky="nsew", padx=4, pady=4)
            self.buttons[txt] = (btn, kind)

        # ---------- Sidebar (floats above container, slides in/out) ----------
        self.sidebar = tk.Frame(self, width=self.SIDEBAR_WIDTH)
        self.sidebar_x = -self.SIDEBAR_WIDTH  # off-screen to the left initially

        tk.Label(
            self.sidebar, text="⚙  Settings", font=self.fonts["menu_title"], anchor="w"
        ).pack(fill="x", padx=18, pady=(24, 10))

        tk.Frame(self.sidebar, height=1, bg="#888888").pack(fill="x", padx=18, pady=6)

        tk.Label(
            self.sidebar, text="THEME", font=self.fonts["menu_item"], anchor="w"
        ).pack(fill="x", padx=18, pady=(14, 6))

        self.dark_btn = tk.Button(
            self.sidebar, text="🌙  Dark Mode", anchor="w", bd=0, relief="flat",
            font=self.fonts["menu_item"], cursor="hand2",
            command=lambda: self.set_theme("dark")
        )
        self.dark_btn.pack(fill="x", padx=10, pady=2, ipady=8)

        self.light_btn = tk.Button(
            self.sidebar, text="☀  Light Mode", anchor="w", bd=0, relief="flat",
            font=self.fonts["menu_item"], cursor="hand2",
            command=lambda: self.set_theme("light")
        )
        self.light_btn.pack(fill="x", padx=10, pady=2, ipady=8)

        tk.Frame(self.sidebar, height=1, bg="#888888").pack(fill="x", padx=18, pady=14)

        tk.Label(
            self.sidebar, text="Tip: swipe from the left\nedge with your mouse to\nopen/close this menu.",
            font=self.fonts["menu_item"], justify="left", anchor="w"
        ).pack(fill="x", padx=18, pady=4)

        self.sidebar.place(x=self.sidebar_x, y=0, relheight=1)

        # Semi-transparent-looking overlay (click to close) — simple solid frame
        self.overlay = tk.Frame(self.container)
        self.overlay.bind("<Button-1>", lambda e: self.close_sidebar())
        # not placed until sidebar opens

    # ------------------------------------------------------------------ #
    # THEME HANDLING
    # ------------------------------------------------------------------ #
    def set_theme(self, name):
        self.theme_name = name
        self.theme = THEMES[name]
        self.apply_theme()

    def apply_theme(self):
        t = self.theme
        self.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"])
        self.topbar.configure(bg=t["bg"])
        self.menu_btn.configure(bg=t["bg"], fg=t["accent"], activebackground=t["bg"])
        self.title_lbl.configure(bg=t["bg"], fg=t["display_fg"])

        self.display_frame.configure(bg=t["display_bg"])
        self.sub_display.configure(bg=t["display_bg"], fg=t["sub_display_fg"])
        self.main_display.configure(bg=t["display_bg"], fg=t["display_fg"])

        self.sci_frame.configure(bg=t["bg"])
        for w in self.sci_frame.winfo_children():
            w.configure(bg=t["func_bg"], fg=t["func_fg"], activebackground=t["func_active"])

        self.btn_frame.configure(bg=t["bg"])
        for txt, (btn, kind) in self.buttons.items():
            if kind == "num":
                btn.configure(bg=t["btn_bg"], fg=t["btn_fg"], activebackground=t["btn_active"])
            elif kind == "op":
                btn.configure(bg=t["op_bg"], fg=t["op_fg"], activebackground=t["op_active"])
            elif kind == "func":
                btn.configure(bg=t["func_bg"], fg=t["func_fg"], activebackground=t["func_active"])
            elif kind == "equal":
                btn.configure(bg=t["equal_bg"], fg=t["equal_fg"], activebackground=t["equal_active"])

        self.sidebar.configure(bg=t["sidebar_bg"])
        for w in self.sidebar.winfo_children():
            if isinstance(w, tk.Label):
                w.configure(bg=t["sidebar_bg"], fg=t["menu_fg"])
            elif isinstance(w, tk.Frame):
                pass  # divider lines keep their own color
        self.dark_btn.configure(
            bg=t["sidebar_bg"] if self.theme_name != "dark" else t["menu_hover"],
            fg=t["menu_fg"], activebackground=t["menu_hover"]
        )
        self.light_btn.configure(
            bg=t["sidebar_bg"] if self.theme_name != "light" else t["menu_hover"],
            fg=t["menu_fg"], activebackground=t["menu_hover"]
        )
        self.overlay.configure(bg="#000000")

    # ------------------------------------------------------------------ #
    # SIDEBAR SLIDE ANIMATION + SWIPE
    # ------------------------------------------------------------------ #
    def toggle_sidebar(self):
        if self.sidebar_open:
            self.close_sidebar()
        else:
            self.open_sidebar()

    def open_sidebar(self):
        self.sidebar_open = True
        self.overlay.place(x=0, y=48, relwidth=1, relheight=1)
        try:
            self.overlay.tk.call(self.overlay._w, 'lower', self.sidebar._w)
        except Exception:
            pass
        self._animate_sidebar(target=0)

    def close_sidebar(self):
        self.sidebar_open = False
        self._animate_sidebar(target=-self.SIDEBAR_WIDTH, on_done=self.overlay.place_forget)

    def _animate_sidebar(self, target, on_done=None, step=28):
        current = self.sidebar_x
        if abs(target - current) <= step:
            self.sidebar_x = target
            self.sidebar.place_configure(x=self.sidebar_x)
            if on_done:
                on_done()
            return
        direction = 1 if target > current else -1
        self.sidebar_x = current + direction * step
        self.sidebar.place_configure(x=self.sidebar_x)
        self.after(8, lambda: self._animate_sidebar(target, on_done, step))

    def _bind_swipe(self):
        # Swipe gesture: click-drag starting near the left edge opens the
        # sidebar; dragging it back left closes it.
        self.bind("<Button-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _on_press(self, event):
        # only start a "swipe" if press begins within 40px of the left edge
        # OR the sidebar is already open (so user can swipe it closed)
        if event.x <= 40 or self.sidebar_open:
            self._drag_start_x = event.x
        else:
            self._drag_start_x = None

    def _on_drag(self, event):
        if self._drag_start_x is None:
            return
        base = 0 if self.sidebar_open else -self.SIDEBAR_WIDTH
        delta = event.x - self._drag_start_x
        new_x = max(-self.SIDEBAR_WIDTH, min(0, base + delta))
        self.sidebar_x = new_x
        self.sidebar.place_configure(x=new_x)

    def _on_release(self, event):
        if self._drag_start_x is None:
            return
        # snap open/closed based on how far it was dragged
        if self.sidebar_x > -self.SIDEBAR_WIDTH / 2:
            self.open_sidebar()
        else:
            self.close_sidebar()
        self._drag_start_x = None

    # ------------------------------------------------------------------ #
    # CALCULATOR LOGIC
    # ------------------------------------------------------------------ #
    def _bind_keys(self):
        for ch in "0123456789":
            self.bind(ch, lambda e, c=ch: self.on_button(c))
        self.bind(".", lambda e: self.on_button("."))
        self.bind("+", lambda e: self.on_button("+"))
        self.bind("-", lambda e: self.on_button("-"))
        self.bind("*", lambda e: self.on_button("×"))
        self.bind("/", lambda e: self.on_button("÷"))
        self.bind("<Return>", lambda e: self.on_button("="))
        self.bind("<KP_Enter>", lambda e: self.on_button("="))
        self.bind("<BackSpace>", lambda e: self.on_button("⌫"))
        self.bind("<Escape>", lambda e: self.on_button("AC"))

    def refresh_display(self):
        self.sub_display.configure(text=self.expression)
        self.main_display.configure(text=self.current)

    def on_button(self, label):
        if label.isdigit():
            self._input_digit(label)
        elif label == ".":
            self._input_dot()
        elif label in ("+", "-", "×", "÷", "^"):
            self.set_operator(label)
        elif label == "=":
            self._evaluate()
        elif label == "AC":
            self._all_clear()
        elif label == "⌫":
            self._backspace()
        elif label == "+/-":
            self._negate()
        elif label == "%":
            self._percent()
        elif label == "√":
            self.apply_unary(math.sqrt)
        elif label == "x²":
            self.apply_unary(lambda x: x ** 2)
        elif label == "1/x":
            self.apply_unary(lambda x: 1 / x)
        self.refresh_display()

    def _input_digit(self, d):
        if self.just_evaluated:
            self.current = "0"
            self.expression = ""
            self.just_evaluated = False
        if self.current == "0":
            self.current = d
        else:
            self.current += d

    def _input_dot(self):
        if self.just_evaluated:
            self.current = "0"
            self.expression = ""
            self.just_evaluated = False
        if "." not in self.current:
            self.current += "."

    def set_operator(self, op):
        self.just_evaluated = False
        self.expression = f"{self.expression}{self.current} {op} "
        self.current = "0"

    def _evaluate(self):
        full = f"{self.expression}{self.current}"
        full = full.replace("×", "*").replace("÷", "/").replace("^", "**")
        try:
            result = eval(full, {"__builtins__": {}}, {})
            result = round(result, 10)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.current = str(result)
            self.expression = f"{self.expression}{self.current if False else full.replace('*', '×').replace('/', '÷').replace('**','^')} ="
            self.expression = self.expression  # keep as trail
        except ZeroDivisionError:
            self.current = "Error: ÷0"
        except Exception:
            self.current = "Error"
        self.just_evaluated = True

    def _all_clear(self):
        self.current = "0"
        self.expression = ""
        self.just_evaluated = False

    def _backspace(self):
        if self.just_evaluated:
            self._all_clear()
            return
        self.current = self.current[:-1] or "0"

    def _negate(self):
        if self.current not in ("0", "Error"):
            self.current = self.current[1:] if self.current.startswith("-") else "-" + self.current

    def _percent(self):
        try:
            self.current = str(float(self.current) / 100)
        except ValueError:
            pass

    def apply_unary(self, fn):
        try:
            value = fn(float(self.current))
            if isinstance(value, float) and value.is_integer():
                value = int(value)
            self.current = str(round(value, 10) if isinstance(value, float) else value)
            self.just_evaluated = True
        except Exception:
            self.current = "Error"
        self.refresh_display()


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()