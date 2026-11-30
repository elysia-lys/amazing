"""What to draw: the maze as (2W + 1) x (2H + 1) tile names (no MLX)."""

from typing import TypeAlias

from mazegen import MazeGenerator
from mazegen.grid import DIRECTIONS, Cell

from .constants import FALLBACK_SCREEN, MARGIN, MAX_SCALE, SCREEN_FILL
from .sprites import ART_SIZE

# tilemap[ty][tx] = sprite name of tile (tx, ty).
Tilemap: TypeAlias = list[list[str]]


def tilemap_size(width: int, height: int) -> tuple[int, int]:
    """How many tiles the tilemap have"""
    return 2 * width + 1, 2 * height + 1


def choose_tile_size(
        screen_w: int,
        screen_h: int,
        tiles_w: int,
        tiles_h: int
        ) -> int:
    """How many pixel is one single tile"""
    # If dunno size, then use default
    if screen_w <= 0 or screen_h <= 0:
        screen_w, screen_h = FALLBACK_SCREEN
    # maximum tile size be so full maze can fit
    fit = min(
        (int(screen_w * SCREEN_FILL) - 2 * MARGIN) // tiles_w,
        (int(screen_h * SCREEN_FILL) - 2 * MARGIN) // tiles_h,
    )
    # does that maximum size at least fit 6 pixel
    # if not then just use fit and squish it
    if fit >= ART_SIZE:
        return min(fit // ART_SIZE, MAX_SCALE) * ART_SIZE
    return max(1, fit)


def build_tilemap(generator: MazeGenerator, path: list[Cell]) -> Tilemap:
    """maze -> tilemap, fill in the tiles in tilemap"""
    gen = generator
    logo = set(gen.logo_cells)
    # make all tiles walls
    tiles_w, tiles_h = tilemap_size(gen.width, gen.height)
    tiles = [["wall"] * tiles_w for _ in range(tiles_h)]

    for y in range(gen.height):
        for x in range(gen.width):
            # cell position -> tile position (offset by border etc)
            tx, ty = 2 * x + 1, 2 * y + 1
            # logo stuff. if right or lower is logo, anything between fill also
            if (x, y) in logo:
                tiles[ty][tx] = "logo"
                if (x + 1, y) in logo:
                    tiles[ty][tx + 1] = "logo"
                if (x, y + 1) in logo:
                    tiles[ty + 1][tx] = "logo"
                continue
            # make tile into floor and make slots floor if open
            tiles[ty][tx] = "floor"
            for direction, (dx, dy) in DIRECTIONS.items():
                if gen.maze[y][x][direction] == 0:
                    tiles[ty + dy][tx + dx] = "floor"

    # path stuff
    for x, y in path:
        tiles[2 * y + 1][2 * x + 1] = "path"
    for (x1, y1), (x2, y2) in zip(path, path[1:]):
        # Tile between two cells = average of their tiles.
        tiles[y1 + y2 + 1][x1 + x2 + 1] = "path"

    # entry and exit
    ex, ey = gen.entry
    gx, gy = gen.exit
    tiles[2 * ey + 1][2 * ex + 1] = "entry"
    tiles[2 * gy + 1][2 * gx + 1] = "exit"

    return tiles


def find_dirty(
        old: Tilemap,
        new: Tilemap,
        stale: set[str]
        ) -> list[tuple[int, int]]:
    """Return the (tx, ty) tiles to redraw.

    Dirty = name changed from `old` to `new`, or sprite name in `stale`.
    """
    dirty: list[tuple[int, int]] = []
    for ty, (old_row, new_row) in enumerate(zip(old, new)):
        if old_row == new_row and not stale:
            continue
        for tx, (before, after) in enumerate(zip(old_row, new_row)):
            if before != after or after in stale:
                dirty.append((tx, ty))
    return dirty
