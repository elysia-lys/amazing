"""Write a generated maze to the output file, one hex digit per cell."""

from mazegen import MazeGenerator, path_to_letters
from mazegen.grid import Walls

# Bit set in a cell's hex digit when that wall is closed.
WALL_BITS: dict[str, int] = {"N": 1, "E": 2, "S": 4, "W": 8}


def cell_to_hex(walls: Walls) -> str:
    """Encode the closed walls of one cell as one hex digit (0-F)."""
    value = 0
    for direction, bit in WALL_BITS.items():
        if walls[direction] == 1:
            value |= bit
    return format(value, "X")


def maze_to_text(generator: MazeGenerator) -> str:
    """Build the whole output file content.

    Format: one line of hex digits per maze row, an empty line, then
    the entry "x,y", the exit "x,y" and the shortest path as N/E/S/W.
    """
    lines = ["".join(cell_to_hex(cell) for cell in row)
             for row in generator.maze]
    ex, ey = generator.entry
    gx, gy = generator.exit
    lines.append("")
    lines.append(f"{ex},{ey}")
    lines.append(f"{gx},{gy}")
    lines.append(path_to_letters(generator.solve()))
    return "\n".join(lines) + "\n"


def write_maze(filename: str, generator: MazeGenerator) -> None:
    """Write the maze to `filename`.

    Raises:
        OSError: If the file cannot be written.
    """
    with open(filename, "w") as file:
        file.write(maze_to_text(generator))
