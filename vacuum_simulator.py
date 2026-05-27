import tkinter as tk
from tkinter import ttk
import random
from collections import deque
from module_progress import update_module_progress

CELL_SIZE = 42
GRID_W = 10
GRID_H = 8
DELAY = 220

BATTERY_FULL = 100
BATTERY_LOW_THRESHOLD = 20
BATTERY_PER_STEP = 1
CHARGE_PER_TICK = 4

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


class VacuumSimulatorFrame(tk.Frame):
    def __init__(self, parent, username=None, on_back=None):
        super().__init__(parent, bg=APP_BG)
        self.username = username
        self.on_back = on_back

        self.base = (0, 0)
        self.robot = self.base
        self.running = False
        self.job = None

        self.cleaning_mode = tk.StringVar(value="Умная уборка")

        self.obstacles = {
            (3, 1), (3, 2), (3, 3),
            (6, 4), (7, 4),
            (1, 6), (2, 6), (3, 6),
        }

        self.dirt = set()
        self.cleaned_cells = set()

        self.total_dirt = 0
        self.cleaned_count = 0
        self.steps_count = 0

        self.battery = BATTERY_FULL
        self.status = "ожидание"

        self.returning_to_base = False
        self.charging = False

        self.build_ui()

        if self.username:
            update_module_progress(self.username, "vacuum", 0, 1)

        self.reset_room()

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
        wrapper.grid_columnconfigure(1, weight=1)
        wrapper.grid_rowconfigure(2, weight=1)

        header = tk.Frame(wrapper, bg=PRIMARY)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        top_bar = tk.Frame(header, bg=PRIMARY)
        top_bar.pack(fill="x", padx=16, pady=(16, 8))

        if self.on_back:
            self.secondary_button(top_bar, "← Меню", self.on_back).pack(side="left", padx=(0, 10))

        tk.Label(
            top_bar,
            text="🧹 Практическая миссия",
            font=("Segoe UI", 22, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
        ).pack(side="left")

        tk.Label(
            header,
            text=(
                "Тема: автономная уборка помещения. "
                "Робот должен очистить все загрязнённые клетки, "
                "объехать препятствия, вернуться на базу и при необходимости зарядиться."
            ),
            font=("Segoe UI", 10),
            fg="#e0e7ff",
            bg=PRIMARY,
            wraplength=950,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        content = tk.Frame(wrapper, bg=APP_BG)
        content.grid(row=2, column=0, columnspan=2, sticky="nsew")
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        left = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(
            left,
            text="Миссия робота-помощника",
            font=("Segoe UI", 18, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=12, pady=(12, 4))

        tk.Label(
            left,
            text=(
                "Цель: убрать все загрязнённые клетки и вернуться на базу.\n"
                "Можно менять препятствия на карте и наблюдать, как робот принимает решения."
            ),
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=720,
        ).pack(anchor="w", padx=12, pady=(0, 8))

        self.canvas = tk.Canvas(
            left,
            width=GRID_W * CELL_SIZE,
            height=GRID_H * CELL_SIZE,
            bg="#dbeafe",
            highlightthickness=0,
        )
        self.canvas.pack(padx=12, pady=(0, 12))
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        right = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew")

        control = tk.LabelFrame(
            right,
            text="Управление",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        control.pack(fill="x", padx=10, pady=(10, 10))

        tk.Label(
            control,
            text="Режим уборки",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", pady=(0, 4))

        ttk.Combobox(
            control,
            textvariable=self.cleaning_mode,
            values=["Умная уборка", "Случайный", "Змейка"],
            state="readonly",
            font=("Segoe UI", 10),
        ).pack(fill="x", pady=(0, 8))

        self.primary_button(control, "▶ Старт", self.start_cleaning).pack(fill="x", pady=4)
        self.secondary_button(control, "■ Стоп", self.stop_cleaning).pack(fill="x", pady=4)
        self.secondary_button(control, "↺ Сброс", self.reset_room).pack(fill="x", pady=4)

        info = tk.LabelFrame(
            right,
            text="Статистика миссии",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        info.pack(fill="x", padx=10, pady=(0, 10))

        self.cleaned_label = tk.Label(
            info,
            text="Убрано: 0",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.cleaned_label.pack(anchor="w", pady=2)

        self.left_label = tk.Label(
            info,
            text="Осталось: 0",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.left_label.pack(anchor="w", pady=2)

        self.percent_label = tk.Label(
            info,
            text="Прогресс: 0%",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.percent_label.pack(anchor="w", pady=2)

        self.steps_label = tk.Label(
            info,
            text="Шагов: 0",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.steps_label.pack(anchor="w", pady=2)

        self.battery_label = tk.Label(
            info,
            text="Батарея: 100%",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.battery_label.pack(anchor="w", pady=2)

        self.status_label = tk.Label(
            info,
            text="Статус: ожидание",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.status_label.pack(anchor="w", pady=2)

        self.mission_label = tk.Label(
            info,
            text="Миссия: не начата",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg="#e2e8f0",
            padx=8,
            pady=6,
        )
        self.mission_label.pack(anchor="w", pady=(8, 2))

        study_box = tk.LabelFrame(
            right,
            text="Что изучаем",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        study_box.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(
            study_box,
            text=(
                "• автономное движение робота\n"
                "• объезд препятствий\n"
                "• возврат на базу\n"
                "• контроль заряда батареи\n"
                "• выполнение прикладной миссии"
            ),
            justify="left",
            anchor="w",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
        ).pack(fill="x")

        help_box = tk.LabelFrame(
            right,
            text="Подсказка",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        help_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        tk.Label(
            help_box,
            text=(
                "Клик по карте:\n"
                "• поставить или убрать препятствие\n\n"
                "Обозначения:\n"
                "• жёлтый — грязь\n"
                "• голубой — уже очищено\n"
                "• красный — препятствие\n"
                "• бирюзовый — база\n"
                "• синий — робот"
            ),
            justify="left",
            anchor="nw",
            font=("Segoe UI", 10),
            fg=WARNING,
            bg=CARD_BG,
        ).pack(fill="both", expand=True)

    def reset_room(self):
        self.stop_cleaning()

        self.robot = self.base
        self.dirt = set()
        self.cleaned_cells = set()

        self.total_dirt = 0
        self.cleaned_count = 0
        self.steps_count = 0

        self.battery = BATTERY_FULL
        self.status = "ожидание"

        self.returning_to_base = False
        self.charging = False

        for y in range(GRID_H):
            for x in range(GRID_W):
                pos = (x, y)
                if pos != self.base and pos not in self.obstacles:
                    if random.random() < 0.42:
                        self.dirt.add(pos)

        self.total_dirt = len(self.dirt)
        self.mission_label.config(text="Миссия: не начата", bg="#e2e8f0")
        self.update_stats("ожидание")
        self.draw_room()

    def on_canvas_click(self, event):
        if self.running:
            return

        x = event.x // CELL_SIZE
        y = event.y // CELL_SIZE
        pos = (x, y)

        if not (0 <= x < GRID_W and 0 <= y < GRID_H):
            return
        if pos == self.robot or pos == self.base:
            return

        if pos in self.obstacles:
            self.obstacles.remove(pos)
        else:
            self.obstacles.add(pos)
            self.dirt.discard(pos)
            self.cleaned_cells.discard(pos)

        self.total_dirt = self.cleaned_count + len(self.dirt)
        self.draw_room()
        self.update_stats("карта изменена")

    def draw_room(self):
        self.canvas.delete("all")

        for y in range(GRID_H):
            for x in range(GRID_W):
                x1 = x * CELL_SIZE
                y1 = y * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                pos = (x, y)
                fill = "#ffffff"
                outline = "#cbd5e1"
                text = ""
                text_color = TEXT

                if pos == self.base:
                    fill = "#99f6e4"
                    outline = "#14b8a6"
                    text = "⌂"

                if pos in self.cleaned_cells:
                    fill = "#bae6fd"
                    outline = "#38bdf8"

                if pos in self.dirt:
                    fill = "#fde68a"
                    outline = "#f59e0b"

                if pos in self.obstacles:
                    fill = "#fecaca"
                    outline = "#ef4444"

                if pos == self.robot:
                    fill = "#60a5fa"
                    outline = "#2563eb"
                    text = "🤖"
                    text_color = "white"

                self.canvas.create_rectangle(
                    x1 + 2, y1 + 2, x2 - 2, y2 - 2,
                    fill=fill, outline=outline, width=2
                )

                if text:
                    self.canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text=text,
                        font=("Segoe UI Emoji", 14, "bold"),
                        fill=text_color,
                    )

    def update_stats(self, status: str):
        percent = 0
        if self.total_dirt > 0:
            percent = int((self.cleaned_count / self.total_dirt) * 100)

        self.cleaned_label.config(text=f"Убрано: {self.cleaned_count}")
        self.left_label.config(text=f"Осталось: {len(self.dirt)}")
        self.percent_label.config(text=f"Прогресс: {percent}%")
        self.steps_label.config(text=f"Шагов: {self.steps_count}")
        self.battery_label.config(text=f"Батарея: {self.battery}%")
        self.status_label.config(text=f"Статус: {status}")

    def get_neighbors(self, pos):
        x, y = pos
        candidates = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1),
        ]
        result = []
        for nx, ny in candidates:
            np = (nx, ny)
            if 0 <= nx < GRID_W and 0 <= ny < GRID_H and np not in self.obstacles:
                result.append(np)
        return result

    def find_path(self, start, goal):
        queue = deque([start])
        came_from = {start: None}

        while queue:
            current = queue.popleft()
            if current == goal:
                break

            for neighbor in self.get_neighbors(current):
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    queue.append(neighbor)

        if goal not in came_from:
            return []

        path = []
        current = goal
        while current is not None:
            path.append(current)
            current = came_from[current]
        path.reverse()
        return path

    def pick_nearest_dirt(self):
        if not self.dirt:
            return None
        rx, ry = self.robot
        return min(self.dirt, key=lambda p: abs(p[0] - rx) + abs(p[1] - ry))

    def build_snake_order(self):
        order = []
        for y in range(GRID_H):
            xs = range(GRID_W) if y % 2 == 0 else range(GRID_W - 1, -1, -1)
            for x in xs:
                pos = (x, y)
                if pos not in self.obstacles:
                    order.append(pos)
        return order

    def snake_target(self):
        order = self.build_snake_order()
        if self.robot not in order:
            return None

        current_index = order.index(self.robot)

        for i in range(current_index + 1, len(order)):
            target = order[i]
            if target not in self.cleaned_cells and target not in self.obstacles:
                return target

        for i in range(0, current_index):
            target = order[i]
            if target not in self.cleaned_cells and target not in self.obstacles:
                return target

        return None

    def random_step(self):
        neighbors = self.get_neighbors(self.robot)
        if not neighbors:
            return self.robot
        return random.choice(neighbors)

    def move_robot_to(self, new_pos):
        if new_pos != self.robot:
            self.robot = new_pos
            self.steps_count += 1
            self.battery = max(0, self.battery - BATTERY_PER_STEP)

    def clean_current_cell(self):
        self.cleaned_cells.add(self.robot)
        if self.robot in self.dirt:
            self.dirt.remove(self.robot)
            self.cleaned_count += 1

    def start_cleaning(self):
        if self.running:
            return
        self.running = True
        self.mission_label.config(text="Миссия: выполняется", bg="#dbeafe")
        self.auto_step()

    def stop_cleaning(self):
        self.running = False
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None

    def auto_step(self):
        if not self.running:
            return

        self.clean_current_cell()

        if self.charging:
            self.battery = min(BATTERY_FULL, self.battery + CHARGE_PER_TICK)

            if self.battery >= 80 and self.dirt:
                self.charging = False
                self.returning_to_base = False
                self.draw_room()
                self.update_stats("возобновление уборки")
                self.job = self.after(DELAY, self.auto_step)
                return

            if not self.dirt and self.battery >= BATTERY_FULL:
                self.draw_room()
                self.update_stats("уборка завершена")
                self.mission_label.config(text="Миссия: выполнена", bg="#dcfce7")

                if self.username:
                    update_module_progress(self.username, "vacuum", 1, 1)

                self.running = False
                return

            self.draw_room()
            self.update_stats("зарядка")
            self.job = self.after(DELAY, self.auto_step)
            return

        if self.battery <= BATTERY_LOW_THRESHOLD and self.robot != self.base:
            self.returning_to_base = True

        if not self.dirt and self.robot != self.base:
            self.returning_to_base = True

        if self.returning_to_base:
            if self.robot == self.base:
                self.returning_to_base = False
                self.charging = True
                self.draw_room()
                self.update_stats("зарядка")
                self.job = self.after(DELAY, self.auto_step)
                return

            path_to_base = self.find_path(self.robot, self.base)
            if len(path_to_base) > 1:
                self.move_robot_to(path_to_base[1])
                self.draw_room()
                self.update_stats("возвращение на базу")
                self.job = self.after(DELAY, self.auto_step)
                return
            else:
                self.draw_room()
                self.update_stats("база недоступна")
                self.mission_label.config(text="Миссия: не завершена", bg="#fee2e2")
                self.running = False
                return

        if not self.dirt:
            self.returning_to_base = True
            self.draw_room()
            self.update_stats("возвращение на базу")
            self.job = self.after(DELAY, self.auto_step)
            return

        mode = self.cleaning_mode.get()

        if mode == "Умная уборка":
            target = self.pick_nearest_dirt()
            if target is not None:
                path = self.find_path(self.robot, target)
                if len(path) > 1:
                    self.move_robot_to(path[1])
                else:
                    self.dirt.discard(target)

        elif mode == "Случайный":
            self.move_robot_to(self.random_step())

        elif mode == "Змейка":
            target = self.snake_target()
            if target is not None:
                path = self.find_path(self.robot, target)
                if len(path) > 1:
                    self.move_robot_to(path[1])
                else:
                    self.cleaned_cells.add(target)
            else:
                self.returning_to_base = True

        self.draw_room()
        self.update_stats(f"уборка: {mode}")
        self.job = self.after(DELAY, self.auto_step)