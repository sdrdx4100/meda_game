"""Global constants for Gear Fighters."""

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
TILE_SIZE = 32
FPS = 60

GAME_TITLE = "GEAR FIGHTERS -ギアファイターズ-"

# --- Colors (R, G, B) ---
BLACK = (10, 10, 14)
WHITE = (245, 245, 245)
GRAY = (120, 120, 130)
DARK_GRAY = (50, 50, 58)
LIGHT_GRAY = (190, 190, 198)
RED = (220, 60, 60)
DARK_RED = (140, 30, 30)
GREEN = (70, 200, 110)
DARK_GREEN = (30, 110, 60)
BLUE = (70, 130, 220)
DARK_BLUE = (30, 60, 120)
YELLOW = (240, 210, 70)
ORANGE = (230, 140, 60)
CYAN = (80, 210, 210)
PURPLE = (150, 90, 200)
PANEL_BG = (24, 26, 40)
PANEL_BORDER = (90, 100, 140)
HP_GREEN = (90, 210, 110)
HP_YELLOW = (230, 200, 60)
HP_RED = (220, 70, 70)

# --- Part slots ---
SLOT_HEAD = "head"
SLOT_RIGHT_ARM = "right_arm"
SLOT_LEFT_ARM = "left_arm"
SLOT_LEGS = "legs"
PART_SLOTS = [SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS]

SLOT_LABEL_JP = {
    SLOT_HEAD: "頭部",
    SLOT_RIGHT_ARM: "右腕",
    SLOT_LEFT_ARM: "左腕",
    SLOT_LEGS: "脚部",
}

ATTACK_SLOTS = [SLOT_RIGHT_ARM, SLOT_LEFT_ARM]

# --- Part categories (flavor + minor rules) ---
CATEGORY_SHOOTING = "shooting"
CATEGORY_MELEE = "melee"
CATEGORY_SUPPORT = "support"

# --- Battle constants ---
GAUGE_MAX = 1000.0
CHARGE_MAX = 1000.0
BASE_GAUGE_SPEED = 60.0  # gauge units per second baseline

# --- Game states ---
STATE_TITLE = "title"
STATE_OVERWORLD = "overworld"
STATE_BATTLE = "battle"
STATE_DIALOGUE = "dialogue"
STATE_SHOP = "shop"
STATE_EQUIP = "equip"
STATE_GAME_OVER = "game_over"
STATE_ENDING = "ending"

SAVE_DIR = "saves"
SAVE_FILE = "savegame.json"
