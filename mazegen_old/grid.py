"""Types and direction helpers shared by the whole mazegen package."""

from typing import TypeAlias

Cell: TypeAlias = tuple[int, int]
Walls: TypeAlias = dict[str, int]
Maze: TypeAlias = list[list[Walls]]

# Step (dx, dy) for each direction. y grows downwards, so North is -1.
DIRECTIONS: dict[str, Cell] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}

# The same wall seen from the cell on the other side.
OPPOSITE: dict[str, str] = {"N": "S", "E": "W", "S": "N", "W": "E"}


def step(x: int, y: int, direction: str) -> Cell:
    """Return the cell next to (x, y) in the given direction.

    Args:
        x: Column of the starting cell.
        y: Row of the starting cell.
        direction: One of "N", "E", "S", "W".

    Returns:
        The (x, y) coordinates of the neighbouring cell.
    """
    dx, dy = DIRECTIONS[direction]
    return x + dx, y + dy
