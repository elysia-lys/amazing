"""Constants shared by the MLX rendering modules."""

TITLE = "A-Maze-ing"

KEY_1 = 49
KEY_2 = 50
KEY_3 = 51
KEY_4 = 52
KEY_ESC = 65307

SCREEN_FILL = 0.9
FALLBACK_SCREEN = (1280, 800)
MARGIN = 10
MAX_SCALE = 8
FULL_REDRAW_SHARE = 0.1

CRUST = 0xFF11111B
BASE = 0xFF1E1E2E
MAUVE = 0xFFCBA6F7
LAVENDER = 0xFFB4BEFE
BLUE = 0xFF89B4FA
SKY = 0xFF89DCEB
TEAL = 0xFF94E2D5
PINK = 0xFFF5C2E7
PEACH = 0xFFFAB387
YELLOW = 0xFFF9E2AF
GREEN = 0xFFA6E3A1
RED = 0xFFF38BA8

BG_COLOR = CRUST  # window margin
FLOOR_COLOR = BASE  # open corridors
SHADOW_COLOR = CRUST  # bottom/right edge of wall and 42 blocks
LOGO_COLOR = PEACH  # the "42" blocks
PATH_COLOR = YELLOW  # pellets of the shortest path
ENTRY_COLOR = GREEN  # the "S" (start) on the entry
EXIT_COLOR = RED  # the "E" (end) on the exit

WALL_PALETTE: list[int] = [MAUVE, LAVENDER, BLUE, SKY, TEAL, PINK]
