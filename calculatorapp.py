import math
import ast
import tkinter as tk
from tkinter import messagebox


class AdvancedCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Calculator")
        self.root.resizable(False, False)
        self.root.configure(bg="#1f2937")

        self.expression = tk.StringVar(value="")
        self.result = tk.StringVar(value="0")

        display_font = ("Segoe UI", 24)
        button_font = ("Segoe UI", 16)

        tk.Label(
            root,
            text="Scientific Calculator",
            bg="#1f2937",
            fg="#f9fafb",
            font=("Segoe UI", 16, "bold"),
            pady=8,
        ).pack(fill="x")

        tk.Entry(
            root,
            textvariable=self.expression,
            font=display_font,
            justify="right",
            bd=10,
            relief="flat",
            bg="#111827",
            fg="#f9fafb",
        ).pack(fill="x", padx=10, pady=(0, 8))

        tk.Entry(
            root,
            textvariable=self.result,
            font=("Segoe UI", 18),
            justify="right",
            bd=8,
            relief="flat",
            bg="#374151",
            fg="#fbbf24",
        ).pack(fill="x", padx=10, pady=(0, 10))

        button_frame = tk.Frame(root, bg="#1f2937")
        button_frame.pack(padx=10, pady=5)

        buttons = [
            ("7", lambda: self.append("7")),
            ("8", lambda: self.append("8")),
            ("9", lambda: self.append("9")),
            ("/", lambda: self.append("/")),
            ("4", lambda: self.append("4")),
            ("5", lambda: self.append("5")),
            ("6", lambda: self.append("6")),
            ("*", lambda: self.append("*")),
            ("1", lambda: self.append("1")),
            ("2", lambda: self.append("2")),
            ("3", lambda: self.append("3")),
            ("-", lambda: self.append("-")),
            ("0", lambda: self.append("0")),
            (".", lambda: self.append(".")),
            ("(", lambda: self.append("(")),
            (")", lambda: self.append(")")),
            ("+", lambda: self.append("+")),
            ("^", lambda: self.append("^")),
            ("π", lambda: self.append("pi")),
            ("e", lambda: self.append("e")),
            ("sin", lambda: self.append("sin(")),
            ("cos", lambda: self.append("cos(")),
            ("tan", lambda: self.append("tan(")),
            ("√", lambda: self.append("sqrt(")),
            ("log", lambda: self.append("log(")),
            ("ln", lambda: self.append("ln(")),
            ("!", lambda: self.append("!")),
            ("=", self.calculate),
            ("C", self.clear),
            ("⌫", self.backspace),
        ]

        math_terms = {"π", "e", "sin", "cos", "tan", "√", "log", "ln", "!"}
        symbol_buttons = {"+", "-", "*", "/", "(", ")", "^", "=", "C", "⌫"}
        for idx, (text, command) in enumerate(buttons):
            button_fg = "black" if text.isdigit() or text == "." or text in math_terms or text in symbol_buttons else "#f9fafb"
            btn = tk.Button(
                button_frame,
                text=text,
                width=7,
                height=2,
                font=button_font,
                command=command,
                bg="#374151",
                fg=button_fg,
                relief="flat",
            )
            btn.grid(row=idx // 4, column=idx % 4, padx=4, pady=4)

        root.bind("<Return>", lambda event: self.calculate())
        root.bind("<BackSpace>", lambda event: self.backspace())
        root.bind("<Escape>", lambda event: self.clear())

    def append(self, value):
        current = self.expression.get()
        if value == "!":
            self.expression.set(current + "factorial(")
        else:
            self.expression.set(current + value)

    def clear(self):
        self.expression.set("")
        self.result.set("0")

    def backspace(self):
        current = self.expression.get()
        self.expression.set(current[:-1])

    def calculate(self):
        expr = self.expression.get().strip()
        if not expr:
            return

        try:
            result = self.evaluate_expression(expr)
            self.result.set(str(result))
        except Exception as exc:
            self.result.set("Error")
            messagebox.showerror("Invalid expression", f"{exc}")

    def evaluate_expression(self, expression):
        cleaned = expression.replace("×", "*").replace("÷", "/")
        cleaned = cleaned.replace("^", "**")
        cleaned = cleaned.replace("pi", "math.pi").replace("e", "math.e")
        cleaned = cleaned.replace("ln(", "log(")

        if "!" in cleaned:
            cleaned = cleaned.replace("!", "")
            cleaned = f"factorial({cleaned})"

        if not cleaned.endswith(")") and cleaned.count("(") != cleaned.count(")"):
            cleaned += ")" * (cleaned.count("(") - cleaned.count(")"))

        tree = ast.parse(cleaned, mode="eval")
        return self._eval_node(tree.body)

    def _eval_node(self, node):
        if isinstance(node, ast.Expression):
            return self._eval_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp):
            operand = self._eval_node(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            if isinstance(node.op, ast.USub):
                return -operand
        if isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.Pow):
                return left ** right
            if isinstance(node.op, ast.Mod):
                return left % right
        if isinstance(node, ast.Call):
            func_name = self._get_func_name(node.func)
            args = [self._eval_node(arg) for arg in node.args]
            if func_name == "sin":
                return math.sin(args[0])
            if func_name == "cos":
                return math.cos(args[0])
            if func_name == "tan":
                return math.tan(args[0])
            if func_name == "sqrt":
                return math.sqrt(args[0])
            if func_name == "log":
                return math.log10(args[0])
            if func_name == "ln":
                return math.log(args[0])
            if func_name == "abs":
                return abs(args[0])
            if func_name == "factorial":
                return math.factorial(int(args[0]))
            raise ValueError(f"Unsupported function: {func_name}")
        if isinstance(node, ast.Name):
            if node.id == "pi":
                return math.pi
            if node.id == "e":
                return math.e
            if node.id == "math":
                return math
            raise ValueError(f"Unknown variable: {node.id}")
        raise ValueError("Unsupported expression")

    def _get_func_name(self, node):
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "math":
            return node.attr
        raise ValueError("Unsupported function syntax")


def main():
    root = tk.Tk()
    AdvancedCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
