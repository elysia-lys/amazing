"""The "42" pattern, drawn in the maze with fully closed cells."""

from .grid import Cell

# '#' = closed cell of the pattern, '.' = normal maze cell.
PATTERN: list[str] = [
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###",
]


def get_logo_cells(width: int, height: int) -> list[Cell]:
    """Return the cells of the "42" pattern, centred in the maze.

    The middle of the pattern (column 3, row 2, always a '.') is placed
    on the maze centre ((width - 1) // 2, height // 2), so the centre cell is
    never closed. With an even width, the centre is the left one of the two
    middle columns, the same cell as in connect_key_cells().
    At least one free cell is kept all around the pattern:
    without it, some '.' cells of the pattern would be walled in by the
    pattern and the border, and could not be reached.

    Args:
        width: Maze width in cells.
        height: Maze height in cells.

    Returns:
        The (x, y) cells to keep closed, or an empty list when the maze
        is too small to fit the pattern (it needs at least 9x7 cells).
    """
    left = (width - 1) // 2 - 3
    top = height // 2 - 2
    right = left + len(PATTERN[0])
    bottom = top + len(PATTERN)
    if left < 1 or top < 1 or right > width - 1 or bottom > height - 1:
        return []

    cells: list[Cell] = []
    for row, line in enumerate(PATTERN):
        for col, char in enumerate(line):
            if char == "#":
                cells.append((left + col, top + row))
    return cells
