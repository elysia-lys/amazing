"""Shortest path in a maze (breadth-first search)."""

from collections import deque

from .grid import DIRECTIONS, Cell, Maze, step


def shortest_path(
        maze: Maze, width: int, height: int, start: Cell, goal: Cell
        ) -> list[Cell]:
    """Return the cells from `start` to `goal` (BFS), or [] if unreachable."""
    prev: dict[Cell, Cell | None] = {start: None}
    queue: deque[Cell] = deque([start])

    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            break
        for direction in DIRECTIONS:
            nx, ny = step(x, y, direction)
            if not (0 <= nx < width and 0 <= ny < height):
                continue
            if maze[y][x][direction] == 1 or (nx, ny) in prev:
                continue
            prev[(nx, ny)] = (x, y)
            queue.append((nx, ny))

    if goal not in prev:
        return []
    path: list[Cell] = []
    cur: Cell | None = goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path


def path_to_letters(path: list[Cell]) -> str:
    """Return a path of cells as N/E/S/W moves, e.g. "EESSW"."""
    letters = ""
    for (x1, y1), (x2, y2) in zip(path, path[1:]):
        for direction in DIRECTIONS:
            if step(x1, y1, direction) == (x2, y2):
                letters += direction
    return letters
