"""
Pixel-art tiles, Letter:
'.' floor, 'w' wall, 's' shadow, 'l' 42, 'p' path, 'g' entry "S", 'r' exit "E".
"""

ART_SIZE = 6

SPRITES: dict[str, list[str]] = {
    "floor": [
        "......",
        "......",
        "......",
        "......",
        "......",
        "......",
    ],
    "wall": [
        "wwwwws",
        "wwwwws",
        "wwwwws",
        "wwwwws",
        "wwwwws",
        "ssssss",
    ],
    "logo": [
        "llllls",
        "llllls",
        "llllls",
        "llllls",
        "llllls",
        "ssssss",
    ],
    "path": [
        "......",
        "......",
        "..pp..",
        "..pp..",
        "......",
        "......",
    ],
    "entry": [
        "......",
        ".gggg.",
        ".g....",
        ".gggg.",
        "....g.",
        ".gggg.",
    ],
    "exit": [
        "......",
        ".rrrr.",
        ".r....",
        ".rrr..",
        ".r....",
        ".rrrr.",
    ],
}


def scale_pattern(pattern: list[str], size: int) -> list[str]:
    """Resize a square letter pattern to size x size."""
    n = len(pattern)
    return [
        "".join(pattern[row * n // size][col * n // size]
                for col in range(size))
        for row in range(size)
    ]
