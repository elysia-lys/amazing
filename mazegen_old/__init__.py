"""mazegen_old - the ORIGINAL generator logic, before the subject fixes.

Same files and same API as `mazegen`, but the logic of the old
generate_maze.py: the border is opened at the entry and exit, the "42" is
placed at ((width - 7) // 2, (height - 5) // 2) from 7x5, seed=None gives
a different maze every time, and the entry/exit are not checked against
the "42". Kept only to compare with `mazegen`; the program uses `mazegen`.

Original documentation of the package:

Basic use::

    from mazegen_old import MazeGenerator, path_to_letters

    gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14),
                        perfect=True, seed=42)
    maze = gen.generate()

Custom parameters: width, height, entry, exit, perfect (True = one single
path, False = loops and almost no dead ends) and seed (same seed = same
maze; None = a different random maze at each generate()).

The generated structure is a list of rows: maze[y][x] is a dict whose
keys "N", "E", "S", "W" are 1 when that wall is closed and 0 when open.
gen.logo_cells lists the closed cells of the "42" pattern (empty if the
maze is smaller than 7x5).

A solution: gen.solve() returns the shortest path from entry to exit as
a list of (x, y) cells; path_to_letters(gen.solve()) gives it as moves,
e.g. "EESWS".
"""

from .generator import MazeGenerator
from .solver import path_to_letters, shortest_path

__all__ = ["MazeGenerator", "path_to_letters", "shortest_path"]
