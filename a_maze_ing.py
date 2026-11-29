"""A-Maze-ing: generate a maze from a config file, save it, display it."""

import importlib
import sys

from maze_io import load_config, write_maze
from mazegen import MazeGenerator
from render import display_maze

# TEMPORARY, to compare the generators: optional 2nd argument
#   python3 a_maze_ing.py config.txt mazegen_old   (original logic)
#   python3 a_maze_ing.py config.txt mazegen_new   (fixed logic, default)
# The subject allows only the config file as argument: remove before
# submitting.
GENERATORS = {"mazegen_new": "mazegen", "mazegen_old": "mazegen_old"}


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
    if len(sys.argv) not in (2, 3):
        print("Usage: python3 a_maze_ing.py <config_file> "
              "[mazegen_old|mazegen_new]")
        return 1
    variant = sys.argv[2] if len(sys.argv) == 3 else "mazegen_new"
    if variant not in GENERATORS:
        print(f"Unknown generator '{variant}': "
              "use mazegen_old or mazegen_new")
        return 1
    # Same as `import mazegen` / `import mazegen_old`, chosen at run time.
    generator_class = importlib.import_module(
        GENERATORS[variant]).MazeGenerator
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
        generator = generator_class(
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
    print(f"[{variant}] Maze written to {output} (seed {generator.seed})")

    display_maze(generator, lambda gen: save_maze(output, gen),
                 f"A-Maze-ing ({variant})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
