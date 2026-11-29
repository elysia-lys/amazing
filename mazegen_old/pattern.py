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

    OLD LOGIC: the top-left corner of the 7x5 pattern is placed at
    ((width - 7) // 2, (height - 5) // 2), and any maze of 7x5 or more
    gets the pattern, even with no free cell around it.

    Args:
        width: Maze width in cells.
        height: Maze height in cells.

    Returns:
        The (x, y) cells to keep closed, or an empty list when the maze
        is smaller than 7x5.
    """
    if width < 7 or height < 5:
        return []
    left = (width - 7) // 2
    top = (height - 5) // 2

    cells: list[Cell] = []
    for row, line in enumerate(PATTERN):
        for col, char in enumerate(line):
            if char == "#":
                cells.append((left + col, top + row))
    return cells
