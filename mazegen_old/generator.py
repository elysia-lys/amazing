"""MazeGenerator with the ORIGINAL logic (before the subject fixes)."""

import random

from .grid import DIRECTIONS, OPPOSITE, Cell, Maze, step
from .pattern import get_logo_cells
from .solver import shortest_path


class MazeGenerator:
    """Generate a maze on a grid of width x height cells.

    The maze is stored in `self.maze`, a list of rows. Each cell is a
    dict mapping "N", "E", "S" and "W" to 1 (wall closed) or 0 (wall
    open), and is read with `self.maze[y][x]`; (0, 0) is the top-left
    cell. OLD LOGIC: the border wall next to the entry and next to the
    exit is opened.

    Args:
        width: Number of columns.
        height: Number of rows.
        entry: (x, y) of the entry cell.
        exit: (x, y) of the exit cell.
        perfect: True for exactly one path between any two cells,
            False for a board with loops and almost no dead ends.
        seed: Seed of the random generator. OLD LOGIC: None gives a
            different maze at each generation, and `self.seed` stays
            None, so that maze cannot be generated again.
    """

    def __init__(
            self, width: int, height: int,
            entry: Cell, exit: Cell,
            perfect: bool = True, seed: int | None = None
            ) -> None:
        """Store the settings and place the "42" pattern."""
        self.maze: Maze = []
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed
        self.rng = random.Random(self.seed)
        self.logo_cells: list[Cell] = get_logo_cells(width, height)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def generate(self) -> Maze:
        """Generate the maze type asked by `self.perfect`.

        Returns:
            The generated maze (also stored in `self.maze`).
        """
        if self.perfect:
            return self.generate_perfect_maze()
        return self.generate_imperfect_maze()

    def solve(self) -> list[Cell]:
        """Return the shortest path from the entry to the exit.

        Returns:
            The cells of the path, entry and exit included.
        """
        return shortest_path(
            self.maze, self.width, self.height, self.entry, self.exit
        )

    # ------------------------------------------------------------------
    # Grid helpers
    # ------------------------------------------------------------------
    def create_maze(self) -> Maze:
        """Return a new grid where every wall of every cell is closed."""
        return [
            [{"N": 1, "E": 1, "S": 1, "W": 1} for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def open_entrance_exit(self) -> None:
        """OLD LOGIC: open the border wall next to the entry and the exit.

        The side opened is the first that matches: W if x == 0, else E
        if x is the last column, else N if y == 0, else S if y is the
        last row.
        """
        for x, y in (self.entry, self.exit):
            if x == 0:
                self.maze[y][x]["W"] = 0
            elif x == self.width - 1:
                self.maze[y][x]["E"] = 0
            elif y == 0:
                self.maze[y][x]["N"] = 0
            elif y == self.height - 1:
                self.maze[y][x]["S"] = 0

    def set_wall(self, x: int, y: int, direction: str, value: int) -> None:
        """Set a wall on both sides, so neighbours always agree.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: Side of the cell ("N", "E", "S" or "W").
            value: 1 to close the wall, 0 to open it.
        """
        nx, ny = step(x, y, direction)
        self.maze[y][x][direction] = value
        self.maze[ny][nx][OPPOSITE[direction]] = value

    def open_wall(self, x: int, y: int, direction: str) -> None:
        """Open the wall between (x, y) and its neighbour."""
        self.set_wall(x, y, direction, 0)

    def close_wall(self, x: int, y: int, direction: str) -> None:
        """Close the wall between (x, y) and its neighbour."""
        self.set_wall(x, y, direction, 1)

    def get_neighbors(self, x: int, y: int) -> list[str]:
        """Return the directions from (x, y) that stay inside the maze."""
        neighbors: list[str] = []
        for direction in ("E", "W", "S", "N"):
            nx, ny = step(x, y, direction)
            if 0 <= nx < self.width and 0 <= ny < self.height:
                neighbors.append(direction)
        return neighbors

    def get_free_neighbors(self, x: int, y: int) -> list[str]:
        """Return the in-maze directions that do not lead into the 42."""
        return [
            d for d in self.get_neighbors(x, y)
            if step(x, y, d) not in self.logo_cells
        ]

    def get_unvisited_neighbors(
            self, x: int, y: int, visited: list[list[bool]]
            ) -> list[str]:
        """Return the directions from (x, y) to cells not yet visited."""
        unvisited: list[str] = []
        for direction in self.get_neighbors(x, y):
            nx, ny = step(x, y, direction)
            if not visited[ny][nx]:
                unvisited.append(direction)
        return unvisited

    def count_open_walls(self, x: int, y: int) -> int:
        """Return how many walls of (x, y) are open."""
        return sum(1 for d in DIRECTIONS if self.maze[y][x][d] == 0)

    def find_dead_ends(self) -> list[Cell]:
        """Return the cells (outside the 42) with only one open wall."""
        dead_ends: list[Cell] = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.logo_cells:
                    continue
                if self.count_open_walls(x, y) == 1:
                    dead_ends.append((x, y))
        return dead_ends

    def has_open_3x3(self) -> bool:
        """Return True if some 3x3 block of cells has no inner wall."""
        for row in range(self.height - 2):
            for col in range(self.width - 2):
                fully_open = True

                for r in range(row, row + 3):
                    for c in range(col, col + 2):
                        if self.maze[r][c]["E"] == 1:
                            fully_open = False

                for r in range(row, row + 2):
                    for c in range(col, col + 3):
                        if self.maze[r][c]["S"] == 1:
                            fully_open = False

                if fully_open:
                    return True

        return False

    # ------------------------------------------------------------------
    # Perfect maze: depth-first search with backtracking
    # ------------------------------------------------------------------
    def generate_perfect_maze(self) -> Maze:
        """Carve a perfect maze (a spanning tree) with an iterative DFS.

        Returns:
            The generated maze (also stored in `self.maze`).
        """
        self.rng.seed(self.seed)
        self.maze = self.create_maze()
        visited = [[False] * self.width for _ in range(self.height)]
        stack: list[Cell] = []

        # The 42 cells count as visited, so the DFS never opens them.
        for x, y in self.logo_cells:
            visited[y][x] = True

        x, y = 0, 0
        visited[y][x] = True

        while True:
            neighbors = self.get_unvisited_neighbors(x, y, visited)
            if neighbors:
                stack.append((x, y))
                direction = self.rng.choice(neighbors)
                self.open_wall(x, y, direction)
                x, y = step(x, y, direction)
            else:
                if not stack:
                    break
                x, y = stack.pop()

            visited[y][x] = True

        self.open_entrance_exit()
        return self.maze

    # ------------------------------------------------------------------
    # Imperfect maze: perfect maze + loops - dead ends
    # ------------------------------------------------------------------
    def generate_imperfect_maze(self) -> Maze:
        """Build a Pac-Man-like board: loops and almost no dead ends.

        Returns:
            The generated maze (also stored in `self.maze`).
        """
        self.generate_perfect_maze()
        self.connect_key_cells()
        self.open_random_walls()
        self.remove_dead_ends()
        return self.maze

    def connect_key_cells(self) -> None:
        """Give the four corners and the centre at least 2 open walls."""
        key_cells = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            (self.width // 2, self.height // 2),
        ]
        for x, y in key_cells:
            if (x, y) in self.logo_cells:
                continue
            connections = self.count_open_walls(x, y)
            for direction in self.get_free_neighbors(x, y):
                if connections >= 2:
                    break
                if self.maze[y][x][direction] == 1:
                    self.open_wall(x, y, direction)
                    connections += 1

    def open_random_walls(self) -> None:
        """Open up to width * height / 4 random walls to create loops.

        A wall is closed again if opening it creates a 3x3 open area.
        """
        extra_walls = (self.width * self.height) // 4
        opened = 0

        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.logo_cells:
                    continue
                for direction in self.get_free_neighbors(x, y):
                    if self.maze[y][x][direction] == 0:
                        continue
                    if opened >= extra_walls:
                        continue
                    if self.rng.choice([True, False]):
                        self.open_wall(x, y, direction)
                        if self.has_open_3x3():
                            self.close_wall(x, y, direction)
                        else:
                            opened += 1

    def remove_dead_ends(self) -> None:
        """Open one more wall of each dead end, if no 3x3 area appears."""
        for x, y in self.find_dead_ends():
            closed = [
                d for d in self.get_free_neighbors(x, y)
                if self.maze[y][x][d] == 1
            ]
            self.rng.shuffle(closed)

            for direction in closed:
                self.open_wall(x, y, direction)
                if not self.has_open_3x3():
                    break
                self.close_wall(x, y, direction)
