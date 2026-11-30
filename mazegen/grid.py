"""Types and directions shared by the mazegen users."""

from typing import TypeAlias

Cell: TypeAlias = tuple[int, int]
Walls: TypeAlias = dict[str, int]

# Step (dx, dy) for each direction. y grows downwards, so North is -1.
DIRECTIONS: dict[str, Cell] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}
