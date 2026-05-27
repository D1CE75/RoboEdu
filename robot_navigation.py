import heapq
import tkinter as tk
from tkinter import ttk
from module_progress import update_module_progress

GRID_SIZE = 10
CELL_SIZE = 48
ANIMATION_DELAY_MS = 120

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


NAVIGATION_MAPS = [
    {
        "id": 1,
        "title": "Карта 1: Простой маршрут",
        "description": "На этой карте можно сравнить, как BFS и A* находят путь к цели.",
        "start": (1, 8),
        "goal": (8, 1),
        "obstacles": [
            (3, 7), (3, 6), (3, 5), (3, 4),
            (4, 4), (5, 4), (6, 4),
            (6, 5), (6, 6), (6, 7),
        ],
    },
    {
        "id": 2,
        "title": "Карта 2: Узкие проходы",
        "description": "На этой карте путь до цели проходит через более узкие участки.",
        "start": (1, 8),
        "goal": (8, 1),
        "obstacles": [
            (2, 2), (3, 2), (4, 2), (5, 2),
            (5, 3), (5, 4), (5, 5),
            (2, 6), (3, 6), (4, 6), (5, 6),
            (7, 3), (7, 4), (7, 5), (7, 6),
        ],
    },
    {
        "id": 3,
        "title": "Карта 3: Лабиринт",
        "description": "Сложная карта для более заметного сравнения работы BFS и A*.",
        "start": (1, 8),
        "goal": (8, 1),
        "obstacles": [
            (2, 1), (2, 2), (2, 3), (2, 4),
            (3, 4), (4, 4), (5, 4),
            (5, 1), (5, 2), (5, 3),
            (6, 6), (7, 6), (8, 6),
            (7, 2), (7, 3), (7, 4),
        ],
    },
]


class NavigationAlgorithms:
    def __init__(self, grid_size, obstacles):
        self.grid_size = grid_size
        self.obstacles = set(obstacles)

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
            if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                if (nx, ny) not in self.obstacles:
                    result.append((nx, ny))
        return result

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

    def bfs(self, start, goal):
        from collections import deque

        queue = deque([start])
        came_from = {start: None}
        visited_order = []

        while queue:
            current = queue.popleft()
            visited_order.append(current)

            if current == goal:
                break

            for neighbor in self.get_neighbors(current):
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    queue.append(neighbor)

        path = self.reconstruct_path(came_from, goal)
        return {
            "visited_order": visited_order,
            "path": path,
            "found": goal in came_from,
            "name": "BFS",
        }

    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def astar(self, start, goal):
        open_heap = []
        heapq.heappush(open_heap, (0, start))

        came_from = {start: None}
        g_score = {start: 0}
        visited_order = []
        closed = set()

        while open_heap:
            _, current = heapq.heappop(open_heap)

            if current in closed:
                continue

            closed.add(current)
            visited_order.append(current)

            if current == goal:
                break

            for neighbor in self.get_neighbors(current):
                tentative_g = g_score[current] + 1

                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self.heuristic(neighbor, goal)
                    heapq.heappush(open_heap, (f_score, neighbor))
                    came_from[neighbor] = current

        path = self.reconstruct_path(came_from, goal)
        return {
            "visited_order": visited_order,
            "path": path,
            "found": goal in came_from,
            "name": "A*",
        }


class RobotNavigationFrame(tk.Frame):
    def __init__(self, parent, username=None, on_back=None):
        super().__init__(parent, bg=APP_BG)
        self.username = username
        self.on_back = on_back
        

        self.maps = NAVIGATION_MAPS
        self.current_map_index = 0
        self.current_map = self.maps[0]

        self.algorithm_var = tk.StringVar(value="BFS")
        self.map_var = tk.StringVar(value=self.current_map["title"])

        self.visited_cells = []
        self.path_cells = []
        self.animation_job = None
        self.running = False

        self.build_ui()
        if self.username:
            update_module_progress(self.username, "navigation", 0, 1)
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
            text="🧭 Навигация и алгоритмы",
            font=("Segoe UI", 22, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
        ).pack(side="left")

        tk.Label(
            header,
            text="Сравнивай алгоритмы BFS и A* и смотри, как робот строит путь к цели.",
            font=("Segoe UI", 10),
            fg="#e0e7ff",
            bg=PRIMARY,
            wraplength=950,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        controls = tk.Frame(wrapper, bg=APP_BG)
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        tk.Label(
            controls,
            text="Карта:",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=APP_BG,
        ).pack(side="left", padx=(0, 8))

        self.map_dropdown = ttk.Combobox(
            controls,
            textvariable=self.map_var,
            state="readonly",
            width=26,
            font=("Segoe UI", 10),
            values=[map_data["title"] for map_data in self.maps],
        )
        self.map_dropdown.pack(side="left", padx=(0, 12))
        self.map_dropdown.bind("<<ComboboxSelected>>", self.on_map_selected)

        tk.Label(
            controls,
            text="Алгоритм:",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=APP_BG,
        ).pack(side="left", padx=(0, 8))

        self.algorithm_dropdown = ttk.Combobox(
            controls,
            textvariable=self.algorithm_var,
            state="readonly",
            width=10,
            font=("Segoe UI", 10),
            values=["BFS", "A*"],
        )
        self.algorithm_dropdown.pack(side="left", padx=(0, 12))

        self.primary_button(controls, "▶ Запуск", self.run_algorithm).pack(side="left", padx=4)
        self.primary_button(controls, "⇄ Сравнить", self.compare_algorithms).pack(side="left", padx=4)
        self.secondary_button(controls, "■ Стоп", self.stop_animation).pack(side="left", padx=4)
        self.secondary_button(controls, "↺ Сброс", self.reset_view).pack(side="left", padx=4)

        content = tk.Frame(wrapper, bg=APP_BG)
        content.grid(row=2, column=0, columnspan=2, sticky="nsew")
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
            width=GRID_SIZE * CELL_SIZE,
            height=GRID_SIZE * CELL_SIZE,
            bg="#dbeafe",
            highlightthickness=0,
        )
        self.canvas.pack(padx=12, pady=(0, 12))

        right = tk.Frame(content, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew")

        theory_box = tk.LabelFrame(
            right,
            text="Объяснение",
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
            text="",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=360,
        )
        self.theory_label.pack(anchor="w")

        stats_box = tk.LabelFrame(
            right,
            text="Статистика",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            padx=10,
            pady=10,
            labelanchor="n",
        )
        stats_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.algorithm_label = tk.Label(
            stats_box,
            text="Алгоритм: -",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.algorithm_label.pack(anchor="w", pady=3)

        self.visited_label = tk.Label(
            stats_box,
            text="Просмотрено клеток: 0",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.visited_label.pack(anchor="w", pady=3)

        self.path_label = tk.Label(
            stats_box,
            text="Длина пути: 0",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
        )
        self.path_label.pack(anchor="w", pady=3)

        self.result_label = tk.Label(
            stats_box,
            text="Результат: ожидание",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg="#e2e8f0",
            padx=8,
            pady=6,
        )
        self.result_label.pack(anchor="w", pady=(8, 3))

        self.compare_title_label = tk.Label(
            stats_box,
            text="Сравнение: -",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=CARD_BG,
            justify="left",
        )
        self.compare_title_label.pack(anchor="w", pady=(12, 4))

        self.compare_label = tk.Label(
            stats_box,
            text="",
            font=("Segoe UI", 10),
            fg=SUBTEXT,
            bg=CARD_BG,
            justify="left",
            wraplength=340,
        )
        self.compare_label.pack(anchor="w", pady=(0, 8))

        self.legend_label = tk.Label(
            stats_box,
            text=(
                "Обозначения:\n"
                "• S — старт\n"
                "• 🏁 — цель\n"
                "• красный — препятствие\n"
                "• серый — просмотренные клетки\n"
                "• голубой — итоговый путь"
            ),
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=CARD_BG,
            justify="left",
        )
        self.legend_label.pack(anchor="w", pady=(12, 0))

    def load_map(self, index):
        self.stop_animation()
        self.current_map_index = index
        self.current_map = self.maps[index]
        self.map_var.set(self.current_map["title"])

        self.title_label.config(text=self.current_map["title"])
        self.desc_label.config(text=self.current_map["description"])
        self.theory_label.config(
            text=(
                "BFS ищет путь волной и постепенно проверяет соседние клетки.\n\n"
                "A* использует оценку расстояния до цели и обычно работает более направленно."
            )
        )

        self.reset_view()

    def reset_view(self):
        self.stop_animation()
        self.visited_cells = []
        self.path_cells = []
        self.algorithm_label.config(text="Алгоритм: -")
        self.visited_label.config(text="Просмотрено клеток: 0")
        self.path_label.config(text="Длина пути: 0")
        self.result_label.config(text="Результат: ожидание")
        self.compare_title_label.config(text="Сравнение: -")
        self.compare_label.config(text="")
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")

        start = self.current_map["start"]
        goal = self.current_map["goal"]
        obstacles = set(self.current_map["obstacles"])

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
                pos = (x, y)

                if pos in self.visited_cells:
                    fill = "#e2e8f0"
                    outline = "#94a3b8"

                if pos in self.path_cells:
                    fill = "#bae6fd"
                    outline = "#38bdf8"

                if pos in obstacles:
                    fill = "#fecaca"
                    outline = "#ef4444"

                if pos == start:
                    fill = "#fde68a"
                    outline = "#f59e0b"
                    text = "S"

                if pos == goal:
                    fill = "#bbf7d0"
                    outline = "#22c55e"
                    text = "🏁"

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

    def run_algorithm(self):
        self.stop_animation()
        self.visited_cells = []
        self.path_cells = []

        start = self.current_map["start"]
        goal = self.current_map["goal"]
        obstacles = self.current_map["obstacles"]

        algorithms = NavigationAlgorithms(GRID_SIZE, obstacles)
        algorithm_name = self.algorithm_var.get()

        if algorithm_name == "BFS":
            result = algorithms.bfs(start, goal)
        else:
            result = algorithms.astar(start, goal)

        self.algorithm_label.config(text=f"Алгоритм: {algorithm_name}")
        self.animate_result(result, algorithm_name)

    def animate_result(self, result, algorithm_name):
        self.running = True
        visited_order = result["visited_order"]
        path = result["path"]

        def step(index):
            if index < len(visited_order):
                self.visited_cells.append(visited_order[index])
                self.visited_label.config(
                    text=f"Просмотрено клеток: {len(self.visited_cells)}"
                )
                self.draw_grid()
                self.animation_job = self.after(
                    ANIMATION_DELAY_MS,
                    lambda: step(index + 1)
                )
            else:
                self.path_cells = path
                self.path_label.config(text=f"Длина пути: {len(path)}")
                if result["found"]:
                    self.result_label.config(
                        text="Результат: модуль пройден",
                        bg="#dcfce7",
                    )

                    if self.username:
                        update_module_progress(self.username, "navigation", 1, 1)
                else:
                    self.result_label.config(
                        text=f"Результат: путь не найден ({algorithm_name})",
                        bg="#fee2e2",
                    )
                self.draw_grid()
                self.running = False

        step(0)

    def compare_algorithms(self):
        self.stop_animation()
        self.visited_cells = []
        self.path_cells = []
        self.draw_grid()

        start = self.current_map["start"]
        goal = self.current_map["goal"]
        obstacles = self.current_map["obstacles"]

        algorithms = NavigationAlgorithms(GRID_SIZE, obstacles)

        bfs_result = algorithms.bfs(start, goal)
        astar_result = algorithms.astar(start, goal)

        bfs_path_len = len(bfs_result["path"])
        astar_path_len = len(astar_result["path"])
        bfs_visited = len(bfs_result["visited_order"])
        astar_visited = len(astar_result["visited_order"])

        self.algorithm_label.config(text="Алгоритм: сравнение")
        self.visited_label.config(text=f"Просмотрено клеток: BFS={bfs_visited}, A*={astar_visited}")
        self.path_label.config(text=f"Длина пути: BFS={bfs_path_len}, A*={astar_path_len}")

        if bfs_result["found"] and astar_result["found"]:
            self.result_label.config(text="Результат: модуль пройден", bg="#dcfce7")

            if self.username:
                update_module_progress(self.username, "navigation", 1, 1)
        elif bfs_result["found"] or astar_result["found"]:
            self.result_label.config(text="Результат: только один алгоритм нашёл путь", bg="#fef3c7")
        else:
            self.result_label.config(text="Результат: путь не найден", bg="#fee2e2")

        better_text = []
        if bfs_visited < astar_visited:
            better_text.append("BFS просмотрел меньше клеток.")
        elif astar_visited < bfs_visited:
            better_text.append("A* просмотрел меньше клеток.")
        else:
            better_text.append("Оба алгоритма просмотрели одинаковое число клеток.")

        if bfs_path_len < astar_path_len:
            better_text.append("BFS нашёл более короткий путь.")
        elif astar_path_len < bfs_path_len:
            better_text.append("A* нашёл более короткий путь.")
        else:
            better_text.append("Длина найденного пути одинакова.")

        self.compare_title_label.config(text="Сравнение: BFS и A*")
        self.compare_label.config(
            text=(
                f"BFS: путь = {bfs_path_len}, просмотрено = {bfs_visited}\n"
                f"A*: путь = {astar_path_len}, просмотрено = {astar_visited}\n\n"
                + "\n".join(f"• {line}" for line in better_text)
            )
        )

    def stop_animation(self):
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