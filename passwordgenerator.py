import secrets
import string
import tkinter as tk
from tkinter import ttk, messagebox


def generate_password(length=12, use_upper=True, use_lower=True, use_digits=True, use_punctuation=True):
    """Generate a secure random password."""
    if length < 4:
        raise ValueError("Password length should be at least 4.")

    character_pools = []
    if use_upper:
        character_pools.append(string.ascii_uppercase)
    if use_lower:
        character_pools.append(string.ascii_lowercase)
    if use_digits:
        character_pools.append(string.digits)
    if use_punctuation:
        character_pools.append(string.punctuation)

    if not character_pools:
        raise ValueError("At least one character type must be enabled.")

    password_chars = [secrets.choice(pool) for pool in character_pools]
    all_chars = "".join(character_pools)
    remaining_length = length - len(password_chars)
    password_chars += [secrets.choice(all_chars) for _ in range(remaining_length)]
    secrets.SystemRandom().shuffle(password_chars)
    return "".join(password_chars)


class PasswordGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Secure Password Generator")
        self.geometry("560x650")
        self.resizable(False, False)
        self.configure(bg="#07111f")

        self._build_ui()

    def _build_ui(self):
        self.canvas = tk.Canvas(self, width=560, height=650, highlightthickness=0, bg="#07111f")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_rectangle(0, 0, 560, 650, fill="#07111f", outline="")
        self.canvas.create_oval(-100, -100, 220, 220, fill="#7c4dff", outline="")
        self.canvas.create_oval(360, 80, 720, 440, fill="#00c2ff", outline="")
        self.canvas.create_oval(280, 460, 620, 780, fill="#5e60ce", outline="")

        self.main_card = tk.Frame(self, bg="#ffffff", bd=0, highlightthickness=0)
        self.main_card.place(x=40, y=45, width=480, height=560)
        self.main_card.configure(padx=24, pady=24)

        title = tk.Label(
            self.main_card,
            text="Secure Password Generator",
            font=("Arial", 22, "bold"),
            fg="#1f2937",
            bg="#ffffff",
        )
        title.pack(anchor="w", pady=(0, 8))

        subtitle = tk.Label(
            self.main_card,
            text="Create a strong password in one click.",
            font=("Arial", 11),
            fg="#6b7280",
            bg="#ffffff",
        )
        subtitle.pack(anchor="w", pady=(0, 18))

        self.length_var = tk.IntVar(value=14)
        self.upper_var = tk.BooleanVar(value=True)
        self.lower_var = tk.BooleanVar(value=True)
        self.digits_var = tk.BooleanVar(value=True)
        self.punctuation_var = tk.BooleanVar(value=True)
        self.result_var = tk.StringVar(value="Click generate to create a password")

        length_row = tk.Frame(self.main_card, bg="#ffffff")
        length_row.pack(fill="x", pady=(0, 12))
        tk.Label(length_row, text="Password length", font=("Arial", 11, "bold"), bg="#ffffff", fg="#374151").pack(anchor="w")
        self.length_scale = ttk.Scale(length_row, from_=4, to=24, orient="horizontal", variable=self.length_var)
        self.length_scale.pack(fill="x", pady=(6, 0))
        tk.Label(length_row, textvariable=self.length_var, font=("Arial", 10, "bold"), bg="#ffffff", fg="#4f46e5").pack(anchor="e")

        options_frame = tk.LabelFrame(
            self.main_card,
            text="Include characters",
            font=("Arial", 11, "bold"),
            bg="#ffffff",
            fg="#374151",
            padx=12,
            pady=8,
        )
        options_frame.pack(fill="x", pady=(0, 16))

        for var, label in [
            (self.upper_var, "Uppercase letters"),
            (self.lower_var, "Lowercase letters"),
            (self.digits_var, "Digits"),
            (self.punctuation_var, "Symbols"),
        ]:
            chk = ttk.Checkbutton(options_frame, text=label, variable=var)
            chk.pack(anchor="w", pady=3)

        generate_btn = ttk.Button(self.main_card, text="Generate Password", command=self.generate_password)
        generate_btn.pack(fill="x", pady=(8, 12))

        result_frame = tk.Frame(self.main_card, bg="#f8fafc", bd=1, relief="solid")
        result_frame.pack(fill="x", pady=(4, 10))
        tk.Label(result_frame, text="Generated password", font=("Arial", 10, "bold"), bg="#f8fafc", fg="#374151").pack(anchor="w", padx=10, pady=(8, 2))
        self.result_entry = tk.Entry(result_frame, textvariable=self.result_var, font=("Arial", 12), bd=0, bg="#f8fafc", fg="#111827")
        self.result_entry.pack(fill="x", padx=10, pady=(0, 10))

        copy_btn = ttk.Button(self.main_card, text="Copy Password", command=self.copy_password)
        copy_btn.pack(fill="x")

    def generate_password(self):
        try:
            password = generate_password(
                length=self.length_var.get(),
                use_upper=self.upper_var.get(),
                use_lower=self.lower_var.get(),
                use_digits=self.digits_var.get(),
                use_punctuation=self.punctuation_var.get(),
            )
        except ValueError as exc:
            messagebox.showerror("Invalid options", str(exc))
            return

        self.result_var.set(password)
        self.update_idletasks()

    def copy_password(self):
        password = self.result_var.get()
        if not password or password.startswith("Click"):
            messagebox.showinfo("No password", "Generate a password first.")
            return
        self.clipboard_clear()
        self.clipboard_append(password)
        self.update()
        messagebox.showinfo("Copied", "Password copied to clipboard.")


if __name__ == "__main__":
    app = PasswordGeneratorApp()
    app.mainloop()
