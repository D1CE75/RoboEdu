from collections import deque
from heapq import heappush, heappop
from typing import Dict, List, Optional, Tuple

from constants import GRID_SIZE


Position = Tuple[int, int]


def get_neighbors(position: Position, obstacles: List[Position]) -> List[Position]:
    x, y = position
    candidates = [
        (x + 1, y),
        (x - 1, y),
        (x, y + 1),
        (x, y - 1),
    ]

    result = []
    for nx, ny in candidates:
        if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE and (nx, ny) not in obstacles:
            result.append((nx, ny))
    return result


def reconstruct_path(
    came_from: Dict[Position, Position],
    start: Position,
    goal: Position,
) -> List[Position]:
    if goal not in came_from and goal != start:
        return []

    current = goal
    path = [current]

    while current != start:
        current = came_from[current]
        path.append(current)

    path.reverse()
    return path


def bfs(start: Position, goal: Position, obstacles: List[Position]) -> Dict:
    queue = deque([start])
    visited = {start}
    came_from: Dict[Position, Position] = {}
    explored_order: List[Position] = []

    while queue:
        current = queue.popleft()
        explored_order.append(current)

        if current == goal:
            return {
                "path": reconstruct_path(came_from, start, goal),
                "visited": explored_order,
                "success": True,
                "name": "BFS",
            }

        for neighbor in get_neighbors(current, obstacles):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                queue.append(neighbor)

    return {
        "path": [],
        "visited": explored_order,
        "success": False,
        "name": "BFS",
    }


def heuristic(a: Position, b: Position) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(start: Position, goal: Position, obstacles: List[Position]) -> Dict:
    open_heap = []
    heappush(open_heap, (0, start))

    came_from: Dict[Position, Position] = {}
    g_score: Dict[Position, int] = {start: 0}
    visited_order: List[Position] = []
    closed = set()

    while open_heap:
        _, current = heappop(open_heap)

        if current in closed:
            continue

        closed.add(current)
        visited_order.append(current)

        if current == goal:
            return {
                "path": reconstruct_path(came_from, start, goal),
                "visited": visited_order,
                "success": True,
                "name": "A*",
            }

        for neighbor in get_neighbors(current, obstacles):
            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + heuristic(neighbor, goal)
                heappush(open_heap, (f_score, neighbor))

    return {
        "path": [],
        "visited": visited_order,
        "success": False,
        "name": "A*",
    }