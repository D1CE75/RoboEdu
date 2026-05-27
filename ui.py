import copy
import tkinter as tk
from tkinter import ttk
from typing import List, Tuple

from constants import ANIMATION_DELAY_MS, CELL_SIZE, GRID_SIZE
from lessons import LESSONS
from parser import PythonLikeParser
from simulator import Simulator
from algorithms import bfs, astar
from progress import load_progress, save_progress
from module_progress import update_module_progress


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
CONSOLE_BG = "#f8fafc"


class RoboEduApp(tk.Frame):
    def __init__(self, parent, username, on_back=None):
        super().__init__(parent, bg=APP_BG)
        self.root = parent
        self.on_back = on_back
        self.username = username

        self.root.title("RoboEdu — Основы движения")
        self.root.configure(bg=APP_BG)

        self.lessons = copy.deepcopy(LESSONS)
        self.current_lesson_index = 0
        self.current_lesson = self.lessons[self.current_lesson_index]
        self.completed_lessons = load_progress(self.username)

        self.mode = tk.StringVar(value="wall")
        self.level_status = tk.StringVar(value="Урок не пройден")

        self.algorithm_var = tk.StringVar(value="BFS")
        self.algorithm_path = []
        self.algorithm_visited = []

        self.robot = self.current_lesson.start
        self.executed_path = [self.current_lesson.start]
        self.obstacles = list(self.current_lesson.obstacles)

        self.animation_job = None
        self.running = False
        self.solved = False

        self.step_commands = []
        self.step_index = 0
        self.step_logs = []
        self.step_current = self.current_lesson.start
        self.step_path = [self.current_lesson.start]

        self.last_flat_commands = []

        self.parser = PythonLikeParser()

        self.build_ui()
        self.load_lesson(0)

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
            padx=12,
            pady=8,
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
            padx=12,
            pady=8,
            cursor="hand2",
        )

    def build_ui(self):
        wrapper = tk.Frame(self, bg=APP_BG)
        wrapper.pack(fill="both", expand=True, padx=14, pady=14)
        wrapper.grid_columnconfigure(0, weight=3)
        wrapper.grid_columnconfigure(1, weight=2)
        wrapper.grid_rowconfigure(2, weight=1)

        header = tk.Frame(wrapper, bg=PRIMARY)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        top_bar = tk.Frame(header, bg=PRIMARY)
        top_bar.pack(fill="x", padx=16, pady=(16, 8))

        if self.on_back:
            self.secondary_button(top_bar, "← Меню", self.on_back).pack(side="left", padx=(0, 10))

        tk.Label(
            top_bar,
            text="📘 Основы движения",
            font=("Segoe UI", 22, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
        ).pack(side="left")

        tk.Label(
            header,
            text="Учебный модуль по базовым командам мобильного робота: движение, циклы, условия и простые маршруты.",
            font=("Segoe UI", 10),
            fg="#e0e7ff",
            bg=PRIMARY,
            wraplength=950,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        top_controls = tk.Frame(wrapper, bg=APP_BG)
        top_controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        tk.Label(
            top_controls,
            text="Урок:",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=APP_BG,
        ).pack(side="left", padx=(0, 8))

        self.level_var = tk.StringVar()
        self.level_dropdown = ttk.Combobox(
            top_controls,
            textvariable=self.level_var,
            state="readonly",
            width=28,
            font=("Segoe UI", 10),
            values=[],
        )
        self.level_dropdown.pack(side="left")
        self.level_dropdown.bind("<<ComboboxSelected>>", self.on_level_selected)

        self.progress_label = tk.Label(
            top_controls,
            text="Пройдено: 0 / 0",
            font=("Segoe UI", 10, "bold"),
            fg=SUBTEXT,
            bg=APP_BG,
        )
        self.progress_label.pack(side="right")

        self.lesson_progress_label = tk.Label(
            top_controls,
            text="Текущий урок: 1 / 1",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=APP_BG,
        )
        self.lesson_progress_label.pack(side="right", padx=(0, 12))

        self.secondary_button(top_controls, "Сбросить прогресс", self.reset_progress).pack(
            side="right", padx=(8, 0)
        )

        content = tk.Frame(wrapper, bg=APP_BG)
        content.grid(row=2, column=0, columnspan=2, sticky="nsew")
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        left = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.level_title_label = tk.Label(
            left,
            text="",
            font=("Segoe UI", 18, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.level_title_label.pack(anchor="w", padx=12, pady=(12, 4))


        self.goal_label = tk.Label(
            left,
            text="",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=520,
        )
        self.goal_label.pack(anchor="w", padx=12, pady=(2, 2))

        self.level_desc_label = tk.Label(
            left,
            text="",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=520,
        )
        self.level_desc_label.pack(anchor="w", padx=12, pady=(2, 6))

        map_controls = tk.Frame(left, bg=CARD_BG)
        map_controls.pack(fill="x", padx=12, pady=(0, 8))

        tk.Label(
            map_controls,
            text="Режим карты:",
            fg=TEXT,
            bg=CARD_BG,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        ttk.Combobox(
            map_controls,
            textvariable=self.mode,
            values=["wall", "erase"],
            state="readonly",
            width=12,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=8)

        tk.Label(
            map_controls,
            text="Алгоритм:",
            fg=TEXT,
            bg=CARD_BG,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(10, 4))

        ttk.Combobox(
            map_controls,
            textvariable=self.algorithm_var,
            values=["BFS", "A*"],
            state="readonly",
            width=8,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=4)

        self.secondary_button(
            map_controls,
            "Сброс",
            lambda: self.reset_robot("Робот вернулся на старт."),
        ).pack(side="left", padx=6)

        self.secondary_button(
            map_controls,
            "Заново",
            lambda: self.load_lesson(self.current_lesson_index),
        ).pack(side="left", padx=4)

        self.canvas = tk.Canvas(
            left,
            width=GRID_SIZE * CELL_SIZE,
            height=GRID_SIZE * CELL_SIZE,
            bg="#dbeafe",
            highlightthickness=0,
        )
        self.canvas.pack(padx=12, pady=(0, 12))
        legend = tk.Frame(left, bg=CARD_BG)
        legend.pack(fill="x", padx=12, pady=(0, 10))

        for label in ["🤖 Робот", "S Старт", "🏁 Финиш", "🟥 Стена", "🟦 Путь"]:
            tk.Label(
                legend,
                text=label,
                bg="#eef2ff",
                fg=TEXT,
                font=("Segoe UI", 9, "bold"),
                padx=8,
                pady=5,
            ).pack(side="left", padx=3)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        right = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)

        editor_box = tk.LabelFrame(
            right,
            text="Программа робота",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        editor_box.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 8))
        editor_box.grid_columnconfigure(0, weight=1)

        self.code_text = tk.Text(
            editor_box,
            height=12,
            bg=INPUT_BG,
            fg=TEXT,
            insertbackground=TEXT,
            relief="solid",
            bd=1,
            font=("Consolas", 10),
            padx=8,
            pady=8,
        )
        self.code_text.grid(row=0, column=0, sticky="nsew")

        self.code_text.tag_configure("current_line", background="#1d4ed8", foreground="white")

        editor_buttons = tk.Frame(editor_box, bg=CARD_BG)
        editor_buttons.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        self.primary_button(editor_buttons, "▶ Запуск", self.handle_run_code).pack(side="left", padx=4)
        self.primary_button(editor_buttons, "🔎 Найти путь", self.handle_find_path).pack(side="left", padx=4)
        self.secondary_button(editor_buttons, "➜ Шаг", self.handle_step_code).pack(side="left", padx=4)
        self.secondary_button(editor_buttons, "■ Стоп", self.stop_execution).pack(side="left", padx=4)
        self.secondary_button(editor_buttons, "Пример цикла", self.load_example_simple).pack(side="left", padx=4)
        self.secondary_button(editor_buttons, "Пример if", self.load_example_if).pack(side="left", padx=4)

        info_box = tk.LabelFrame(
            right,
            text="Подсказки и консоль",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        info_box.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        info_box.grid_columnconfigure(0, weight=1)

        self.how_to_label = tk.Label(
            info_box,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg=WARNING,
            bg=CARD_BG,
            justify="left",
            wraplength=340,
        )
        self.how_to_label.pack(anchor="w", pady=(0, 6))

        self.skill_label = tk.Label(
            info_box,
            text="Навык: базовые команды движения",
            font=("Segoe UI", 10, "bold"),
            fg=INFO,
            bg=CARD_BG,
            justify="left",
            wraplength=340,
        )
        self.skill_label.pack(anchor="w", pady=(0, 6))

        self.status_badge = tk.Label(
            info_box,
            textvariable=self.level_status,
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg="#e2e8f0",
            padx=10,
            pady=6,
        )
        self.status_badge.pack(anchor="w", pady=(0, 8))

        self.console_text = tk.Text(
            info_box,
            height=10,
            bg=CONSOLE_BG,
            fg=TEXT,
            relief="solid",
            bd=1,
            font=("Consolas", 9),
            padx=8,
            pady=8,
            wrap="word",
            state="disabled",
        )
        self.console_text.pack(fill="both", expand=True)

        self.next_level_button = self.primary_button(
            info_box,
            "Следующий урок →",
            self.go_next_level,
        )
        self.next_level_button.pack(anchor="w", pady=(8, 0))
        self.next_level_button.pack_forget()

    def log_console(self, lines: List[str]):
        self.console_text.config(state="normal")
        self.console_text.delete("1.0", tk.END)
        self.console_text.insert(tk.END, "\n".join(lines))
        self.console_text.config(state="disabled")

    def update_status_badge(self):
        if self.solved:
            self.level_status.set("Урок пройден")
            self.status_badge.config(bg="#dcfce7", fg=TEXT)
            if self.current_lesson_index < len(self.lessons) - 1:
                self.next_level_button.pack(anchor="w", pady=(8, 0))
            else:
                self.next_level_button.pack_forget()
        else:
            self.level_status.set("Урок не пройден")
            self.status_badge.config(bg="#e2e8f0", fg=TEXT)
            self.next_level_button.pack_forget()

    def draw_grid(self):
        self.canvas.delete("all")
        start = self.current_lesson.start
        goal = self.current_lesson.goal_pos

        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                x1 = x * CELL_SIZE
                y1 = y * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                fill = "#ffffff"
                outline = "#cbd5e1"
                text = ""
                text_color = TEXT

                if (x, y) in self.algorithm_visited:
                    fill = "#e2e8f0"
                    outline = "#94a3b8"

                if (x, y) in self.algorithm_path:
                    fill = "#bae6fd"
                    outline = "#38bdf8"

                if (x, y) in self.executed_path:
                    fill = "#bae6fd"
                    outline = "#38bdf8"

                if (x, y) in self.obstacles:
                    fill = "#fecaca"
                    outline = "#ef4444"

                if (x, y) == start:
                    fill = "#fde68a"
                    outline = "#f59e0b"
                    text = "S"

                if (x, y) == goal:
                    fill = "#bbf7d0"
                    outline = "#22c55e"
                    text = "🏁"

                if (x, y) == self.robot:
                    fill = "#60a5fa"
                    outline = "#2563eb"
                    text = "🤖"
                    text_color = "white"

                self.canvas.create_rectangle(
                    x1 + 2,
                    y1 + 2,
                    x2 - 2,
                    y2 - 2,
                    fill=fill,
                    outline=outline,
                    width=2,
                )
                if text:
                    self.canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text=text,
                        fill=text_color,
                        font=("Segoe UI Emoji", 15, "bold"),
                    )

    def load_lesson(self, index: int):
        self.stop_execution()
        self.current_lesson_index = index
        self.current_lesson = self.lessons[index]
        self.robot = self.current_lesson.start
        self.obstacles = list(self.current_lesson.obstacles)
        self.executed_path = [self.current_lesson.start]
        self.algorithm_path = []
        self.algorithm_visited = []
        self.solved = False
        self.reset_step_state()

        self.level_title_label.config(text=self.current_lesson.title)
        self.goal_label.config(text=f"Цель: {self.current_lesson.goal}")
        self.level_desc_label.config(text=f"Теория: {self.current_lesson.theory}")
        self.how_to_label.config(text=f"Подсказка: {self.current_lesson.hint}")
        self.skill_label.config(text=f"Навык: {self.get_lesson_skill(self.current_lesson)}")
        self.lesson_progress_label.config(
            text=f"Текущий урок: {self.current_lesson_index + 1} / {len(self.lessons)}"
        )

        prefix = "✓ " if self.current_lesson.id in self.completed_lessons else ""
        self.level_var.set(f"{prefix}{self.current_lesson.title}")

        self.code_text.delete("1.0", tk.END)
        self.code_text.insert("1.0", self.current_lesson.starter_code)

        self.log_console([
            f"Загружен урок: {self.current_lesson.title}",
            f"Цель: {self.current_lesson.goal}",
        ])
        self.update_status_badge()
        self.draw_grid()
        self.clear_highlight()
        self.update_progress_label()

    def reset_robot(self, message: str):
        self.stop_execution()
        self.robot = self.current_lesson.start
        self.executed_path = [self.current_lesson.start]
        self.algorithm_path = []
        self.algorithm_visited = []
        self.solved = False
        self.reset_step_state()
        self.log_console([message])
        self.update_status_badge()
        self.draw_grid()
        self.clear_highlight()

    def on_canvas_click(self, event):
        if self.running:
            return

        x = event.x // CELL_SIZE
        y = event.y // CELL_SIZE
        pos = (x, y)

        if pos == self.current_lesson.start or pos == self.current_lesson.goal_pos:
            return

        if self.mode.get() == "wall":
            if pos in self.obstacles:
                self.obstacles.remove(pos)
            else:
                self.obstacles.append(pos)
            self.reset_robot("Карта обновлена.")
        elif self.mode.get() == "erase":
            if pos in self.obstacles:
                self.obstacles.remove(pos)
                self.reset_robot("Стена удалена.")

    def handle_run_code(self):
        if self.running:
            return

        source = self.code_text.get("1.0", tk.END)
        try:
            commands = self.parser.parse(source)
            if not commands:
                self.log_console(["Ошибка: код пустой или в нём нет команд для робота."])
                return

            simulator = Simulator(self.current_lesson, self.obstacles)
            self.last_flat_commands = simulator.expand_commands(commands)
            result = simulator.simulate(commands)
            self.animate_path(result["path"], result["logs"], result["ok"])
        except Exception as error:
            self.solved = False
            self.update_status_badge()
            self.log_console([f"Ошибка в коде: {error}"])

    def animate_path(self, path: List[Tuple[int, int]], final_logs: List[str], success: bool):
        self.stop_execution()
        self.running = True
        self.robot = path[0]
        self.executed_path = path[:1]
        self.draw_grid()

        def step(index: int):
            if index >= len(path):
                self.running = False
                self.solved = success

                logs_to_show = list(final_logs)

                if success:
                    self.completed_lessons.add(self.current_lesson.id)
                    save_progress(self.username, self.completed_lessons)
                    update_module_progress(
                        self.username,
                        "basics",
                        len(self.completed_lessons),
                        len(self.lessons),
                    )

                    steps_done = max(0, len(path) - 1)
                    skill_text = self.get_lesson_skill(self.current_lesson)

                    logs_to_show.append("")
                    logs_to_show.append(f"✅ Урок пройден: {self.current_lesson.title}")
                    logs_to_show.append(f"📍 Шагов выполнено: {steps_done}")
                    logs_to_show.append(f"📘 Изучено: {skill_text}")
                    logs_to_show.append("🌟 Отличная работа!")

                self.update_status_badge()
                self.update_progress_label()
                self.log_console(logs_to_show)
                return

            self.robot = path[index]
            self.executed_path = path[: index + 1]

            if index - 1 < len(self.last_flat_commands):
                self.highlight_line(self.last_flat_commands[index - 1]["line"])

            self.draw_grid()
            self.animation_job = self.root.after(
                ANIMATION_DELAY_MS,
                lambda: step(index + 1),
            )

        step(1)

    def stop_execution(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        self.running = False

    def go_next_level(self):
        if self.current_lesson_index < len(self.lessons) - 1:
            self.load_lesson(self.current_lesson_index + 1)

    def load_example_simple(self):
        self.code_text.delete("1.0", tk.END)
        self.code_text.insert(
            "1.0",
            "for i in range(3):\n"
            "    move_right()\n"
            "move_down()\n"
        )
        self.log_console(["Загружен пример программы с циклом for."])

    def load_example_if(self):
        self.code_text.delete("1.0", tk.END)
        self.code_text.insert(
            "1.0",
            "if not is_wall_right():\n"
            "    move_right()\n"
            "else:\n"
            "    move_down()\n",
        )
        self.log_console(["Загружен простой пример программы с условием if."])

    def reset_step_state(self):
        self.step_commands = []
        self.step_index = 0
        self.step_logs = []
        self.step_current = self.current_lesson.start
        self.step_path = [self.current_lesson.start]

    def execute_one_step(self, cmd, current, logs, path):
        x, y = current

        if cmd["command"] == "move_right":
            x += 1
        elif cmd["command"] == "move_left":
            x -= 1
        elif cmd["command"] == "move_up":
            y -= 1
        elif cmd["command"] == "move_down":
            y += 1

        next_pos = (x, y)

        if x < 0 or x >= GRID_SIZE or y < 0 or y >= GRID_SIZE:
            return {
                "ok": False,
                "finished": True,
                "current": current,
                "logs": logs + [f"Ошибка: робот вышел за границы карты на строке {cmd['line']}."],
                "path": path,
            }

        if next_pos in self.obstacles:
            return {
                "ok": False,
                "finished": True,
                "current": current,
                "logs": logs + [f"Ошибка: робот врезался в стену на строке {cmd['line']}."],
                "path": path,
            }

        current = next_pos
        path = path + [current]
        logs = logs + [f"Шаг {self.step_index + 1}: {cmd['command']}"]

        if current == self.current_lesson.goal_pos:
            return {
                "ok": True,
                "finished": True,
                "current": current,
                "logs": logs + [f"Отлично! {self.current_lesson.title} пройден."],
                "path": path,
            }

        return {
            "ok": False,
            "finished": False,
            "current": current,
            "logs": logs,
            "path": path,
        }

    def handle_step_code(self):
        if self.running:
            return

        if not self.step_commands:
            source = self.code_text.get("1.0", tk.END)
            try:
                parsed = self.parser.parse(source)
                if not parsed:
                    self.log_console(["Ошибка: код пустой или в нём нет команд для робота."])
                    return

                simulator = Simulator(self.current_lesson, self.obstacles)
                expanded = simulator.expand_commands(parsed)

                self.reset_step_state()
                self.step_commands = expanded
                self.log_console(["Пошаговый режим запущен. Нажимай «Шаг»."])
            except Exception as error:
                self.solved = False
                self.update_status_badge()
                self.log_console([f"Ошибка в коде: {error}"])
                return

        if self.step_index >= len(self.step_commands):
            self.log_console(self.step_logs + ["Программа уже завершена."])
            return

        cmd = self.step_commands[self.step_index]
        self.highlight_line(cmd["line"])

        result = self.execute_one_step(
            cmd,
            self.step_current,
            self.step_logs,
            self.step_path,
        )

        self.step_current = result["current"]
        self.step_logs = result["logs"]
        self.step_path = result["path"]
        self.step_index += 1

        self.robot = self.step_current
        self.executed_path = self.step_path
        self.draw_grid()

        if result["finished"]:
            self.solved = result["ok"]

            if result["ok"]:
                self.completed_lessons.add(self.current_lesson.id)
                save_progress(self.username, self.completed_lessons)
                update_module_progress(
                    self.username,
                    "basics",
                    len(self.completed_lessons),
                    len(self.lessons),
                )

                skill_text = self.get_lesson_skill(self.current_lesson)
                self.step_logs.append("")
                self.step_logs.append(f"✅ Урок пройден: {self.current_lesson.title}")
                self.step_logs.append(f"📍 Шагов выполнено: {max(0, len(self.step_path) - 1)}")
                self.step_logs.append(f"📘 Изучено: {skill_text}")
                self.step_logs.append("🌟 Отличная работа!")

            self.update_status_badge()
            self.update_progress_label()
            self.lesson_progress_label.config(
                text=f"Текущий урок: {self.current_lesson_index + 1} / {len(self.lessons)}"
            )
            self.log_console(self.step_logs)
        else:
            self.log_console(self.step_logs + ["Нажми «Шаг» ещё раз."])

    def highlight_line(self, line_number: int):
        self.code_text.tag_remove("current_line", "1.0", tk.END)
        start_index = f"{line_number}.0"
        end_index = f"{line_number}.end"
        self.code_text.tag_add("current_line", start_index, end_index)
        self.code_text.see(start_index)

    def clear_highlight(self):
        self.code_text.tag_remove("current_line", "1.0", tk.END)

    def on_level_selected(self, event=None):
        selected_title = self.level_var.get().replace("✓ ", "")

        for index, lesson in enumerate(self.lessons):
            if lesson.title == selected_title:
                self.load_lesson(index)
                break

    def handle_find_path(self):
        self.stop_execution()

        start = self.current_lesson.start
        goal = self.current_lesson.goal_pos
        obstacles = self.obstacles

        if self.algorithm_var.get() == "BFS":
            result = bfs(start, goal, obstacles)
        else:
            result = astar(start, goal, obstacles)

        self.algorithm_path = result["path"]
        self.algorithm_visited = result["visited"]

        if result["success"]:
            self.executed_path = result["path"]
            self.robot = start
            self.draw_grid()
            self.log_console([
                f"Алгоритм: {result['name']}",
                "Путь найден.",
                f"Длина пути: {len(result['path']) - 1}",
                f"Проверено клеток: {len(result['visited'])}",
            ])
        else:
            self.executed_path = []
            self.draw_grid()
            self.log_console([
                f"Алгоритм: {result['name']}",
                "Путь не найден.",
                f"Проверено клеток: {len(result['visited'])}",
            ])

    def update_progress_label(self):
        self.progress_label.config(
            text=f"Пройдено: {len(self.completed_lessons)} / {len(self.lessons)}"
        )
        self.refresh_lesson_dropdown()

    def refresh_lesson_dropdown(self):
        lesson_titles = []
        for lesson in self.lessons:
            prefix = "✓ " if lesson.id in self.completed_lessons else ""
            lesson_titles.append(f"{prefix}{lesson.title}")

        self.level_dropdown["values"] = lesson_titles

    def reset_progress(self):
        self.completed_lessons.clear()
        save_progress(self.username, self.completed_lessons)
        update_module_progress(
            self.username,
            "basics",
            len(self.completed_lessons),
            len(self.lessons),
        )
        self.update_progress_label()
        self.level_var.set(self.current_lesson.title)
        self.solved = False
        self.update_status_badge()
        self.log_console(["Прогресс уроков сброшен."])

    
    
    def get_lesson_skill(self, lesson):
        title = lesson.title.lower()

        if "цикл" in title:
            return "цикл for"
        if "if" in title or "услов" in title:
            return "условие if"
        if "маршрут" in title:
            return "построение маршрута"
        return "базовые команды движения"