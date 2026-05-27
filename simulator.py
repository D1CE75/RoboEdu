from typing import Dict, List, Tuple

from constants import GRID_SIZE


class Simulator:
    def __init__(self, level, obstacles: List[Tuple[int, int]]):
        self.level = level
        self.obstacles = obstacles

    def evaluate_condition(self, condition: str, current: Tuple[int, int]) -> bool:
        x, y = current
        has_not = condition.startswith("not ")
        base = condition[4:].strip() if has_not else condition

        value = False

        if base == "is_wall_right()":
            value = x + 1 >= GRID_SIZE or (x + 1, y) in self.obstacles
        elif base == "is_wall_left()":
            value = x - 1 < 0 or (x - 1, y) in self.obstacles
        elif base == "is_wall_up()":
            value = y - 1 < 0 or (x, y - 1) in self.obstacles
        elif base == "is_wall_down()":
            value = y + 1 >= GRID_SIZE or (x, y + 1) in self.obstacles
        elif base == "at_goal()":
            value = current == self.level.goal_pos

        return not value if has_not else value

    def execute_commands(
        self,
        commands: List[Dict],
        current: Tuple[int, int],
        logs: List[str],
        path: List[Tuple[int, int]],
    ):
        for cmd in commands:
            if cmd["type"] == "move":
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
                        "current": current,
                        "logs": logs + [f"Ошибка: робот вышел за границы карты на строке {cmd['line']}."],
                        "path": path,
                    }

                if next_pos in self.obstacles:
                    return {
                        "ok": False,
                        "current": current,
                        "logs": logs + [f"Ошибка: робот врезался в стену на строке {cmd['line']}."],
                        "path": path,
                    }

                current = next_pos
                path = path + [current]
                logs = logs + [f"Робот выполнил: {cmd['command']}"]

                if current == self.level.goal_pos:
                    return {
                        "ok": True,
                        "current": current,
                        "logs": logs + [f"Отлично! {self.level.title} пройден."],
                        "path": path,
                    }

            elif cmd["type"] == "loop":
                for _ in range(cmd["times"]):
                    result = self.execute_commands(cmd["body"], current, logs, path)
                    current = result["current"]
                    logs = result["logs"]
                    path = result["path"]

                    if result["ok"] or any("Ошибка:" in line for line in logs[-1:]):
                        return result

            elif cmd["type"] == "if":
                condition_result = self.evaluate_condition(cmd["condition"], current)
                logs = logs + [
                    f"Проверка условия: {cmd['condition']} -> {'True' if condition_result else 'False'}"
                ]

                branch = cmd["then_body"] if condition_result else cmd["else_body"]
                result = self.execute_commands(branch, current, logs, path)
                current = result["current"]
                logs = result["logs"]
                path = result["path"]

                if result["ok"] or any("Ошибка:" in line for line in logs[-1:]):
                    return result

        ok = current == self.level.goal_pos
        return {
            "ok": ok,
            "current": current,
            "logs": logs + (
                [f"Отлично! {self.level.title} пройден."]
                if ok
                else ["Программа завершилась, но робот ещё не дошёл до финиша."]
            ),
            "path": path,
        }

    def simulate(self, commands: List[Dict]):
        return self.execute_commands(commands, self.level.start, [], [self.level.start])
    
    def expand_commands(self, commands: List[Dict], current=None):
        if current is None:
            current = self.level.start

        result = []

        for cmd in commands:
            if cmd["type"] == "move":
                result.append(cmd)

                x, y = current
                if cmd["command"] == "move_right":
                    x += 1
                elif cmd["command"] == "move_left":
                    x -= 1
                elif cmd["command"] == "move_up":
                    y -= 1
                elif cmd["command"] == "move_down":
                    y += 1
                current = (x, y)

            elif cmd["type"] == "loop":
                for _ in range(cmd["times"]):
                    expanded = self.expand_commands(cmd["body"], current)
                    result.extend(expanded)

                    for step_cmd in expanded:
                        x, y = current
                        if step_cmd["command"] == "move_right":
                            x += 1
                        elif step_cmd["command"] == "move_left":
                            x -= 1
                        elif step_cmd["command"] == "move_up":
                            y -= 1
                        elif step_cmd["command"] == "move_down":
                            y += 1
                        current = (x, y)

            elif cmd["type"] == "if":
                condition_result = self.evaluate_condition(cmd["condition"], current)
                branch = cmd["then_body"] if condition_result else cmd["else_body"]
                expanded = self.expand_commands(branch, current)
                result.extend(expanded)

                for step_cmd in expanded:
                    x, y = current
                    if step_cmd["command"] == "move_right":
                        x += 1
                    elif step_cmd["command"] == "move_left":
                        x -= 1
                    elif step_cmd["command"] == "move_up":
                        y -= 1
                    elif step_cmd["command"] == "move_down":
                        y += 1
                    current = (x, y)

        return result