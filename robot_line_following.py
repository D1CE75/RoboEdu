import tkinter as tk
from tkinter import ttk
from module_progress import update_module_progress

GRID_W = 12
GRID_H = 8
CELL_SIZE = 52
DELAY_MS = 220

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


LINE_MAPS = [
    {
        "id": 1,
        "title": "Трасса 1: Прямая и поворот",
        "description": "Робот должен двигаться по линии и пройти простой поворот.",
        "line_cells": [
            (1, 6), (2, 6), (3, 6), (4, 6),
            (5, 6), (6, 6),
            (6, 5), (6, 4), (6, 3),
            (7, 3), (8, 3), (9, 3),
        ],
        "start": (1, 6),
        "goal": (9, 3),
        "direction": "right",
    },
    {
        "id": 2,
        "title": "Трасса 2: S-образный маршрут",
        "description": "Робот следует по более сложной изогнутой линии.",
        "line_cells": [
            (1, 6), (2, 6), (3, 6),
            (3, 5), (3, 4),
            (4, 4), (5, 4), (6, 4),
            (6, 5), (6, 6),
            (7, 6), (8, 6), (9, 6),
        ],
        "start": (1, 6),
        "goal": (9, 6),
        "direction": "right",
    },
    {
        "id": 3,
        "title": "Трасса 3: Сложный маршрут",
        "description": "Робот проходит трассу с несколькими поворотами и длинным маршрутом.",
        "line_cells": [
            (1, 6), (2, 6), (3, 6),
            (3, 5), (3, 4),
            (4, 4), (5, 4), (6, 4),
            (6, 3), (6, 2),
            (7, 2), (8, 2),
            (8, 3), (8, 4), (8, 5),
            (9, 5), (10, 5),
        ],
        "start": (1, 6),
        "goal": (10, 5),
        "direction": "right",
    },
]


class LineFollowingSimulator:
    DIRECTIONS = ["up", "right", "down", "left"]

    def __init__(self, map_data):
        self.map_data = map_data
        self.line_cells = set(map_data["line_cells"])

    def direction_delta(self, direction):
        if direction == "up":
            return (0, -1)
        if direction == "right":
            return (1, 0)
        if direction == "down":
            return (0, 1)
        return (-1, 0)

    def turn_left(self, direction):
        idx = self.DIRECTIONS.index(direction)
        return self.DIRECTIONS[(idx - 1) % 4]

    def turn_right(self, direction):
        idx = self.DIRECTIONS.index(direction)
        return self.DIRECTIONS[(idx + 1) % 4]

    def sensor_position(self, robot_pos, sensor_side, direction):
        x, y = robot_pos

        if direction == "up":
            if sensor_side == "left":
                return (x - 1, y)
            if sensor_side == "center":
                return (x, y - 1)
            return (x + 1, y)

        if direction == "right":
            if sensor_side == "left":
                return (x, y - 1)
            if sensor_side == "center":
                return (x + 1, y)
            return (x, y + 1)

        if direction == "down":
            if sensor_side == "left":
                return (x + 1, y)
            if sensor_side == "center":
                return (x, y + 1)
            return (x - 1, y)

        if sensor_side == "left":
            return (x, y + 1)
        if sensor_side == "center":
            return (x - 1, y)
        return (x, y - 1)

    def sensor_detects_line(self, robot_pos, direction, sensor_side):
        pos = self.sensor_position(robot_pos, direction=direction, sensor_side=sensor_side)
        return pos in self.line_cells

    def get_sensor_state(self, robot_pos, direction):
        return {
            "left": self.sensor_detects_line(robot_pos, direction, "left"),
            "center": self.sensor_detects_line(robot_pos, direction, "center"),
            "right": self.sensor_detects_line(robot_pos, direction, "right"),
        }

    def move_forward(self, robot_pos, direction):
        dx, dy = self.direction_delta(direction)
        return (robot_pos[0] + dx, robot_pos[1] + dy)

    def auto_step(self, robot_pos, direction):
        sensors = self.get_sensor_state(robot_pos, direction)

        if sensors["center"]:
            next_dir = direction
        elif sensors["left"]:
            next_dir = self.turn_left(direction)
        elif sensors["right"]:
            next_dir = self.turn_right(direction)
        else:
            next_dir = direction

        next_pos = self.move_forward(robot_pos, next_dir)
        return next_pos, next_dir, sensors


class RobotLineFollowingFrame(tk.Frame):
    def __init__(self, parent, username=None, on_back=None):
        super().__init__(parent, bg=APP_BG)
        self.username = username
        self.on_back = on_back

        self.maps = LINE_MAPS
        self.current_map_index = 0
        self.current_map = self.maps[0]

        self.map_var = tk.StringVar(value=self.current_map["title"])

        self.robot_pos = self.current_map["start"]
        self.robot_dir = self.current_map["direction"]

        self.running = False
        self.animation_job = None
        self.steps_count = 0
        self.visited = []
        self.last_sensor_state = {"left": False, "center": False, "right": False}

        self.build_ui()
        if self.username:
            update_module_progress(self.username, "line", 0, 1)

        self.load_map(0)
        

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
       

        header = tk.Frame(self, bg=PRIMARY)
        header.pack(fill="x", padx=14, pady=(10, 6))

        top_bar = tk.Frame(header, bg=PRIMARY)
        top_bar.pack(fill="x", padx=16, pady=(16, 8))

        if self.on_back:
            self.secondary_button(top_bar, "← Меню", self.on_back).pack(side="left", padx=(0, 10))

        tk.Label(
            top_bar,
            text="🛣 Движение по линии",
            font=("Segoe UI", 22, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
        ).pack(side="left")

        tk.Label(
            header,
            text="Изучай, как мобильный робот использует датчики линии и удерживается на траектории.",
            font=("Segoe UI", 10),
            fg="#e0e7ff",
            bg=PRIMARY,
            wraplength=950,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        wrapper = tk.Frame(self, bg=APP_BG)
        wrapper.pack(fill="both", expand=True, padx=14, pady=14)
        wrapper.grid_columnconfigure(0, weight=3)
        wrapper.grid_columnconfigure(1, weight=2)
        wrapper.grid_rowconfigure(2, weight=1)

        controls = tk.Frame(wrapper, bg=APP_BG)
        controls.pack(fill="x", pady=(0, 8))

        tk.Label(
            controls,
            text="Трасса:",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=APP_BG,
        ).pack(side="left", padx=(0, 8))

        self.map_dropdown = ttk.Combobox(
            controls,
            textvariable=self.map_var,
            state="readonly",
            width=28,
            font=("Segoe UI", 10),
            values=[map_data["title"] for map_data in self.maps],
        )
        self.map_dropdown.pack(side="left", padx=(0, 12))
        self.map_dropdown.bind("<<ComboboxSelected>>", self.on_map_selected)

        self.primary_button(controls, "▶ Запуск", self.start_simulation).pack(side="left", padx=4)
        self.secondary_button(controls, "■ Стоп", self.stop_simulation).pack(side="left", padx=4)
        self.secondary_button(controls, "↺ Сброс", self.reset_robot).pack(side="left", padx=4)

        content = tk.Frame(wrapper, bg=APP_BG)
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        left = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.title_label = tk.Label(
            left,
            text="",
            font=("Segoe UI", 18, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.title_label.pack(anchor="w", padx=12, pady=(12, 4))

        self.desc_label = tk.Label(
            left,
            text="",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=560,
        )
        self.desc_label.pack(anchor="w", padx=12, pady=(0, 8))

        self.canvas = tk.Canvas(
            left,
            width=GRID_W * CELL_SIZE,
            height=GRID_H * CELL_SIZE,
            bg="#dbeafe",
            highlightthickness=0,
        )
        self.canvas.pack(padx=12, pady=(0, 12))

        right = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew")

        theory_box = tk.LabelFrame(
            right,
            text="Как это работает",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        theory_box.pack(fill="x", padx=10, pady=(10, 8))

        self.theory_label = tk.Label(
            theory_box,
            text=(
                "Робот использует 3 датчика линии:\n"
                "• левый\n"
                "• центральный\n"
                "• правый\n\n"
                "Если центральный датчик видит линию — робот едет прямо.\n"
                "Если линию видит левый датчик — робот поворачивает влево.\n"
                "Если линию видит правый датчик — робот поворачивает вправо.\n"
                "Если ни один датчик не видит линию — робот потерял трассу."
            ),
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=360,
        )
        self.theory_label.pack(anchor="w")

        stats_box = tk.LabelFrame(
            right,
            text="Состояние робота",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        stats_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.steps_label = tk.Label(
            stats_box,
            text="Шагов: 0",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.steps_label.pack(anchor="w", pady=3)

        self.left_sensor_label = tk.Label(
            stats_box,
            text="Левый датчик: False",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.left_sensor_label.pack(anchor="w", pady=3)

        self.center_sensor_label = tk.Label(
            stats_box,
            text="Центральный датчик: False",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.center_sensor_label.pack(anchor="w", pady=3)

        self.right_sensor_label = tk.Label(
            stats_box,
            text="Правый датчик: False",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.right_sensor_label.pack(anchor="w", pady=3)

        self.status_label = tk.Label(
            stats_box,
            text="Статус: ожидание",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg="#e2e8f0",
            padx=8,
            pady=6,
        )
        self.status_label.pack(anchor="w", pady=(8, 3))

        self.legend_label = tk.Label(
            stats_box,
            text=(
                "Обозначения:\n"
                "• белые клетки — поле\n"
                "• тёмные клетки — линия\n"
                "• S — старт\n"
                "• 🏁 — цель\n"
                "• синий — робот"
            ),
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
            justify="left",
        )
        self.legend_label.pack(anchor="w", pady=(12, 0))

    def load_map(self, index):
        self.stop_simulation()
        self.current_map_index = index
        self.current_map = self.maps[index]
        self.title_label.config(text=self.current_map["title"])
        self.desc_label.config(text=self.current_map["description"])
        self.map_var.set(self.current_map["title"])
        self.reset_robot()

    def reset_robot(self):
        self.stop_simulation()
        self.robot_pos = self.current_map["start"]
        self.robot_dir = self.current_map["direction"]
        self.steps_count = 0
        self.visited = [self.robot_pos]
        self.last_sensor_state = {"left": False, "center": False, "right": False}
        self.update_sensor_labels()
        self.steps_label.config(text="Шагов: 0")
        self.status_label.config(text="Статус: ожидание", bg="#e2e8f0")
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")
        line_cells = set(self.current_map["line_cells"])
        start = self.current_map["start"]
        goal = self.current_map["goal"]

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

                if pos in line_cells:
                    fill = "#334155"
                    outline = "#0f172a"
                    text_color = "white"

                if pos == start:
                    fill = "#fde68a"
                    outline = "#f59e0b"
                    text = "S"

                if pos == goal:
                    fill = "#bbf7d0"
                    outline = "#22c55e"
                    text = "🏁"

                if pos == self.robot_pos:
                    fill = "#60a5fa"
                    outline = "#2563eb"
                    text = self.direction_icon(self.robot_dir)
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
                        font=("Segoe UI Emoji", 16, "bold"),
                    )

        self.draw_sensors()

    def draw_sensors(self):
        simulator = LineFollowingSimulator(self.current_map)

        colors = {
            True: SUCCESS,
            False: "#94a3b8",
        }

        sensor_positions = {
            "left": simulator.sensor_position(self.robot_pos, "left", self.robot_dir),
            "center": simulator.sensor_position(self.robot_pos, "center", self.robot_dir),
            "right": simulator.sensor_position(self.robot_pos, "right", self.robot_dir),
        }

        for key, pos in sensor_positions.items():
            x, y = pos
            if 0 <= x < GRID_W and 0 <= y < GRID_H:
                x1 = x * CELL_SIZE + CELL_SIZE / 2
                y1 = y * CELL_SIZE + CELL_SIZE / 2
                active = self.last_sensor_state.get(key, False)

                self.canvas.create_oval(
                    x1 - 8, y1 - 8,
                    x1 + 8, y1 + 8,
                    fill=colors[active],
                    outline="white",
                    width=2,
                )

    def direction_icon(self, direction):
        icons = {
            "up": "↑",
            "right": "→",
            "down": "↓",
            "left": "←",
        }
        return icons.get(direction, "→")

    def update_sensor_labels(self):
        self.left_sensor_label.config(
            text=f"Левый датчик: {self.last_sensor_state['left']}"
        )
        self.center_sensor_label.config(
            text=f"Центральный датчик: {self.last_sensor_state['center']}"
        )
        self.right_sensor_label.config(
            text=f"Правый датчик: {self.last_sensor_state['right']}"
        )

    def start_simulation(self):
        if self.running:
            return
        self.running = True
        self.status_label.config(text="Статус: движение по линии", bg="#dbeafe")
        self.run_step()

    def run_step(self):
        if not self.running:
            return

        simulator = LineFollowingSimulator(self.current_map)
        next_pos, next_dir, sensors = simulator.auto_step(self.robot_pos, self.robot_dir)

        self.last_sensor_state = sensors
        self.update_sensor_labels()

        if not sensors["left"] and not sensors["center"] and not sensors["right"]:
            self.status_label.config(text="Статус: линия потеряна", bg="#fee2e2")
            self.running = False
            self.draw_grid()
            return

        if not (0 <= next_pos[0] < GRID_W and 0 <= next_pos[1] < GRID_H):
            self.status_label.config(text="Статус: робот сошёл с поля", bg="#fee2e2")
            self.running = False
            self.draw_grid()
            return

        self.robot_pos = next_pos
        self.robot_dir = next_dir
        self.steps_count += 1
        self.steps_label.config(text=f"Шагов: {self.steps_count}")
        self.visited.append(self.robot_pos)

        self.draw_grid()

        if self.robot_pos == self.current_map["goal"]:
            self.status_label.config(text="Статус: модуль пройден", bg="#dcfce7")

            if self.username:
                update_module_progress(self.username, "line", 1, 1)

            self.running = False
            return

        if self.steps_count > 80:
            self.status_label.config(text="Статус: слишком много шагов", bg="#fef3c7")
            self.running = False
            return

        self.animation_job = self.after(DELAY_MS, self.run_step)

    def stop_simulation(self):
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
        self.running = False

    def on_map_selected(self, event=None):
        selected = self.map_var.get()
        for index, map_data in enumerate(self.maps):
            if map_data["title"] == selected:
                self.load_map(index)
                break