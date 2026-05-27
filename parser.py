import re
from typing import Dict, List


class PythonLikeParser:
    @staticmethod
    def count_indent(line: str) -> int:
        count = 0
        for ch in line:
            if ch == " ":
                count += 1
            else:
                break
        return count

    @staticmethod
    def is_move_command(text: str) -> bool:
        return text in {
            "move_right()",
            "move_left()",
            "move_up()",
            "move_down()",
        }

    @staticmethod
    def is_condition(text: str) -> bool:
        valid = {
            "is_wall_right()",
            "is_wall_left()",
            "is_wall_up()",
            "is_wall_down()",
            "at_goal()",
        }
        return text in valid or (text.startswith("not ") and text[4:].strip() in valid)

    def parse(self, source: str) -> List[Dict]:
        normalized = source.replace("\t", "    ")
        lines = normalized.splitlines()
        parsed, _ = self.parse_block(lines, 0, 0)
        return parsed

    def parse_block(self, lines: List[str], start_index: int, parent_indent: int):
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
                    "type": "move",
                    "command": trimmed.replace("()", ""),
                    "line": i + 1,
                })
                i += 1
                continue

            for_match = re.match(r"^for\s+\w+\s+in\s+range\((\d+)\):$", trimmed)
            if for_match:
                times = int(for_match.group(1))
                next_index = i + 1

                if next_index >= len(lines):
                    raise ValueError(f"После цикла в строке {i + 1} нужен блок команд")

                next_line = lines[next_index]
                child_indent = self.count_indent(next_line)

                if next_line.strip() == "" or child_indent <= indent:
                    raise ValueError(f"После цикла в строке {i + 1} нужен отступ")

                body, next_index = self.parse_block(lines, next_index, child_indent)
                commands.append({
                    "type": "loop",
                    "times": times,
                    "body": body,
                    "line": i + 1,
                })
                i = next_index
                continue

            if_match = re.match(r"^if\s+(.+):$", trimmed)
            if if_match:
                condition = if_match.group(1).strip()

                if not self.is_condition(condition):
                    raise ValueError(f"Неверное условие в строке {i + 1}")

                then_index = i + 1
                if then_index >= len(lines):
                    raise ValueError(f"После if в строке {i + 1} нужен блок команд")

                then_line = lines[then_index]
                then_indent = self.count_indent(then_line)

                if then_line.strip() == "" or then_indent <= indent:
                    raise ValueError(f"После if в строке {i + 1} нужен отступ")

                then_body, next_index = self.parse_block(lines, then_index, then_indent)
                else_body = []

                if next_index < len(lines):
                    maybe_else = lines[next_index]
                    maybe_else_trimmed = maybe_else.strip()
                    maybe_else_indent = self.count_indent(maybe_else)

                    if maybe_else_indent == indent and maybe_else_trimmed == "else:":
                        else_index = next_index + 1

                        if else_index >= len(lines):
                            raise ValueError(f"После else в строке {next_index + 1} нужен блок команд")

                        else_line = lines[else_index]
                        else_indent = self.count_indent(else_line)

                        if else_line.strip() == "" or else_indent <= maybe_else_indent:
                            raise ValueError(f"После else в строке {next_index + 1} нужен отступ")

                        else_body, next_index = self.parse_block(lines, else_index, else_indent)

                commands.append({
                    "type": "if",
                    "condition": condition,
                    "then_body": then_body,
                    "else_body": else_body,
                    "line": i + 1,
                })
                i = next_index
                continue

            if trimmed == "else:":
                break

            raise ValueError(f"Неизвестная команда в строке {i + 1}: {trimmed}")

        return commands, i