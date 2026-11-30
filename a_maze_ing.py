"""A-Maze-ing: generate a maze from a config file, save it, display it."""

import sys

from maze_io import load_config, write_maze
from mazegen import MazeGenerator
from render import display_maze


def save_maze(filename: str, generator: MazeGenerator) -> bool:
    """Write the maze to the output file, printing any error.

    Returns:
        True if the file was written, False otherwise.
    """
    try:
        write_maze(filename, generator)
    except OSError as e:
        print(f"Output error: cannot write '{filename}': {e.strerror}")
        return False
    return True


def main() -> int:
    """Run the program; return the process exit status."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        return 1
    try:
        config = load_config(sys.argv[1])
    except OSError as e:
        print(f"Configuration error: cannot read '{sys.argv[1]}': "
              f"{e.strerror}")
        return 1
    except ValueError as e:
        print("Configuration error:", e)
        return 1

    try:
        generator = MazeGenerator(
            config["WIDTH"],
            config["HEIGHT"],
            config["ENTRY"],
            config["EXIT"],
            config["PERFECT"],
            config["SEED"],
        )
        generator.generate()
    except ValueError as e:
        print("Generation error:", e)
        return 1

    if not generator.logo_cells:
        print("Error: maze too small for the 42 pattern (needs 9x7 or more)")

    output = config["OUTPUT_FILE"]
    if not save_maze(output, generator):
        return 1
    print(f"Maze written to {output} (seed {generator.seed})")

    display_maze(generator, lambda gen: save_maze(output, gen), "A-Maze-ing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
