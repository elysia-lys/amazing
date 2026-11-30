*This project has been created as part of the 42 curriculum by yeliew, lanusri-.*

# A-Maze-ing

## 1. Description

A-Maze-ing is a Python project that generates configurable perfect and imperfect mazes based on user-defined settings.

The generator supports custom dimensions, entry and exit positions, random seeds and a 42 pattern. It also provides a reusable `MazeGenerator` class that can be imported into other Python projects.

### Features
- Perfect maze generation using DFS with backtracking.
- Imperfect maze generation with additional routes.
- Custom maze dimensions, entry and exit positions.
- Reproducible generation using a random seed.
- 42 pattern integration.
- Reusable Python module and package distribution.
- Hexadecimal output file with the shortest path.
- Pixel-art graphical display with the MiniLibX (MLX), in Catppuccin Mocha colours.

## 2. Instructions

### Requirements
- Python 3.10+, `make`, `git`, and a graphical session (X11 or XWayland)
- The system libraries MLX needs:

| System | Command |
|---|---|
| Ubuntu / Debian | `sudo apt install libxcb1 libxcb-keysyms1 libvulkan1 zlib1g libbsd0` |
| Fedora | `sudo dnf install libxcb xcb-util-keysyms vulkan-loader zlib libbsd` |
| Arch | `sudo pacman -S libxcb xcb-util-keysyms vulkan-icd-loader zlib libbsd` |

### Installation

```bash
git clone <repository> a-maze-ing && cd a-maze-ing
make run              # installs everything the first time, then runs
```

`make install` (run automatically by `make run`, `make lint`, ...) creates
`.venv`, installs flake8, mypy and build, then the MLX wheel for your system:
`mlx_src/fedora/` on Fedora-like systems, `mlx_src/ubuntu/` otherwise
(override: `make install MLX_WHEEL=<path>`). It only runs once.

To also use the environment in your shell (`python`, `flake8`, ...):

```bash
source setup.sh       # make install + activate .venv
```

### Execution

```bash
python3 a_maze_ing.py config.txt
```

The maze is written to `OUTPUT_FILE`, then shown in an MLX window, with the
entry marked **S** (start) and the exit **E** (end).
Keys, with the maze window focused (they are also printed in the terminal):

| Key | Action |
|---|---|
| `1` | Re-generate a new maze (new random seed, output file rewritten) |
| `2` | Show / hide the shortest path |
| `3` | Rotate the wall colours |
| `4` or `Esc` | Quit (closing the window also quits) |

### Project Structure

```
a_maze_ing.py      main program (python3 a_maze_ing.py config.txt)
config.txt         default configuration
mazegen/           reusable maze generator (built into the .whl)
maze_io/           reads config.txt, writes the hexadecimal output file
render/            MLX window: drawing and key handling
mlx_src/           MLX wheels for Ubuntu and Fedora
docs/              CHANGES.md, SUMMARY.md
```

### Makefile Commands

| Command | Description |
|---|---|
| `make install` | Create `.venv` and install the tools and MLX (once; the other rules call it) |
| `make run` | Run the program |
| `make debug` | Run the program in debug mode |
| `make clean` | Remove generated files |
| `make lint` | Run Flake8 and Mypy |
| `make lint-strict` | Run strict code checks |
| `make build` | Build the reusable package (`mazegen-1.0.0-py3-none-any.whl` at the repository root) |

## 3. Configuration File

The program uses a `KEY=VALUE` configuration file.

### Example

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

### Parameters

| Parameter | Description |
|---|---|
| `WIDTH` | Maze width |
| `HEIGHT` | Maze height |
| `ENTRY` | Starting coordinates (`x,y`) |
| `EXIT` | Ending coordinates (`x,y`) |
| `OUTPUT_FILE` | Output file path |
| `PERFECT` | `True` for perfect, `False` for imperfect |
| `SEED` | Optional random seed for reproducible generation (missing or empty = random) |

`WIDTH`, `HEIGHT`, `ENTRY`, `EXIT`, `OUTPUT_FILE` and `PERFECT` are mandatory. Blank lines and lines beginning with `#` are ignored. Dimensions and coordinates are validated before generation: the entry and the exit must be different cells inside the maze, and not cells of the 42 pattern. The 42 pattern needs a maze of at least 9x7 cells; smaller mazes are generated without it and an error message is printed.

## 4. Maze Generation Algorithm

### Perfect Maze — DFS with Backtracking

The perfect maze uses Depth-First Search (DFS) with backtracking. Starting from a cell, the algorithm visits unvisited neighbours and removes the wall between connected cells. When no unvisited neighbours remain, it backtracks until all cells have been visited.

This algorithm was chosen because it is straightforward to implement, requires relatively simple data structures and naturally produces a connected maze with a unique path between any two cells.

### Imperfect Maze

The imperfect maze starts with a perfect maze. Additional walls are opened to create loops and alternative routes while respecting the maze constraints.

### Random Seed

A random seed controls the random choices made during generation. Using the same seed and configuration allows the same maze to be reproduced.

## 5. Reusable Code

The reusable component is the `mazegen` package (folder `mazegen/`). Its only class is `MazeGenerator` (`mazegen/generator.py`); the other files of the package are helpers (grid directions, 42 pattern, shortest path). It does not depend on the rest of the project.

### Build and install

```bash
make build                                    # creates mazegen-1.0.0-py3-none-any.whl
pip install mazegen-1.0.0-py3-none-any.whl    # in the other project's virtualenv
```

### Example

```python
from mazegen import MazeGenerator, path_to_letters

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=True,
    seed=42
)
maze = generator.generate()       # same seed + same settings = same maze

print(maze[0][0])                 # {'N': 1, 'E': 0, 'S': 1, 'W': 1}
path = generator.solve()          # [(0, 0), (1, 0), ...] from entry to exit
print(path_to_letters(path))      # e.g. "EESE..."
```

- Custom parameters: `width`, `height`, `entry`, `exit`, `perfect` (`True` = one single path, `False` = loops and almost no dead ends) and `seed` (`None` = random seed, stored afterwards in `generator.seed`).
- Structure: `generator.maze[y][x]` is a dict with the keys `"N"`, `"E"`, `"S"`, `"W"`; `1` means the wall is closed, `0` open. `generator.logo_cells` lists the closed cells of the 42 pattern.
- Solution: `generator.solve()` returns the shortest path as a list of `(x, y)` cells, and `path_to_letters()` converts it to `N`/`E`/`S`/`W` moves.

The same documentation is in the package's docstring (`help(mazegen)`). The package is released under the MIT License to permit reuse and distribution in other projects.

## 6. Teamwork and Project Management

### 6.1 Division of Responsibilities

The project was divided between two team members according to the main components of the application.

| Component | yeliew | lanusri- |
|---|---|---|
| Perfect maze generation | ✓ | |
| Imperfect maze generation | ✓ | |
| DFS and backtracking | ✓ | |
| Maze structure and wall management | ✓ | |
| 42 pattern generation | ✓ | |
| Configuration reading and validation | ✓ | |
| Reusable `MazeGenerator` class | ✓ | |
| Python package and distribution | ✓ | |
| Hexadecimal output format | | ✓ |
| Output file generation | | ✓ |
| Maze visualisation | | ✓ |
| User interaction | | ✓ |
| Integration and final testing | ✓ | ✓ |

### 6.2 Project Planning

The initial plan was to divide the project into maze generation and maze presentation. Each member would develop their assigned components before integrating them into the main application.

The development process took longer than initially expected due to debugging,
refining the maze generation logic, and integrating both parts of the project. 
Yeliew part required additional testing, especially for handling dead ends, 
opening extra paths in imperfect mazes, and ensuring the 42 pattern did not 
interfere with maze generation.

Lanusri- also needed time to implement and refine the hexadecimal output format, 
maze visualisation, and user interaction. 
Some adjustments were made along the way as issues were 
discovered during integration and testing. 

Overall, more time was spent debugging and ensuring both parts worked together 
correctly than originally planned.

### 6.3 What Worked Well

- Dividing responsibilities allowed both members to work on separate components.
- Separating maze generation into its own module improved code organisation and reusability.
- Testing individual components helped identify issues during development.

### 6.4 What Could Be Improved

- Earlier integration could reduce compatibility issues between components.
- More time could be allocated for testing edge cases and larger mazes.
- Clearer initial planning could help manage development time.

### 6.5 Tools Used

| Tool | Purpose |
|---|---|
| Flake8 | Code style checking |
| Mypy | Static type checking |
| pip | Dependency management |
| Python Build | Package distribution |

## 7. Resources

### Documentation
- [Python Documentation](https://docs.python.org/3/)
- [Python Random Module](https://docs.python.org/3/library/random.html)
- [Python Typing Documentation](https://docs.python.org/3/library/typing.html)
- [Python Packaging Guide](https://packaging.python.org/)
- [License.md template](https://github.com/spatie/temporary-directory/blob/main/LICENSE.md)

### AI Usage

ChatGPT was used as a learning and development assistant throughout the project.

It helped with:
- Understanding Python concepts, classes and data structures.
- Learning DFS and backtracking.
- Discussing maze generation approaches and constraints.
- Understanding type annotations and resolving Flake8 and Mypy errors.
- Debugging unexpected behaviour and exploring possible solutions.
- Understanding Python packaging and reusable modules.
- Organising project documentation.

Claude (Anthropic) was used to refactor the project into smaller modules (the `mazegen` package),
to write the MLX image-buffer rendering and its pixel-art tiles (`render/`) and 
the hexadecimal output file, and to fix bugs found against the subject; 
every change is listed in `docs/CHANGES.md` and explained in `docs/SUMMARY.md`.

AI suggestions were reviewed and tested before being incorporated into the project.
