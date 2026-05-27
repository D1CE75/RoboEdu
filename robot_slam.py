import tkinter as tk
from collections import deque
from module_progress import update_module_progress


GRID_W = 10
GRID_H = 8
CELL_SIZE = 52

UNKNOWN = -1
FREE = 0
WALL = 1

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
CONSOLE_BG = "#f8fafc"


class SimpleSLAM:
    def __init__(self, width, height, real_obstacles, start, goal=None):
        self.width = width
        self.height = height
        self.real_obstacles = set(real_obstacles)
        self.start = start
        self.goal = goal
        self.robot_pos = start
        self.known_map = [[UNKNOWN for _ in range(width)] for _ in range(height)]
        self.scan()

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_real_wall(self, x, y):
        if not self.in_bounds(x, y):
            return True
        return (x, y) in self.real_obstacles

    def scan(self):
        x, y = self.robot_pos
        cells = [
            (x, y),
            (x, y - 1),
            (x + 1, y),
            (x, y + 1),
            (x - 1, y),
        ]

        discovered = []
        for cx, cy in cells:
            if not self.in_bounds(cx, cy):
                continue

            if self.is_real_wall(cx, cy):
                if self.known_map[cy][cx] != WALL:
                    discovered.append((cx, cy, "wall"))
                self.known_map[cy][cx] = WALL
            else:
                if self.known_map[cy][cx] != FREE:
                    discovered.append((cx, cy, "free"))
                self.known_map[cy][cx] = FREE

        return discovered

    def move(self, dx, dy):
        x, y = self.robot_pos
        nx, ny = x + dx, y + dy

        if not self.in_bounds(nx, ny):
            return False, "Робот не может выйти за границы карты."

        if self.is_real_wall(nx, ny):
            self.scan()
            return False, "Впереди препятствие. Робот не может пройти."

        self.robot_pos = (nx, ny)
        self.scan()
        return True, f"Робот переместился в клетку ({nx}, {ny})."

    def get_neighbors_known_free(self, pos):
        x, y = pos
        candidates = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1),
        ]
        result = []
        for nx, ny in candidates:
            if self.in_bounds(nx, ny) and self.known_map[ny][nx] == FREE:
                result.append((nx, ny))
        return result

    def find_path_to_nearest_unknown_frontier(self):
        start = self.robot_pos
        queue = deque([start])
        came_from = {start: None}

        while queue:
            current = queue.popleft()
            cx, cy = current

            unknown_nearby = False
            for nx, ny in [(cx, cy - 1), (cx + 1, cy), (cx, cy + 1), (cx - 1, cy)]:
                if self.in_bounds(nx, ny) and self.known_map[ny][nx] == UNKNOWN:
                    unknown_nearby = True
                    break

            if unknown_nearby:
                return self.reconstruct_path(came_from, current)

            for neighbor in self.get_neighbors_known_free(current):
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    queue.append(neighbor)

        return []

    def reconstruct_path(self, came_from, goal):
        if goal not in came_from:
            return []
        path = []
        current = goal
        while current is not None:
            path.append(current)
            current = came_from[current]
        path.reverse()
        return path


class RobotSLAMFrame(tk.Frame):
    def __init__(self, parent, username=None, on_back=None):
        super().__init__(parent, bg=APP_BG)
        self.username = username
        self.on_back = on_back

        self.real_obstacles = {
            (2, 1), (2, 2), (2, 3),
            (5, 1), (6, 1),
            (4, 4), (4, 5), (4, 6),
            (7, 3), (8, 3),
        }
        self.start = (1, 6)
        self.goal = (8, 1)

        self.auto_path = []
        self.build_ui()
        if self.username:
            update_module_progress(self.username, "slam", 0, 1)
        self.reset_world()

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
            text="🗺 Простой SLAM",
            font=("Segoe UI", 22, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
        ).pack(side="left")

        tk.Label(
            header,
            text="Учебный модуль по простому SLAM: робот исследует неизвестную карту, обнаруживает препятствия и постепенно строит карту окружающей среды.",
            font=("Segoe UI", 10),
            fg="#e0e7ff",
            bg=PRIMARY,
            wraplength=980,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        controls = tk.Frame(wrapper, bg=APP_BG)
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        self.primary_button(controls, "Сканировать", self.handle_scan).pack(side="left", padx=4)
        self.primary_button(controls, "Автошаг", self.handle_auto_step).pack(side="left", padx=4)
        self.secondary_button(controls, "Сброс", self.reset_world).pack(side="left", padx=4)

        content = tk.Frame(wrapper, bg=APP_BG)
        content.grid(row=2, column=0, columnspan=2, sticky="nsew")
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        left = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(
            left,
            text="Карта, построенная роботом",
            font=("Segoe UI", 18, "bold"),
            fg=TEXT,
            bg=CARD_BG,
        ).pack(anchor="w", padx=12, pady=(12, 4))

        tk.Label(
            left,
            text="Серые клетки — неизвестно, белые — свободно, красные — обнаруженные препятствия.",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            wraplength=600,
            justify="left",
        ).pack(anchor="w", padx=12, pady=(0, 8))

        self.canvas = tk.Canvas(
            left,
            width=GRID_W * CELL_SIZE,
            height=GRID_H * CELL_SIZE,
            bg="#dbeafe",
            highlightthickness=0,
        )
        self.canvas.pack(padx=12, pady=(0, 10))

        legend = tk.Frame(left, bg=CARD_BG)
        legend.pack(fill="x", padx=12, pady=(0, 12))

        for label in ["🤖 Робот", "S Старт", "🏁 Цель", "⬜ Свободно", "🟥 Стена", "⬛ Неизвестно"]:
            tk.Label(
                legend,
                text=label,
                bg="#eef2ff",
                fg=TEXT,
                font=("Segoe UI", 9, "bold"),
                padx=8,
                pady=5,
            ).pack(side="left", padx=3)

        right = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(2, weight=1)

        info_box = tk.LabelFrame(
            right,
            text="Информация",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        info_box.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 8))

        self.position_label = tk.Label(info_box, text="", font=("Segoe UI", 10), fg=TEXT, bg=CARD_BG)
        self.position_label.pack(anchor="w", pady=2)

        self.known_label = tk.Label(info_box, text="", font=("Segoe UI", 10), fg=TEXT, bg=CARD_BG)
        self.known_label.pack(anchor="w", pady=2)

        self.status_label = tk.Label(
            info_box,
            text="Статус: ожидание",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg="#e2e8f0",
            padx=8,
            pady=6,
        )
        self.status_label.pack(anchor="w", pady=(8, 0))

        move_box = tk.LabelFrame(
            right,
            text="Ручное управление",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        move_box.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))

        arrows = tk.Frame(move_box, bg=CARD_BG)
        arrows.pack()

        self.secondary_button(arrows, "↑", lambda: self.move_robot(0, -1)).grid(row=0, column=1, padx=4, pady=4)
        self.secondary_button(arrows, "←", lambda: self.move_robot(-1, 0)).grid(row=1, column=0, padx=4, pady=4)
        self.secondary_button(arrows, "↓", lambda: self.move_robot(0, 1)).grid(row=1, column=1, padx=4, pady=4)
        self.secondary_button(arrows, "→", lambda: self.move_robot(1, 0)).grid(row=1, column=2, padx=4, pady=4)

        console_box = tk.LabelFrame(
            right,
            text="Подсказки и консоль",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        console_box.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        console_box.grid_columnconfigure(0, weight=1)
        console_box.grid_rowconfigure(1, weight=1)

        tk.Label(
            console_box,
            text=(
                "Как работает простой SLAM:\n"
                "• робот знает только свою текущую позицию\n"
                "• после сканирования он открывает соседние клетки\n"
                "• по мере движения карта постепенно строится\n"
                "• автошаг ведёт робота к ближайшей неизвестной области"
            ),
            font=("Segoe UI", 10),
            fg=WARNING,
            bg=CARD_BG,
            justify="left",
            wraplength=340,
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.console_text = tk.Text(
            console_box,
            height=12,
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
        self.console_text.grid(row=1, column=0, sticky="nsew")

    def reset_world(self):
        self.slam = SimpleSLAM(GRID_W, GRID_H, self.real_obstacles, self.start, self.goal)
        self.auto_path = []
        self.completed = False
        self.log_console([
            "Модуль SLAM загружен.",
            "Робот знает только стартовую область.",
            "Используй кнопки движения, сканирование или автошаг.",
        ])
        self.update_info("ожидание")
        self.draw_grid()

    def log_console(self, lines):
        self.console_text.config(state="normal")
        self.console_text.delete("1.0", tk.END)
        self.console_text.insert(tk.END, "\n".join(lines))
        self.console_text.config(state="disabled")

    def append_console(self, line):
        self.console_text.config(state="normal")
        current = self.console_text.get("1.0", tk.END).strip()
        if current:
            self.console_text.insert(tk.END, "\n" + line)
        else:
            self.console_text.insert(tk.END, line)
        self.console_text.config(state="disabled")

    def count_known_cells(self):
        count = 0
        for row in self.slam.known_map:
            for cell in row:
                if cell != UNKNOWN:
                    count += 1
        return count

    def update_info(self, status):
        x, y = self.slam.robot_pos
        self.position_label.config(text=f"Позиция робота: ({x}, {y})")
        self.known_label.config(text=f"Известно клеток: {self.count_known_cells()} из {GRID_W * GRID_H}")
        self.status_label.config(text=f"Статус: {status}")

    def draw_grid(self):
        self.canvas.delete("all")

        for y in range(GRID_H):
            for x in range(GRID_W):
                x1 = x * CELL_SIZE
                y1 = y * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                value = self.slam.known_map[y][x]
                fill = "#64748b"
                outline = "#cbd5e1"
                text = ""
                text_color = TEXT

                if value == FREE:
                    fill = "#ffffff"
                    outline = "#cbd5e1"
                elif value == WALL:
                    fill = "#fecaca"
                    outline = "#ef4444"

                pos = (x, y)

                if pos == self.start:
                    fill = "#fde68a"
                    outline = "#f59e0b"
                    text = "S"

                if pos == self.goal:
                    if value != UNKNOWN:
                        fill = "#bbf7d0"
                        outline = "#22c55e"
                        text = "🏁"

                if pos == self.slam.robot_pos:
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
                        fill=text_color,
                        font=("Segoe UI Emoji", 15, "bold"),
                    )

    def handle_scan(self):
        discovered = self.slam.scan()
        if discovered:
            self.append_console(f"Сканирование: открыто новых клеток — {len(discovered)}.")
        else:
            self.append_console("Сканирование: новых клеток не найдено.")
        self.update_info("сканирование")
        self.draw_grid()

    def move_robot(self, dx, dy):
        ok, message = self.slam.move(dx, dy)
        self.append_console(message)

        if self.slam.robot_pos == self.goal and not self.completed:
            self.completed = True
            self.append_console("🎉 Робот достиг цели на исследованной карте.")
            self.append_console("✅ Модуль «Простой SLAM» пройден.")
            self.append_console("🌟 Отличная работа!")

            if self.username:
                update_module_progress(self.username, "slam", 1, 1)

        if self.completed:
            self.update_info("модуль пройден")
        else:
            self.update_info("движение" if ok else "ошибка движения")

        self.draw_grid()

    def handle_auto_step(self):
        if self.completed:
            self.append_console("Модуль уже пройден.")
            return

        path = self.slam.find_path_to_nearest_unknown_frontier()

        if len(path) <= 1:
            self.append_console("Неизвестных доступных областей больше нет.")
            self.update_info("исследование завершено")
            self.draw_grid()
            return

        next_pos = path[1]
        cx, cy = self.slam.robot_pos
        nx, ny = next_pos
        dx = nx - cx
        dy = ny - cy

        self.move_robot(dx, dy)

        if not self.completed:
            self.update_info("автоисследование")