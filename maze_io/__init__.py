"""The program's files: config.txt in, hexadecimal maze file out."""

from .config import load_config
from .output import write_maze

__all__ = ["load_config", "write_maze"]
