import tkinter as tk
from progress import load_progress
from lessons import LESSONS
from module_progress import load_module_progress, get_module_status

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


class HomeScreen(tk.Frame):
    def __init__(
        self,
        parent,
        username,
        open_python_module,
        open_sensors_module,
        open_navigation_module,
        open_line_module,
        open_slam_module,
        open_vacuum_module,
        logout,
    ):
        super().__init__(parent, bg=APP_BG)
        self.username = username
        self.open_python_module = open_python_module
        self.open_sensors_module = open_sensors_module
        self.open_navigation_module = open_navigation_module
        self.open_line_module = open_line_module
        self.open_slam_module = open_slam_module
        self.open_vacuum_module = open_vacuum_module
        self.logout = logout
        self.parent = parent

        self.completed_lessons = load_progress(self.username)
        self.total_lessons = len(LESSONS)
        self.module_progress = load_module_progress(self.username)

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

    def get_basics_status(self):
        completed_count = len(self.completed_lessons)

        if completed_count == 0:
            return "Не начат", SUBTEXT
        if completed_count < self.total_lessons:
            return "В процессе", WARNING
        return "Пройден", SUCCESS

    def continue_learning(self):
        self.open_python_module()

    def build_ui(self):
        container = tk.Frame(self, bg=APP_BG)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            container,
            bg=APP_BG,
            highlightthickness=0,
        )
        canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)

        wrapper = tk.Frame(canvas, bg=APP_BG)
        wrapper_window = canvas.create_window((0, 0), window=wrapper, anchor="nw")

        def on_wrapper_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def on_canvas_configure(event):
            canvas.itemconfigure(wrapper_window, width=event.width)

        def _on_mousewheel(event):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        wrapper.bind("<Configure>", on_wrapper_configure)
        canvas.bind("<Configure>", on_canvas_configure)
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_mousewheel(event=None):
            canvas.unbind_all("<MouseWheel>")

        self.bind("<Destroy>", _unbind_mousewheel)

        completed_count = len(self.completed_lessons)
        percent = 0
        if self.total_lessons > 0:
            percent = int((completed_count / self.total_lessons) * 100)

        basics_status = get_module_status(self.module_progress["basics"])
        sensors_status = get_module_status(self.module_progress["sensors"])
        navigation_status = get_module_status(self.module_progress["navigation"])
        line_status = get_module_status(self.module_progress["line"])
        slam_status = get_module_status(self.module_progress["slam"])
        vacuum_status = get_module_status(self.module_progress["vacuum"])

        basics_status_text, basics_status_color = self.get_basics_status()

        # Верхняя шапка
        hero = tk.Frame(wrapper, bg=PRIMARY, bd=0)
        hero.pack(fill="x", pady=(0, 14))

        hero_inner = tk.Frame(hero, bg=PRIMARY)
        hero_inner.pack(fill="x", padx=20, pady=20)

        tk.Label(
            hero_inner,
            text="🤖 RoboEdu",
            font=("Segoe UI", 24, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
        ).pack(anchor="w")

        tk.Label(
            hero_inner,
            text="Изучай роботов шаг за шагом",
            font=("Segoe UI", 12, "bold"),
            fg="#dbeafe",
            bg=PRIMARY,
        ).pack(anchor="w", pady=(4, 2))

        tk.Label(
            hero_inner,
            text=(
                "Изучай, как робот двигается, замечает препятствия, ищет путь, "
                "едет по линии и выполняет задания шаг за шагом."
            ),
            font=("Segoe UI", 10),
            fg="#e0e7ff",
            bg=PRIMARY,
            justify="left",
            wraplength=1050,
        ).pack(anchor="w", pady=(6, 14))

        hero_buttons = tk.Frame(hero_inner, bg=PRIMARY)
        hero_buttons.pack(fill="x")

        self.primary_button(
            hero_buttons,
            "Продолжить обучение",
            self.continue_learning,
        ).pack(side="left")

        self.secondary_button(
            hero_buttons,
            "Сменить пользователя",
            self.logout,
        ).pack(side="left", padx=(10, 0))

        # Панель профиля и прогресса
        summary = tk.Frame(wrapper, bg=APP_BG)
        summary.pack(fill="x", pady=(0, 14))
        summary.grid_columnconfigure(0, weight=1)
        summary.grid_columnconfigure(1, weight=1)

        profile_card = tk.Frame(summary, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        profile_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(
            profile_card,
            text="👤 Мой профиль",
            font=("Segoe UI", 12, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=16, pady=(14, 8))

        tk.Label(
            profile_card,
            text=f"Имя: {self.username}",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=16, pady=2)

        tk.Label(
            profile_card,
            text="Роль: ученик RoboEdu",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=16, pady=(0, 14))

        progress_card = tk.Frame(summary, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        progress_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tk.Label(
            progress_card,
            text="📈 Мой прогресс",
            font=("Segoe UI", 12, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=16, pady=(14, 8))

        tk.Label(
            progress_card,
            text=f"Пройдено уроков: {completed_count} из {self.total_lessons}",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=16, pady=2)

        tk.Label(
            progress_card,
            text=f"Общий прогресс: {percent}%",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=16, pady=(0, 8))

        progress_bg = tk.Frame(progress_card, bg="#dbeafe", height=16, width=320)
        progress_bg.pack(anchor="w", padx=16, pady=(2, 14))
        progress_bg.pack_propagate(False)

        fill_width = int((percent / 100) * 320) if percent > 0 else 0
        progress_fill = tk.Frame(progress_bg, bg=SUCCESS, width=fill_width, height=16)
        progress_fill.pack(side="left")
        progress_fill.pack_propagate(False)

        # Карточки модулей
        modules_area = tk.Frame(wrapper, bg=APP_BG)
        modules_area.pack(fill="both", expand=True)

        for i in range(3):
            modules_area.grid_columnconfigure(i, weight=1)

        cards = [
            (
                "📘 Основы движения",
                basics_status,
                self.get_status_color(basics_status),
                "Научись двигать робота, поворачивать его и составлять простые программы.",
                [
                    "• базовые команды",
                    "• циклы и условия",
                    "• пошаговый режим",
                    "• учебные задания",
                ],
                self.open_python_module,
                "#eef2ff",
            ),
            (
                "📡 Датчики и препятствия",
                sensors_status,
                self.get_status_color(sensors_status),
                "Узнай, как робот замечает препятствия и принимает решения во время движения.",
                [
                    "• obstacle_ahead()",
                    "• turn_left() / turn_right()",
                    "• движение по направлению",
                    "• обход препятствий",
                ],
                self.open_sensors_module,
                "#ecfeff",
            ),
            (
                "🧭 Навигация и алгоритмы",
                navigation_status,
                self.get_status_color(navigation_status),
                "Посмотри, как робот ищет путь к цели и чем отличаются разные алгоритмы.",
                [
                    "• BFS",
                    "• A*",
                    "• просмотренные клетки",
                    "• длина пути",
                ],
                self.open_navigation_module,
                "#f0fdf4",
            ),
            (
                "🛣 Движение по линии",
                line_status,
                self.get_status_color(line_status),
                "Изучение line follower и датчиков линии.",
                [
                    "• датчики линии",
                    "• удержание траектории",
                    "• потеря линии",
                    "• повороты",
                ],
                self.open_line_module,
                "#fff7ed",
            ),
            (
                "🗺 Простой SLAM",
                slam_status,
                self.get_status_color(slam_status),
                "Исследование неизвестной карты и построение карты окружающей среды роботом.",
                [
                    "• неизвестная карта",
                    "• сканирование соседних клеток",
                    "• обнаружение препятствий",
                    "• автоисследование",
                ],
                self.open_slam_module,
                "#eefcf5",
            ),
            

            (
                "🧹 Практическая миссия",
                vacuum_status,
                self.get_status_color(vacuum_status),
                "Автономная уборка помещения с возвратом на базу.",
                [
                    "• батарея",
                    "• база",
                    "• препятствия",
                    "• выполнение миссии",
                ],
                self.open_vacuum_module,
                "#fef2f2",
            ),
        ]

        for index, (title, status, status_color, desc, items, command, accent_bg) in enumerate(cards):
            row = index // 3
            col = index % 3

            card = tk.Frame(
                modules_area,
                bg=CARD_BG,
                highlightbackground=BORDER,
                highlightthickness=1,
            )
            card.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

            top = tk.Frame(card, bg=accent_bg)
            top.pack(fill="x")

            tk.Label(
                top,
                text=title,
                font=("Segoe UI", 13, "bold"),
                fg=TEXT,
                bg=accent_bg,
                wraplength=220,
                justify="left",
            ).pack(anchor="w", padx=14, pady=(14, 8))

            status_box = tk.Label(
                top,
                text=status,
                font=("Segoe UI", 8, "bold"),
                fg="white",
                bg=status_color,
                padx=8,
                pady=4,
            )
            status_box.pack(anchor="w", padx=14, pady=(0, 14))

            body = tk.Frame(card, bg=CARD_BG)
            body.pack(fill="both", expand=True, padx=14, pady=14)

            tk.Label(
                body,
                text=desc,
                font=("Segoe UI", 9),
                fg=SUBTEXT,
                bg=CARD_BG,
                wraplength=210,
                justify="left",
            ).pack(anchor="w", pady=(0, 10))

            tk.Label(
                body,
                text="Что внутри:",
                font=("Segoe UI", 9, "bold"),
                fg=TEXT,
                bg=CARD_BG,
            ).pack(anchor="w", pady=(0, 4))

            for item in items:
                tk.Label(
                    body,
                    text=item,
                    font=("Segoe UI", 9),
                    fg=TEXT,
                    bg=CARD_BG,
                    justify="left",
                    wraplength=210,
                ).pack(anchor="w", pady=1)

            self.primary_button(body, "Открыть модуль", command).pack(anchor="w", pady=(14, 0))

        # Нижняя панель
        footer = tk.Frame(wrapper, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        footer.pack(fill="x", pady=(14, 0))

        tk.Label(
            footer,
            text="🌟 О платформе",
            font=("Segoe UI", 12, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=16, pady=(14, 8))

        tk.Label(
            footer,
            text=(
                "RoboEdu помогает школьникам изучать программирование и робототехнику "
                "через наглядные симуляторы и практические задания."
            ),
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            wraplength=1100,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 12))

        self.secondary_button(footer, "О проекте", self.show_about).pack(anchor="w", padx=16, pady=(0, 14))

    def show_about(self):
        about_window = tk.Toplevel(self)
        about_window.title("О платформе RoboEdu")
        about_window.geometry("780x540")
        about_window.configure(bg=APP_BG)
        about_window.resizable(False, False)

        outer = tk.Frame(about_window, bg=APP_BG)
        outer.pack(fill="both", expand=True, padx=18, pady=18)

        panel = tk.Frame(outer, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="both", expand=True)

        top = tk.Frame(panel, bg=PRIMARY)
        top.pack(fill="x")

        tk.Label(
            top,
            text="О платформе RoboEdu",
            bg=PRIMARY,
            fg=PRIMARY_TEXT,
            font=("Segoe UI", 12, "bold"),
            anchor="w",
            padx=12,
            pady=10,
        ).pack(fill="x")

        body = tk.Frame(panel, bg=CARD_BG)
        body.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(
            body,
            text=(
                "RoboEdu — модульная учебная платформа для изучения основ "
                "автономной навигации мобильных роботов.\n\n"
                "Модули платформы:\n"
                "• Основы движения\n"
                "• Датчики и препятствия\n"
                "• Навигация и алгоритмы\n"
                "• Движение по линии\n"
                "• Простой SLAM\n"
                "• Практическая миссия\n\n"
                "Платформа предназначена для школьного обучения "
                "программированию и робототехнике."
            ),
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=720,
            anchor="nw",
        ).pack(fill="both", expand=True)

        tk.Button(
            body,
            text="Закрыть",
            command=about_window.destroy,
            bg=BUTTON_BG,
            fg=BUTTON_TEXT,
            activebackground="#4338ca",
            activeforeground=BUTTON_TEXT,
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=8,
            cursor="hand2",
        ).pack(anchor="e", pady=(10, 0))

    def get_status_color(self, status):
        if status == "Пройден":
            return SUCCESS
        if status == "В процессе":
            return WARNING
        return "#64748b"