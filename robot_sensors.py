import copy
import tkinter as tk
from tkinter import ttk
from module_progress import update_module_progress

GRID_SIZE = 8
CELL_SIZE = 56
ANIMATION_DELAY_MS = 350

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


SENSOR_LESSONS = [
    {
        "id": 1,
        "title": "Урок 1: Движение вперёд",
        "topic": "Направление робота",
        "goal": "Доведи робота до цели, используя движение вперёд и повороты.",
        "theory": "Робот смотрит в одну сторону и едет только вперёд относительно своего направления.",
        "hint": "Используй move_forward(), turn_left() и turn_right().",
        "start": (1, 6),
        "direction": "up",
        "goal_pos": (1, 2),
        "obstacles": [],
        "starter_code": (
            "# Доведи робота до цели\n"
            "move_forward()\n"
            "move_forward()\n"
        ),
    },
    {
        "id": 2,
        "title": "Урок 2: Повороты",
        "topic": "Поворот робота",
        "goal": "Поверни робота и доберись до базы.",
        "theory": "Если цель не впереди, робот должен сначала изменить направление, а потом ехать.",
        "hint": "Попробуй turn_right() или turn_left(), а затем move_forward().",
        "start": (1, 6),
        "direction": "up",
        "goal_pos": (4, 6),
        "obstacles": [],
        "starter_code": (
            "# Поверни робота к цели\n"
            "turn_right()\n"
            "move_forward()\n"
        ),
    },
    {
        "id": 3,
        "title": "Урок 3: Препятствие впереди",
        "topic": "Датчик препятствия",
        "goal": "Обойди препятствие и дойди до цели.",
        "theory": "Робот может проверить, есть ли препятствие впереди, и выбрать нужное действие.",
        "hint": "Используй if obstacle_ahead():",
        "start": (1, 6),
        "direction": "up",
        "goal_pos": (5, 2),
        "obstacles": [(1, 4), (1, 3), (1, 2)],
        "starter_code": (
            "# Если впереди препятствие, поверни\n"
            "for i in range(8):\n"
            "    if obstacle_ahead():\n"
            "        turn_right()\n"
            "    else:\n"
            "        move_forward()\n"
        ),
    },
    {
        "id": 4,
        "title": "Урок 4: Стена справа",
        "topic": "Проверка стены справа",
        "goal": "Используй датчик справа, чтобы выбрать правильный поворот.",
        "theory": "Робот может проверять, есть ли стена справа относительно своего направления.",
        "hint": "Используй if is_wall_right():",
        "start": (2, 6),
        "direction": "up",
        "goal_pos": (5, 3),
        "obstacles": [(3, 6), (4, 6), (4, 5), (4, 4)],
        "starter_code": (
            "# Если справа стена, поверни налево\n"
            "for i in range(6):\n"
            "    if is_wall_right():\n"
            "        turn_left()\n"
            "    else:\n"
            "        move_forward()\n"
        ),
    },
    {
        "id": 5,
        "title": "Урок 5: Стена слева",
        "topic": "Проверка стены слева",
        "goal": "Используй датчик слева и доведи робота до цели.",
        "theory": "Робот может проверять, свободен ли путь слева относительно своего направления.",
        "hint": "Используй if is_wall_left():",
        "start": (5, 6),
        "direction": "up",
        "goal_pos": (2, 2),
        "obstacles": [(5, 4), (5, 3), (4, 3), (3, 3)],
        "starter_code": (
            "# Используй проверку стены слева\n"
            "for i in range(8):\n"
            "    if is_wall_left():\n"
            "        move_forward()\n"
            "    else:\n"
            "        turn_left()\n"
        ),
    },
]


class SensorParser:
    def count_indent(self, line):
        count = 0
        for ch in line:
            if ch == " ":
                count += 1
            else:
                break
        return count

    def is_move_command(self, text):
        return text in ["move_forward()", "turn_left()", "turn_right()"]

    def is_condition(self, text):
        return text in [
            "obstacle_ahead()",
            "not obstacle_ahead()",
            "is_wall_left()",
            "not is_wall_left()",
            "is_wall_right()",
            "not is_wall_right()",
        ]

    def parse_block(self, lines, start_index=0, parent_indent=0):
        commands = []
        i = start_index

        while i < len(lines):
            original_line = lines[i]
            trimmed = original_line.strip()

            if trimmed == "" or trimmed.startswith("#"):
                i += 1
                continue

            indent = self.count_indent(original_line)

            if indent < parent_indent:
                break

            if indent > parent_indent:
                raise ValueError(f"Лишний отступ в строке {i + 1}")

            if self.is_move_command(trimmed):
                commands.append({
                    "type": "command",
                    "value": trimmed,
                    "line": i + 1,
                })
                i += 1
                continue

            for_match = None
            if trimmed.startswith("for ") and trimmed.endswith(":"):
                import re
                for_match = re.match(r"^for\s+\w+\s+in\s+range\((\d+)\):$", trimmed)

            if for_match:
                times = int(for_match.group(1))
                next_index = i + 1
                if next_index >= len(lines):
                    raise ValueError(f"После цикла в строке {i + 1} нужен блок команд")

                child_indent = self.count_indent(lines[next_index])
                if lines[next_index].strip() == "" or child_indent <= indent:
                    raise ValueError(f"После цикла в строке {i + 1} нужен отступ")

                parsed_child = self.parse_block(lines, next_index, child_indent)
                commands.append({
                    "type": "loop",
                    "times": times,
                    "body": parsed_child["commands"],
                    "line": i + 1,
                })
                i = parsed_child["next_index"]
                continue

            if_match = None
            if trimmed.startswith("if ") and trimmed.endswith(":"):
                import re
                if_match = re.match(r"^if\s+(.+):$", trimmed)

            if if_match:
                condition = if_match.group(1).strip()
                if not self.is_condition(condition):
                    raise ValueError(f"Неверное условие в строке {i + 1}")

                then_index = i + 1
                if then_index >= len(lines):
                    raise ValueError(f"После if в строке {i + 1} нужен блок команд")

                then_indent = self.count_indent(lines[then_index])
                if lines[then_index].strip() == "" or then_indent <= indent:
                    raise ValueError(f"После if в строке {i + 1} нужен отступ")

                then_parsed = self.parse_block(lines, then_index, then_indent)

                else_body = []
                next_index = then_parsed["next_index"]

                if next_index < len(lines):
                    else_line = lines[next_index]
                    else_trimmed = else_line.strip()
                    else_indent = self.count_indent(else_line)

                    if else_indent == indent and else_trimmed == "else:":
                        else_block_index = next_index + 1
                        if else_block_index >= len(lines):
                            raise ValueError(f"После else в строке {next_index + 1} нужен блок команд")

                        child_indent = self.count_indent(lines[else_block_index])
                        if lines[else_block_index].strip() == "" or child_indent <= else_indent:
                            raise ValueError(f"После else в строке {next_index + 1} нужен отступ")

                        else_parsed = self.parse_block(lines, else_block_index, child_indent)
                        else_body = else_parsed["commands"]
                        next_index = else_parsed["next_index"]

                commands.append({
                    "type": "if",
                    "condition": condition,
                    "then_body": then_parsed["commands"],
                    "else_body": else_body,
                    "line": i + 1,
                })
                i = next_index
                continue

            if trimmed == "else:":
                break

            raise ValueError(f"Неизвестная команда в строке {i + 1}: {trimmed}")

        return {"commands": commands, "next_index": i}

    def parse(self, source):
        source = source.replace("\t", "    ")
        lines = source.splitlines()
        result = self.parse_block(lines, 0, 0)
        return result["commands"]


class SensorSimulator:
    DIRECTIONS = ["up", "right", "down", "left"]

    def __init__(self, lesson):
        self.lesson = lesson
        self.obstacles = set(lesson["obstacles"])

    def direction_delta(self, direction):
        if direction == "up":
            return (0, -1)
        if direction == "right":
            return (1, 0)
        if direction == "down":
            return (0, 1)
        return (-1, 0)

    def left_direction(self, direction):
        return self.turn_left(direction)

    def right_direction(self, direction):
        return self.turn_right(direction)

    def obstacle_in_direction(self, position, direction):
        dx, dy = self.direction_delta(direction)
        nx, ny = position[0] + dx, position[1] + dy
        if nx < 0 or nx >= GRID_SIZE or ny < 0 or ny >= GRID_SIZE:
            return True
        return (nx, ny) in self.obstacles

    def turn_left(self, direction):
        idx = self.DIRECTIONS.index(direction)
        return self.DIRECTIONS[(idx - 1) % 4]

    def turn_right(self, direction):
        idx = self.DIRECTIONS.index(direction)
        return self.DIRECTIONS[(idx + 1) % 4]

    def obstacle_ahead(self, position, direction):
        return self.obstacle_in_direction(position, direction)

    def evaluate_condition(self, condition, position, direction):
        if condition == "obstacle_ahead()":
            return self.obstacle_ahead(position, direction)

        if condition == "not obstacle_ahead()":
            return not self.obstacle_ahead(position, direction)

        if condition == "is_wall_left()":
            left_dir = self.left_direction(direction)
            return self.obstacle_in_direction(position, left_dir)

        if condition == "not is_wall_left()":
            left_dir = self.left_direction(direction)
            return not self.obstacle_in_direction(position, left_dir)

        if condition == "is_wall_right()":
            right_dir = self.right_direction(direction)
            return self.obstacle_in_direction(position, right_dir)

        if condition == "not is_wall_right()":
            right_dir = self.right_direction(direction)
            return not self.obstacle_in_direction(position, right_dir)

        return False

    def execute(self, commands, position, direction, logs, states):
        for cmd in commands:
            if cmd["type"] == "command":
                value = cmd["value"]

                if value == "turn_left()":
                    direction = self.turn_left(direction)
                    logs.append("Команда: turn_left()")
                    states.append({"position": position, "direction": direction, "line": cmd["line"]})

                elif value == "turn_right()":
                    direction = self.turn_right(direction)
                    logs.append("Команда: turn_right()")
                    states.append({"position": position, "direction": direction, "line": cmd["line"]})

                elif value == "move_forward()":
                    if self.obstacle_ahead(position, direction):
                        return {
                            "ok": False,
                            "position": position,
                            "direction": direction,
                            "logs": logs + [f"Ошибка: впереди препятствие на строке {cmd['line']}."],
                            "states": states,
                        }

                    dx, dy = self.direction_delta(direction)
                    position = (position[0] + dx, position[1] + dy)
                    logs.append("Команда: move_forward()")
                    states.append({"position": position, "direction": direction, "line": cmd["line"]})

                    if position == self.lesson["goal_pos"]:
                        return {
                            "ok": True,
                            "position": position,
                            "direction": direction,
                            "logs": logs + [f"Успех! {self.lesson['title']} пройден."],
                            "states": states,
                        }

            elif cmd["type"] == "loop":
                for _ in range(cmd["times"]):
                    result = self.execute(cmd["body"], position, direction, logs, states)
                    position = result["position"]
                    direction = result["direction"]
                    logs = result["logs"]
                    states = result["states"]

                    if result["ok"] or any("Ошибка:" in line for line in logs[-1:]):
                        return result

            elif cmd["type"] == "if":
                condition_result = self.evaluate_condition(cmd["condition"], position, direction)
                logs.append(
                    f"Проверка: {cmd['condition']} -> {'True' if condition_result else 'False'}"
                )

                branch = cmd["then_body"] if condition_result else cmd["else_body"]
                result = self.execute(branch, position, direction, logs, states)
                position = result["position"]
                direction = result["direction"]
                logs = result["logs"]
                states = result["states"]

                if result["ok"] or any("Ошибка:" in line for line in logs[-1:]):
                    return result

        return {
            "ok": position == self.lesson["goal_pos"],
            "position": position,
            "direction": direction,
            "logs": logs + (
                [f"Успех! {self.lesson['title']} пройден."]
                if position == self.lesson["goal_pos"]
                else ["Программа завершилась, но цель ещё не достигнута."]
            ),
            "states": states,
        }

    def simulate(self, commands):
        start_pos = self.lesson["start"]
        start_dir = self.lesson["direction"]
        initial_state = [{"position": start_pos, "direction": start_dir, "line": None}]
        return self.execute(commands, start_pos, start_dir, [], initial_state)


class RobotSensorsFrame(tk.Frame):
    def __init__(self, parent, username=None, on_back=None):
        super().__init__(parent, bg=APP_BG)
        self.username = username
        self.on_back = on_back

        self.lessons = copy.deepcopy(SENSOR_LESSONS)
        self.current_lesson_index = 0
        self.current_lesson = self.lessons[0]

        self.parser = SensorParser()

        self.robot_pos = self.current_lesson["start"]
        self.robot_dir = self.current_lesson["direction"]
        self.states = [{"position": self.robot_pos, "direction": self.robot_dir, "line": None}]

        self.running = False
        self.animation_job = None

        self.build_ui()
        if self.username:
            update_module_progress(self.username, "sensors", 0, 1)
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
            text="📡 Датчики и препятствия",
            font=("Segoe UI", 22, "bold"),
            fg=PRIMARY_TEXT,
            bg=PRIMARY,
        ).pack(side="left")

        tk.Label(
            header,
            text="Учись управлять роботом, который ориентируется по направлению и замечает препятствия впереди.",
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

        self.lesson_var = tk.StringVar()
        self.lesson_dropdown = ttk.Combobox(
            top_controls,
            textvariable=self.lesson_var,
            state="readonly",
            width=28,
            font=("Segoe UI", 10),
            values=[lesson["title"] for lesson in self.lessons],
        )
        self.lesson_dropdown.pack(side="left")
        self.lesson_dropdown.bind("<<ComboboxSelected>>", self.on_lesson_selected)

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
            wraplength=520,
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
            height=14,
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

        buttons = tk.Frame(editor_box, bg=CARD_BG)
        buttons.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        self.primary_button(buttons, "▶ Запуск", self.run_code).pack(side="left", padx=4)
        self.secondary_button(buttons, "■ Стоп", self.stop_animation).pack(side="left", padx=4)
        self.secondary_button(buttons, "↺ Сброс", self.reset_robot).pack(side="left", padx=4)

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

        self.help_label = tk.Label(
            info_box,
            text="",
            font=("Segoe UI", 10),
            fg=WARNING,
            bg=CARD_BG,
            justify="left",
            wraplength=340,
        )
        self.help_label.pack(anchor="w", pady=(0, 8))

        self.console_text = tk.Text(
            info_box,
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
        self.console_text.pack(fill="both", expand=True)

    def load_lesson(self, index):
        self.stop_animation()
        self.current_lesson_index = index
        self.current_lesson = self.lessons[index]
        self.robot_pos = self.current_lesson["start"]
        self.robot_dir = self.current_lesson["direction"]
        self.states = [{"position": self.robot_pos, "direction": self.robot_dir, "line": None}]

        self.title_label.config(
            text=f"{self.current_lesson['title']} — {self.current_lesson['topic']}"
        )
        self.desc_label.config(
            text=f"Цель: {self.current_lesson['goal']}\nТеория: {self.current_lesson['theory']}"
        )
        self.help_label.config(
            text=(
                f"Подсказка: {self.current_lesson['hint']}\n\n"
                "Доступные команды:\n"
                "• move_forward()\n"
                "• turn_left()\n"
                "• turn_right()\n\n"
                "Доступные датчики:\n"
                "• obstacle_ahead()\n"
                "• is_wall_left()\n"
                "• is_wall_right()"
            )
        )

        self.lesson_var.set(self.current_lesson["title"])
        self.code_text.delete("1.0", tk.END)
        self.code_text.insert("1.0", self.current_lesson["starter_code"])

        self.log_console([
            f"Загружен урок: {self.current_lesson['title']}",
            f"Тема: {self.current_lesson['topic']}",
            f"Цель: {self.current_lesson['goal']}",
        ])
        self.clear_highlight()
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")

        start = self.current_lesson["start"]
        goal = self.current_lesson["goal_pos"]
        obstacles = set(self.current_lesson["obstacles"])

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

                if (x, y) in obstacles:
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

                if (x, y) == self.robot_pos:
                    fill = "#60a5fa"
                    outline = "#2563eb"
                    text = self.direction_icon(self.robot_dir)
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
                        font=("Segoe UI Emoji", 16, "bold"),
                    )

    def direction_icon(self, direction):
        icons = {
            "up": "↑",
            "right": "→",
            "down": "↓",
            "left": "←",
        }
        return icons.get(direction, "↑")

    def run_code(self):
        if self.running:
            return

        source = self.code_text.get("1.0", tk.END)

        try:
            commands = self.parser.parse(source)
            if not commands:
                self.log_console(["Ошибка: код пустой или не содержит команд."])
                return

            simulator = SensorSimulator(self.current_lesson)
            result = simulator.simulate(commands)
            self.animate_states(result["states"], result["logs"])
        except Exception as error:
            self.log_console([f"Ошибка в коде: {error}"])
            self.clear_highlight()

    def animate_states(self, states, logs):
        self.stop_animation()
        self.running = True
        self.states = states

        def step(index):
            if index >= len(states):
                self.running = False

                if any("Успех!" in line for line in logs):
                    if self.username:
                        update_module_progress(self.username, "sensors", 1, 1)

                self.log_console(logs)
                return

            state = states[index]
            self.robot_pos = state["position"]
            self.robot_dir = state["direction"]

            if state["line"] is not None:
                self.highlight_line(state["line"])

            self.draw_grid()
            self.animation_job = self.after(
                ANIMATION_DELAY_MS,
                lambda: step(index + 1)
            )

        step(0)

    def reset_robot(self):
        self.stop_animation()
        self.robot_pos = self.current_lesson["start"]
        self.robot_dir = self.current_lesson["direction"]
        self.draw_grid()
        self.clear_highlight()
        self.log_console(["Робот сброшен."])

    def stop_animation(self):
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
        self.running = False

    def on_lesson_selected(self, event=None):
        selected = self.lesson_var.get()
        for index, lesson in enumerate(self.lessons):
            if lesson["title"] == selected:
                self.load_lesson(index)
                break

    def highlight_line(self, line_number):
        self.code_text.tag_remove("current_line", "1.0", tk.END)
        self.code_text.tag_add("current_line", f"{line_number}.0", f"{line_number}.end")
        self.code_text.see(f"{line_number}.0")

    def clear_highlight(self):
        self.code_text.tag_remove("current_line", "1.0", tk.END)

    def log_console(self, lines):
        self.console_text.config(state="normal")
        self.console_text.delete("1.0", tk.END)
        self.console_text.insert(tk.END, "\n".join(lines))
        self.console_text.config(state="disabled")