"""Draw a maze in an MLX window with pixel-art tiles, and handle keys."""

import random
from typing import Any, Callable

from mazegen import MazeGenerator
from mazegen.grid import Cell

from .canvas import Canvas
from .constants import (
    BG_COLOR,
    ENTRY_COLOR,
    EXIT_COLOR,
    FLOOR_COLOR,
    FULL_REDRAW_SHARE,
    KEY_1,
    KEY_2,
    KEY_3,
    KEY_4,
    KEY_ESC,
    LOGO_COLOR,
    MARGIN,
    PATH_COLOR,
    SHADOW_COLOR,
    TITLE,
    WALL_PALETTE,
)
from .sprites import SPRITES, scale_pattern
from .tilemap import (
    Tilemap,
    build_tilemap,
    choose_tile_size,
    find_dirty,
    tilemap_size,
)

CONTROLS = (
    "=== A-Maze-ing === (keys work in the maze window)\n"
    "Press 1 => Re-generate maze\n"
    "Press 2 => Show / hide shortest path\n"
    "Press 3 => Change wall colours\n"
    "Press 4 => Quit (Esc or closing the window also quits)"
)

# Called with the generator after each re-generation.
NewMazeHook = Callable[[MazeGenerator], object]


class MazeRenderer:
    """Show a generated maze in a window opened on `canvas`.

    `on_new_maze(generator)` is called after each re-generation.
    """

    def __init__(
            self, canvas: Canvas, generator: MazeGenerator,
            on_new_maze: NewMazeHook | None = None,
            title: str = TITLE
            ) -> None:
        """Size the tiles for the screen and open the window."""
        self.canvas = canvas
        self.gen = generator
        self.on_new_maze = on_new_maze
        self.show_path = False
        self.color_index = 0
        self.path: list[Cell] = generator.solve()

        # Tile grid and tile size: see tilemap.py.
        tiles_w, tiles_h = tilemap_size(self.gen.width, self.gen.height)
        screen_w, screen_h = self.canvas.screen_size()
        self.tile = choose_tile_size(screen_w, screen_h, tiles_w, tiles_h)
        self.canvas.open(tiles_w * self.tile + 2 * MARGIN,
                         tiles_h * self.tile + 2 * MARGIN, title)
        self.canvas.set_key_hook(self.on_key)
        self.canvas.set_close_hook(self.on_close)

        self.sprites = self.build_sprites()
        # What is on screen now: the tile names last drawn (None = the
        # image is empty), and the sprites whose picture changed since.
        self.drawn: Tilemap | None = None
        self.stale: set[str] = set()

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def build_sprites(self) -> dict[str, list[bytes]]:
        """Return each sprite as `self.tile` rows of pixel bytes."""
        colors = {
            ".": FLOOR_COLOR,
            "w": WALL_PALETTE[self.color_index],
            "s": SHADOW_COLOR,
            "l": LOGO_COLOR,
            "p": PATH_COLOR,
            "g": ENTRY_COLOR,
            "r": EXIT_COLOR,
        }
        sprites: dict[str, list[bytes]] = {}
        for name, pattern in SPRITES.items():
            sprites[name] = [
                b"".join(self.canvas.pixels(colors[letter], 1)
                         for letter in row)
                for row in scale_pattern(pattern, self.tile)
            ]
        return sprites

    def draw_tile(self, tx: int, ty: int, name: str) -> None:
        """Draw one tile (one copy per sprite row)."""
        x = MARGIN + tx * self.tile
        y = MARGIN + ty * self.tile
        for r, row in enumerate(self.sprites[name]):
            self.canvas.put_row(x, y + r, row)

    def draw_all(self, tiles: Tilemap) -> None:
        """Draw every tile (one copy per screen line)."""
        self.canvas.clear(BG_COLOR)
        for ty, names in enumerate(tiles):
            row_sprites = [self.sprites[name] for name in names]
            top = MARGIN + ty * self.tile
            for r in range(self.tile):
                # One screen line across a whole row of tiles: row r of
                # every tile's sprite, glued together, copied at once.
                line = b"".join(sprite[r] for sprite in row_sprites)
                self.canvas.put_row(MARGIN, top + r, line)

    def render(self) -> None:
        """Update the window: redraw dirty tiles, or all if many changed."""
        tiles = build_tilemap(self.gen, self.path if self.show_path else [])
        self.canvas.wait_writable()
        if self.drawn is None:
            self.draw_all(tiles)
        else:
            dirty = find_dirty(self.drawn, tiles, self.stale)
            total = len(tiles) * len(tiles[0])
            if len(dirty) > FULL_REDRAW_SHARE * total:
                self.draw_all(tiles)
            else:
                for tx, ty in dirty:
                    self.draw_tile(tx, ty, tiles[ty][tx])
        self.drawn = tiles
        self.stale.clear()
        self.canvas.flush()

    # ------------------------------------------------------------------
    # Actions and hooks
    # ------------------------------------------------------------------
    def regenerate(self) -> None:
        """Generate a new maze with a fresh random seed."""
        self.gen.seed = random.randrange(1_000_000_000)
        self.gen.generate()
        self.path = self.gen.solve()
        print(f"New maze (seed {self.gen.seed})")
        if self.on_new_maze is not None:
            self.on_new_maze(self.gen)

    def on_key(self, keycode: int, param: Any) -> None:
        """Handle a key release."""
        if keycode == KEY_1:
            self.regenerate()
        elif keycode == KEY_2:
            self.show_path = not self.show_path
        elif keycode == KEY_3:
            self.color_index = (self.color_index + 1) % len(WALL_PALETTE)
            self.sprites = self.build_sprites()
            self.stale.add("wall")
        elif keycode in (KEY_4, KEY_ESC):
            self.canvas.stop()
            return
        else:
            return
        self.render()

    def on_close(self, param: Any) -> None:
        """Stop the loop when the window is closed."""
        self.canvas.stop()

    def run(self) -> None:
        """Draw the maze, then handle events until quit."""
        print(CONTROLS)
        self.render()
        self.canvas.loop()


def display_maze(
        generator: MazeGenerator, on_new_maze: NewMazeHook | None = None,
        title: str = TITLE
        ) -> None:
    """Show a generated maze; the `with` always frees MLX."""
    try:
        with Canvas() as canvas:
            MazeRenderer(canvas, generator, on_new_maze, title).run()
    except (RuntimeError, OSError, ImportError) as e:
        print("Rendering error:", e)
