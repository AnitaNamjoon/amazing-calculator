# gui.py
import tkinter as tk
from tkinter import ttk, font, messagebox
from calc_logic import evaluate, EvalError
import os

APP_TITLE = "Amazing Calculator"

class CalculatorApp:
    def __init__(self, root):
        self.root = root
        root.title(APP_TITLE)
        # optional icon
        icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.png")
        if os.path.exists(icon_path):
            try:
                root.iconphoto(False, tk.PhotoImage(file=icon_path))
            except Exception:
                pass

        self.style = ttk.Style(root)
        # platform default theme + lightweight customizations
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        # global style tweaks
        self.style.configure("TFrame", background="#f6f8fb")
        self.style.configure("Display.TEntry", font=("Inter", 18), padding=8)
        self.style.configure("Big.TButton", font=("Inter", 14), padding=10)
        self.style.map("Big.TButton", relief=[("pressed", "sunken"), ("!pressed", "raised")])

        # fonts
        self.display_font = font.Font(family="Inter", size=20, weight="bold")
        self.small_font = font.Font(family="Inter", size=10)

        # data
        self.expr = tk.StringVar()
        self.result_var = tk.StringVar()
        self.history = []

        # build UI
        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        root = self.root
        main = ttk.Frame(root, padding=12)
        main.pack(fill="both", expand=True)

        # top area: display and result
        top = ttk.Frame(main)
        top.pack(fill="x", pady=(0,8))

        entry = ttk.Entry(top, textvariable=self.expr, style="Display.TEntry")
        entry.pack(fill="x", side="left", expand=True)
        entry.configure(font=self.display_font)
        entry.focus_set()

        res_label = ttk.Label(top, textvariable=self.result_var, anchor="e", font=self.small_font)
        res_label.pack(side="right", padx=(8,0))

        # button grid + history
        body = ttk.Frame(main)
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body)
        left.pack(side="left", fill="both", expand=True)

        right = ttk.Frame(body, width=180)
        right.pack(side="right", fill="y")

        # buttons
        buttons = [
            ['7','8','9','/','C'],
            ['4','5','6','*','%'],
            ['1','2','3','-','('],
            ['0','.','=','+',')'],
        ]
        for r, row in enumerate(buttons):
            row_frame = ttk.Frame(left)
            row_frame.pack(fill="x", pady=3)
            for c, label in enumerate(row):
                btn = ttk.Button(row_frame, text=label, style="Big.TButton", command=lambda v=label: self.on_button(v))
                btn.pack(side="left", expand=True, fill="x", padx=3)

        # extra controls under buttons
        controls = ttk.Frame(left)
        controls.pack(fill="x", pady=(8,0))
        clear_btn = ttk.Button(controls, text="Clear All", command=self.clear_all)
        clear_btn.pack(side="left", expand=True, fill="x", padx=3)
        back_btn = ttk.Button(controls, text="Backspace", command=self.backspace)
        back_btn.pack(side="left", expand=True, fill="x", padx=3)

        # history panel
        hist_label = ttk.Label(right, text="History", font=self.small_font)
        hist_label.pack(anchor="nw", pady=(0,6))
        self.histbox = tk.Listbox(right, height=12)
        self.histbox.pack(fill="both", expand=True)
        self.histbox.bind("<Double-Button-1>", self.on_history_select)

        # footer
        footer = ttk.Frame(main)
        footer.pack(fill="x", pady=(8,0))
        about = ttk.Label(footer, text="Tip: Use keyboard. Enter = =, Esc = clear", font=self.small_font)
        about.pack(anchor="w")

    def on_button(self, val):
        if val == "C":
            self.clear_all()
            return
        if val == "=":
            self.calculate()
            return
        if val == ".":
            # crude guard: prevent multiple dots in a segment
            self.expr.set(self.expr.get() + ".")
            return
        # otherwise append token
        self.expr.set(self.expr.get() + val)

    def calculate(self):
        expr = self.expr.get()
        try:
            result = evaluate(expr)
            # tidy formatting: ints should not show .0
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.result_var.set(f"= {result}")
            # add to history
            self.history.insert(0, f"{expr} = {result}")
            self._refresh_history()
            self.expr.set(str(result))
        except EvalError as e:
            messagebox.showerror("Error", f"Cannot evaluate expression:\n{e}")
        except Exception as e:
            messagebox.showerror("Error", "Unexpected error")

    def clear_all(self):
        self.expr.set("")
        self.result_var.set("")

    def backspace(self):
        self.expr.set(self.expr.get()[:-1])

    def _refresh_history(self):
        self.histbox.delete(0, tk.END)
        for item in self.history[:50]:
            self.histbox.insert(tk.END, item)

    def on_history_select(self, event):
        sel = self.histbox.curselection()
        if not sel: return
        item = self.histbox.get(sel[0])
        # format was "expr = result"
        expr = item.split(" = ")[0]
        self.expr.set(expr)

    def _bind_keys(self):
        root = self.root
        root.bind("<Return>", lambda e: self.calculate())
        root.bind("=", lambda e: self.calculate())
        root.bind("<Escape>", lambda e: self.clear_all())
        root.bind("<BackSpace>", lambda e: self.backspace())
        # digits and operators
        for ch in "0123456789+-*/().%":
            root.bind(ch, lambda e, c=ch: self._insert_char(c))
        root.bind(".", lambda e: self._insert_char("."))

    def _insert_char(self, ch):
        self.expr.set(self.expr.get() + ch)


def run_app():
    root = tk.Tk()
    # make window a bit larger and centered
    root.geometry("420x520")
    app = CalculatorApp(root)
    root.mainloop()

if __name__ == "__main__":
    run_app()
