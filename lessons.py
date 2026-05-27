from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Lesson:
    id: int
    title: str
    topic: str
    goal: str
    theory: str
    hint: str
    start: Tuple[int, int]
    goal_pos: Tuple[int, int]
    obstacles: List[Tuple[int, int]]
    starter_code: str


LESSONS = [
    Lesson(
        id=1,
        title="Урок 1: Первые команды",
        topic="Базовые команды движения",
        goal="Доведи робота до финиша с помощью простых команд перемещения.",
        theory="Робот выполняет команды последовательно, по одной за раз. Каждая команда перемещает робота на одну клетку.",
        hint="Используй move_right() и move_down().",
        start=(0, 0),
        goal_pos=(3, 2),
        obstacles=[],
        starter_code=(
            "# Доведи робота до финиша\n"
            "move_right()\n"
        ),
    ),
    Lesson(
        id=2,
        title="Урок 2: Цикл for",
        topic="Повторение команд",
        goal="Используй цикл for, чтобы сократить программу робота.",
        theory="Цикл for позволяет несколько раз повторять одну и ту же команду или группу команд.",
        hint="Попробуй использовать for i in range(4):",
        start=(0, 0),
        goal_pos=(4, 0),
        obstacles=[],
        starter_code=(
            "# Используй цикл for\n"
            "for i in range(4):\n"
            "    move_right()\n"
        ),
    ),
    Lesson(
        id=3,
        title="Урок 3: Условие if",
        topic="Проверка препятствия",
        goal="Используй условие if, чтобы не врезаться в стену и дойти до цели.",
        theory="Условие if помогает роботу проверять ситуацию на карте и выбирать правильное действие.",
        hint="Используй if not is_wall_right():",
        start=(0, 0),
        goal_pos=(3, 3),
        obstacles=[(1, 0), (1, 1), (1, 2)],
        starter_code=(
            "# Используй условие if\n"
            "if not is_wall_right():\n"
            "    move_right()\n"
            "else:\n"
            "    move_down()\n"
        ),
    ),
    Lesson(
        id=4,
        title="Урок 4: Обход препятствий",
        topic="Простой маршрут робота",
        goal="Составь программу, чтобы робот обошёл препятствия и добрался до финиша.",
        theory="Если на пути робота есть препятствие, нужно изменить маршрут и выбрать безопасное направление движения.",
        hint="Сочетай циклы и условия, чтобы обойти стены.",
        start=(0, 0),
        goal_pos=(4, 4),
        obstacles=[(2, 0), (2, 1), (2, 2), (2, 3)],
        starter_code=(
            "# Доведи робота до цели\n"
            "for i in range(6):\n"
            "    if not is_wall_right():\n"
            "        move_right()\n"
            "    else:\n"
            "        move_down()\n"
        ),
    ),
]