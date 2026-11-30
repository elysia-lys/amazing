"""MazeGenerator: perfect and imperfect mazes with a "42" pattern."""

import random

from .solver import shortest_path


class MazeGenerator:
    """Generate a perfect or imperfect maze with a "42" pattern."""

    def __init__(
            self, width: int, height: int,
            entry: tuple[int, int], exit: tuple[int, int],
            perfect: bool = True, seed: int | None = None
            ) -> None:
        """Store the settings, pick a seed if None and place the "42"."""
        self.maze: list[list[dict[str, int]]] = []
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed: int = (
            seed if seed is not None else random.randrange(1_000_000_000)
        )
        self.rng = random.Random(self.seed)
        self.logo_cells = self.get_logo_cells()
        if entry in self.logo_cells or exit in self.logo_cells:
            raise ValueError("Entry and exit cannot be inside the 42 pattern")

    def generate(self) -> list[list[dict[str, int]]]:
        """Generate the maze type asked by self.perfect."""
        if self.perfect:
            return self.generate_perfect_maze()
        return self.generate_imperfect_maze()

    def solve(self) -> list[tuple[int, int]]:
        """Return the shortest path from the entry to the exit."""
        return shortest_path(
            self.maze, self.width, self.height, self.entry, self.exit
        )

    def create_maze(self) -> list[list[dict[str, int]]]:
        """Return a new grid where every wall of every cell is closed."""
        self.maze = []

        for y in range(self.height):
            row = []
            for x in range(self.width):
                row.append({
                    "N": 1,
                    "E": 1,
                    "S": 1,
                    "W": 1,
                    })
            self.maze.append(row)
        return self.maze

    def open_wall(self, x: int, y: int, direction: str) -> None:
        """Open the wall between (x, y) and its neighbour."""
        if direction == "E":
            self.maze[y][x]["E"] = 0
            self.maze[y][x + 1]["W"] = 0
        elif direction == "W":
            self.maze[y][x]["W"] = 0
            self.maze[y][x - 1]["E"] = 0
        elif direction == "N":
            self.maze[y][x]["N"] = 0
            self.maze[y - 1][x]["S"] = 0
        elif direction == "S":
            self.maze[y][x]["S"] = 0
            self.maze[y + 1][x]["N"] = 0

    def close_wall(self, x: int, y: int, direction: str) -> None:
        """Close the wall between (x, y) and its neighbour."""
        if direction == "E":
            self.maze[y][x]["E"] = 1
            self.maze[y][x + 1]["W"] = 1
        elif direction == "W":
            self.maze[y][x]["W"] = 1
            self.maze[y][x - 1]["E"] = 1
        elif direction == "N":
            self.maze[y][x]["N"] = 1
            self.maze[y - 1][x]["S"] = 1
        elif direction == "S":
            self.maze[y][x]["S"] = 1
            self.maze[y + 1][x]["N"] = 1

    def get_neighbors(self, x: int, y: int) -> list[str]:
        """Return the directions from (x, y) that stay inside the maze."""
        neighbors = []

        if x < self.width - 1:
            neighbors.append("E")

        if x > 0:
            neighbors.append("W")

        if y < self.height - 1:
            neighbors.append("S")

        if y > 0:
            neighbors.append("N")

        return neighbors

    def visited_creation(self) -> list[list[bool]]:
        """Return a grid of False, one per cell."""
        visited = []

        for y in range(self.height):
            row = []
            for x in range(self.width):
                row.append(False)

            visited.append(row)

        return visited

    def get_unvisited_neighbors(
            self, x: int, y: int,
            visited: list[list[bool]]
            ) -> list[str]:
        """Return the directions from (x, y) to cells not yet visited."""
        neighbors = self.get_neighbors(x, y)
        unvisited = []

        for direction in neighbors:
            if direction == "E":
                if not visited[y][x + 1]:
                    unvisited.append("E")
            if direction == "W":
                if not visited[y][x - 1]:
                    unvisited.append("W")
            if direction == "N":
                if not visited[y - 1][x]:
                    unvisited.append("N")
            if direction == "S":
                if not visited[y + 1][x]:
                    unvisited.append("S")

        return unvisited

    def count_deadends(self) -> list[tuple[int, int]]:
        """Return the cells (outside the 42) with only one open wall."""
        list_deadends = []

        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.logo_cells:
                    continue
                connections = 0
                if self.maze[y][x]["E"] == 0:
                    connections += 1
                if self.maze[y][x]["W"] == 0:
                    connections += 1
                if self.maze[y][x]["N"] == 0:
                    connections += 1
                if self.maze[y][x]["S"] == 0:
                    connections += 1

                if connections == 1:
                    list_deadends.append((x, y))

        return list_deadends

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

    def get_logo_cells(self) -> list[tuple[int, int]]:
        """Return the "42" cells, centred with a free ring around them."""
        pattern = [
            "#...###",
            "#.....#",
            "###.###",
            "..#.#..",
            "..#.###"
        ]

        # The middle '.' of the pattern goes on the centre cell; with an
        # even width that is the left one of the two middle columns.
        start_x = (self.width - 1) // 2 - 3
        start_y = self.height // 2 - 2

        # Keep one free cell all around, or some '.' cells get walled in.
        if (
                start_x < 1 or start_y < 1
                or start_x + 7 > self.width - 1
                or start_y + 5 > self.height - 1
                ):
            return []

        logo_cells = []

        for y in range(5):
            for x in range(7):
                if pattern[y][x] == "#":
                    logo_cells.append((start_x + x, start_y + y))

        return logo_cells

    def generate_perfect_maze(self) -> list[list[dict[str, int]]]:
        """Carve a perfect maze with a depth-first search."""
        self.rng.seed(self.seed)
        self.maze = self.create_maze()
        visited = self.visited_creation()
        stack = []

        for x, y in self.logo_cells:
            visited[y][x] = True

        x = 0
        y = 0

        visited[y][x] = True

        while True:
            neighbors = self.get_unvisited_neighbors(x, y, visited)
            if neighbors:
                stack.append((x, y))
                direction = self.rng.choice(neighbors)

                self.open_wall(x, y, direction)
                if direction == "E":
                    x += 1
                elif direction == "W":
                    x -= 1
                elif direction == "N":
                    y -= 1
                elif direction == "S":
                    y += 1
            else:
                if not stack:
                    break
                x, y = stack.pop()

            visited[y][x] = True

        return self.maze

    def generate_imperfect_maze(self) -> list[list[dict[str, int]]]:
        """Build a maze with loops and almost no dead ends."""
        logo_cells = self.logo_cells
        self.maze = self.generate_perfect_maze()
        corners = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1)
        ]
        center = ((self.width - 1) // 2, self.height // 2)
        important_cells = corners + [center]

        extra_walls = (self.width * self.height) // 4
        opened = 0

        # Ensure corners and center have at least 2 connections
        for x, y in important_cells:
            if (x, y) in logo_cells:
                continue

            connections = 0

            for direction in ["N", "E", "S", "W"]:
                if self.maze[y][x][direction] == 0:
                    connections += 1

            if connections < 2:
                neighbors = self.get_neighbors(x, y)

                for direction in neighbors:
                    nx, ny = x, y
                    if direction == "E":
                        nx += 1
                    elif direction == "W":
                        nx -= 1
                    elif direction == "N":
                        ny -= 1
                    elif direction == "S":
                        ny += 1

                    if (nx, ny) in logo_cells:
                        continue

                    if self.maze[y][x][direction] == 1:
                        self.open_wall(x, y, direction)
                        connections += 1

                    if connections == 2:
                        break

        # Open random walls
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in logo_cells:
                    continue
                neighbors = self.get_neighbors(x, y)

                for direction in neighbors:
                    nx, ny = x, y
                    if direction == "E":
                        nx += 1
                    elif direction == "W":
                        nx -= 1
                    elif direction == "N":
                        ny -= 1
                    elif direction == "S":
                        ny += 1

                    if (nx, ny) in logo_cells:
                        continue

                    if (
                            self.maze[y][x][direction] == 1
                            and opened < extra_walls
                            ):
                        if self.rng.choice([True, False]):
                            self.open_wall(x, y, direction)

                            # Check for a fully open 3x3 area
                            if self.has_open_3x3():
                                self.close_wall(x, y, direction)
                            else:
                                opened += 1

        # Remove deadends
        dead_ends = self.count_deadends()

        for dead_x, dead_y in dead_ends:
            closed_walls = []
            neighbors = self.get_neighbors(dead_x, dead_y)

            for direction in neighbors:
                nx, ny = dead_x, dead_y

                if direction == "E":
                    nx += 1
                elif direction == "W":
                    nx -= 1
                elif direction == "N":
                    ny -= 1
                elif direction == "S":
                    ny += 1

                if (nx, ny) in logo_cells:
                    continue

                if self.maze[dead_y][dead_x][direction] == 1:
                    closed_walls.append(direction)
            self.rng.shuffle(closed_walls)

            for direction in closed_walls:
                self.open_wall(dead_x, dead_y, direction)

                if not self.has_open_3x3():
                    break

                self.close_wall(dead_x, dead_y, direction)
        return self.maze

    # for debugging
    def print_maze(self) -> None:
        """Print the maze in the terminal with ASCII walls."""
        for y in range(self.height):
            # Print north walls
            for x in range(self.width):
                print("+---" if self.maze[y][x]["N"] == 1 else "+   ", end="")
            print("+")

            # Print west and east walls
            for x in range(self.width):
                if all(self.maze[y][x][d] == 1 for d in ("N", "E", "S", "W")):
                    print("| # ", end="")
                else:
                    print(
                            "|   " if self.maze[y][x]["W"] == 1
                            else "    ", end=""
                            )
            print("|" if self.maze[y][self.width - 1]["E"] == 1 else " ")

        # Print bottom walls
        for x in range(self.width):
            print(
                    "+---" if self.maze[self.height - 1][x]["S"] == 1
                    else "+   ", end=""
                    )
        print("+")
