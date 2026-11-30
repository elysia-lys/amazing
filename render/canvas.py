"""MLX window + one image used as frame buffer."""

# import os
import struct
from functools import lru_cache
from types import TracebackType
from typing import Any, Callable

EVENT_CLOSE = 33


@lru_cache(maxsize=256)
def pixel_row(fmt: str, color: int, count: int) -> bytes:
    """Cache pixel generation"""
    return struct.pack(fmt, color) * count


class Canvas:
    """Canvas -> MLX connection, window, image. Used as a context manager."""

    def __init__(self) -> None:
        from mlx import Mlx

        self.m = Mlx()
        self.mlx: Any = self.m.mlx_init()
        self.win: Any = None
        self.img: Any = None
        self.width = 0
        self.height = 0
        self.buf = bytearray()
        self.bpp = 4
        self.line = 0
        self.fmt = "<I"

    def screen_size(self) -> tuple[int, int]:
        """Return the screen size, or (0, 0) if unknown."""
        ret, width, height = self.m.mlx_get_screen_size(self.mlx)
        if ret != 0:
            return 0, 0
        return width, height

    def open(self, width: int, height: int, title: str) -> None:
        """Create the window and a image same size as that."""
        self.win = self.m.mlx_new_window(self.mlx, width, height, title)
        self.img = self.m.mlx_new_image(self.mlx, width, height)
        if not self.win or not self.img:
            raise RuntimeError("cannot create the MLX window or image")

        buf, bpp, line, fmt = self.m.mlx_get_data_addr(self.img)
        self.width = width
        self.height = height
        self.buf = buf
        self.bpp = bpp // 8  # bytes per pixel (4)
        self.line = line  # bytes per image row
        self.fmt = "<I" if fmt == 0 else ">I"

    def __enter__(self) -> "Canvas":
        """Return the canvas."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Free MLX resources."""
        self.destroy()

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def wait_writable(self) -> None:
        """Wait until MLX has finished reading the last flushed image."""
        self.m.mlx_sync(self.mlx, self.m.SYNC_IMAGE_WRITABLE, self.img)

    def clear(self, color: int) -> None:
        """Fill the whole image with one colour."""
        row = self.pixels(color, self.line // self.bpp)
        self.buf[:] = row * self.height

    def pixels(self, color: int, count: int) -> bytes:
        """Return `count` pixels of `color` in this image's byte order."""
        return pixel_row(self.fmt, color, count)

    def put_row(self, x: int, y: int, data: bytes) -> None:
        """Copy pixel bytes into the image at (x, y), clipped to the image."""
        if not 0 <= y < self.height or not 0 <= x < self.width:
            return
        data = data[: (self.width - x) * self.bpp]
        start = y * self.line + x * self.bpp
        self.buf[start: start + len(data)] = data

    def flush(self) -> None:
        """Send the whole image to the window (one MLX call)."""
        self.m.mlx_put_image_to_window(self.mlx, self.win, self.img, 0, 0)

    # ------------------------------------------------------------------
    # Events (Wrappers so nicer)
    # ------------------------------------------------------------------
    def set_key_hook(self, callback: Callable[[int, Any], None]) -> None:
        """Call `f(keycode, None)` on key release."""
        self.m.mlx_key_hook(self.win, callback, None)

    def set_close_hook(self, callback: Callable[[Any], None]) -> None:
        """Call `f(None)` when the window is closed."""
        self.m.mlx_hook(self.win, EVENT_CLOSE, 0, callback, None)

    def loop(self) -> None:
        """Run loop until stop() is called."""
        self.m.mlx_loop(self.mlx)

    def stop(self) -> None:
        """Stop loop"""
        self.m.mlx_loop_exit(self.mlx)

    def destroy(self) -> None:
        """Free the image, the window and the MLX connection."""
        if self.img:
            self.m.mlx_destroy_image(self.mlx, self.img)
            self.img = None
        if self.win:
            self.m.mlx_destroy_window(self.mlx, self.win)
            self.win = None
        if self.mlx:
            self.m.mlx_release(self.mlx)
            self.mlx = None
