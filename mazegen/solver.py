"""Shortest path in a maze (breadth-first search)."""

from collections import deque


def shortest_path(
        maze: list[list[dict[str, int]]], width: int, height: int,
        start: tuple[int, int], goal: tuple[int, int]
        ) -> list[tuple[int, int]]:
    """Return the cells from start to goal (BFS), or [] if unreachable."""
    previous: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    queue = deque([start])

    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            break

        for direction in ["N", "E", "S", "W"]:
            nx, ny = x, y
            if direction == "E":
                nx += 1
            elif direction == "W":
                nx -= 1
            elif direction == "N":
                ny -= 1
            elif direction == "S":
                ny += 1

            if nx < 0 or nx >= width or ny < 0 or ny >= height:
                continue
            if maze[y][x][direction] == 1:
                continue
            if (nx, ny) in previous:
                continue

            previous[(nx, ny)] = (x, y)
            queue.append((nx, ny))

    if goal not in previous:
        return []

    path = []
    cell: tuple[int, int] | None = goal
    while cell is not None:
        path.append(cell)
        cell = previous[cell]
    path.reverse()
    return path


def path_to_letters(path: list[tuple[int, int]]) -> str:
    """Return a path of cells as N/E/S/W moves, e.g. "EESSW"."""
    letters = ""

    for i in range(len(path) - 1):
        x1, y1 = path[i]
        x2, y2 = path[i + 1]
        if x2 == x1 + 1:
            letters += "E"
        elif x2 == x1 - 1:
            letters += "W"
        elif y2 == y1 - 1:
            letters += "N"
        elif y2 == y1 + 1:
            letters += "S"

    return letters
