"""Read, convert and validate the KEY=VALUE configuration file."""

from typing import Any

REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]


def read_config(filename: str) -> dict[str, Any]:
    """Read the KEY=VALUE pairs of the config file.

    Empty lines and lines starting with '#' are ignored.

    Args:
        filename: Path of the configuration file.

    Returns:
        The raw values, as strings, by key.

    Raises:
        OSError: If the file cannot be opened.
        ValueError: If a line has no '=' or a mandatory key is missing.
    """
    config: dict[str, Any] = {}

    with open(filename, "r") as file:
        content = file.read()

    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"Expected KEY=VALUE, got '{line}'")

        key, value = line.split("=", 1)
        config[key.strip()] = value.strip()

    for key in REQUIRED_KEYS:
        if key not in config:
            raise ValueError(f"Missing configuration key: {key}")

    return config


def to_int(value: str, key: str) -> int:
    """Convert a value to int, with an error message naming the key."""
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{key} must be an integer, got '{value}'")


def to_coordinates(value: str, key: str) -> tuple[int, int]:
    """Convert "x,y" to a (x, y) tuple of ints."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} must be 'x,y', got '{value}'")
    return to_int(parts[0], key), to_int(parts[1], key)


def convert_config(config: dict[str, Any]) -> dict[str, Any]:
    """Convert the raw string values to their real types (in place).

    Raises:
        ValueError: If a value has the wrong format.
    """
    config["WIDTH"] = to_int(config["WIDTH"], "WIDTH")
    config["HEIGHT"] = to_int(config["HEIGHT"], "HEIGHT")
    config["ENTRY"] = to_coordinates(config["ENTRY"], "ENTRY")
    config["EXIT"] = to_coordinates(config["EXIT"], "EXIT")

    perfect = config["PERFECT"].lower()
    if perfect not in ("true", "false"):
        raise ValueError(f"PERFECT must be True or False, got '{perfect}'")
    config["PERFECT"] = perfect == "true"

    # SEED is optional: missing or empty means "pick a random seed".
    seed = config.get("SEED", "")
    config["SEED"] = to_int(seed, "SEED") if seed else None

    return config


def validate_config(config: dict[str, Any]) -> None:
    """Check that the converted values describe a possible maze.

    Raises:
        ValueError: With a message describing the first problem found.
    """
    if config["WIDTH"] <= 0:
        raise ValueError("Invalid Width size")
    if config["HEIGHT"] <= 0:
        raise ValueError("Invalid Height size")

    x, y = config["ENTRY"]
    if x >= config["WIDTH"] or x < 0:
        raise ValueError("Invalid x entry")
    if y >= config["HEIGHT"] or y < 0:
        raise ValueError("Invalid y entry")

    a, b = config["EXIT"]
    if a >= config["WIDTH"] or a < 0:
        raise ValueError("Invalid x exit")
    if b >= config["HEIGHT"] or b < 0:
        raise ValueError("Invalid y exit")

    if config["ENTRY"] == config["EXIT"]:
        raise ValueError("Entry and Exit cannot be the same")

    if not config["OUTPUT_FILE"].endswith(".txt"):
        raise ValueError("Invalid file")


def load_config(filename: str) -> dict[str, Any]:
    """Read, convert and validate a configuration file.

    Raises:
        OSError: If the file cannot be read.
        ValueError: If the content is invalid.
    """
    config = read_config(filename)
    convert_config(config)
    validate_config(config)
    return config
