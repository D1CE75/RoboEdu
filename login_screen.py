import tkinter as tk
from tkinter import ttk, Toplevel
from PIL import Image, ImageTk
import pyotp
import qrcode
from io import BytesIO

from accounts import load_users, add_user, find_user

APP_BG = "#eef6ff"
CARD_BG = "#ffffff"
PRIMARY = "#4f46e5"
PRIMARY_TEXT = "#ffffff"
TEXT = "#1f2937"
SUBTEXT = "#475569"
SUCCESS = "#22c55e"
WARNING = "#f59e0b"
DANGER = "#ef4444"
INFO = "#38bdf8"
BORDER = "#cbd5e1"
BUTTON_BG = "#4f46e5"
BUTTON_TEXT = "#ffffff"
SECONDARY_BUTTON = "#e2e8f0"
SECONDARY_TEXT = "#1f2937"
INPUT_BG = "#ffffff"


class LoginScreen(tk.Frame):
    def __init__(self, parent, on_login):
        super().__init__(parent, bg=APP_BG)
        self.on_login = on_login
        self.users = load_users()

        self.build_ui()

    def primary_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=BUTTON_BG,
            fg=BUTTON_TEXT,
            activebackground="#4338ca",
            activeforeground=BUTTON_TEXT,
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=9,
            cursor="hand2",
        )

    def secondary_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=SECONDARY_BUTTON,
            fg=SECONDARY_TEXT,
            activebackground="#cbd5e1",
            activeforeground=SECONDARY_TEXT,
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=9,
            cursor="hand2",
        )

    def build_ui(self):
        card = tk.Frame(
            self,
            bg=CARD_BG,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        top = tk.Frame(card, bg=PRIMARY)
        top.pack(fill="x")

        tk.Label(
            top,
            text="👋 Добро пожаловать в RoboEdu",
            font=("Segoe UI", 16, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
            padx=16,
            pady=14,
            anchor="w",
        ).pack(fill="x")

        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(
            body,
            text="Выбери пользователя и введи код из Google Authenticator",
            font=("Segoe UI", 11),
            fg=SUBTEXT,
            bg=CARD_BG,
            justify="left",
        ).pack(anchor="w", pady=(0, 16))

        tk.Label(
            body,
            text="Текущий пользователь",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", pady=(0, 6))

        self.user_var = tk.StringVar()
        self.user_dropdown = ttk.Combobox(
            body,
            textvariable=self.user_var,
            values=self.users,
            state="readonly",
            width=30,
            font=("Segoe UI", 10),
        )
        self.user_dropdown.pack(anchor="w", pady=(0, 12))

        tk.Label(
            body,
            text="Код из Google Authenticator",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", pady=(0, 6))

        self.otp_entry = tk.Entry(
            body,
            font=("Segoe UI", 10),
            width=32,
            bg=INPUT_BG,
            fg=TEXT,
            relief="solid",
            bd=1,
            insertbackground=TEXT,
        )
        self.otp_entry.pack(anchor="w", pady=(0, 12), ipady=4)

        self.primary_button(body, "Войти", self.login_selected_user).pack(fill="x", pady=(0, 16))

        tk.Label(
            body,
            text="Новый пользователь",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", pady=(0, 6))

        self.new_user_entry = tk.Entry(
            body,
            font=("Segoe UI", 10),
            width=32,
            bg=INPUT_BG,
            fg=TEXT,
            relief="solid",
            bd=1,
            insertbackground=TEXT,
        )
        self.new_user_entry.pack(anchor="w", pady=(0, 10), ipady=4)

        self.secondary_button(body, "Создать пользователя", self.create_user).pack(fill="x", pady=(0, 12))

        self.message_label = tk.Label(
            body,
            text="",
            font=("Segoe UI", 10),
            fg=WARNING,
            bg=CARD_BG,
            justify="left",
            wraplength=340,
        )
        self.message_label.pack(anchor="w")

    def login_selected_user(self):
        username = self.user_var.get().strip()
        code = self.otp_entry.get().strip()

        if not username:
            self.message_label.config(text="Пожалуйста, выбери пользователя.")
            return

        if not code:
            self.message_label.config(text="Введите код из Google Authenticator.")
            return

        user = find_user(username)
        if not user:
            self.message_label.config(text="Пользователь не найден.")
            return

        totp = pyotp.TOTP(user["otp_secret"])
        if not totp.verify(code, valid_window=1):
            self.message_label.config(text="Неверный код Google Authenticator.")
            return

        self.on_login(username)

    def create_user(self):
        username = self.new_user_entry.get().strip()
        ok, message = add_user(username)
        self.message_label.config(text=message)

        if ok:
            self.users = load_users()
            self.user_dropdown["values"] = self.users
            self.user_var.set(username)
            self.new_user_entry.delete(0, tk.END)
            self.otp_entry.delete(0, tk.END)

            user = find_user(username)
            if user:
                self.show_qr_window(username, user["otp_secret"])

    def show_qr_window(self, username, otp_secret):
        totp = pyotp.TOTP(otp_secret)
        uri = totp.provisioning_uri(name=username, issuer_name="RoboEdu")

        qr = qrcode.make(uri)
        buffer = BytesIO()
        qr.save(buffer, format="PNG")
        buffer.seek(0)

        image = Image.open(buffer)
        image = image.resize((220, 220))
        photo = ImageTk.PhotoImage(image)

        win = Toplevel(self)
        win.title("Google Authenticator")
        win.configure(bg="white")
        win.geometry("320x420")

        tk.Label(
            win,
            text="Сканируй QR-код в Google Authenticator",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg=TEXT,
            wraplength=280,
            justify="center",
        ).pack(pady=(16, 10))

        img_label = tk.Label(win, image=photo, bg="white")
        img_label.image = photo
        img_label.pack(pady=10)

        tk.Label(
            win,
            text="Если QR не сканируется, введи этот ключ вручную:",
            font=("Segoe UI", 10),
            bg="white",
            fg=SUBTEXT,
            wraplength=280,
            justify="center",
        ).pack(pady=(10, 6))

        tk.Label(
            win,
            text=otp_secret,
            font=("Consolas", 11, "bold"),
            bg="white",
            fg=TEXT,
            wraplength=280,
            justify="center",
        ).pack(pady=(0, 12))

        tk.Label(
            win,
            text="После этого введи 6-значный код на экране входа.",
            font=("Segoe UI", 10),
            bg="white",
            fg=SUBTEXT,
            wraplength=280,
            justify="center",
        ).pack(pady=(0, 12))