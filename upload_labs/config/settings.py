"""
Upload Labs - Game Settings and Constants
"""

# Screen settings
SCREEN_WIDTH = 1600
SCREEN_HEIGHT = 900
FPS = 60
SAVE_VERSION = "1.0.0"

# Grid settings
GRID_SIZE = 64  # Size of each grid cell
GRID_COLOR = (40, 40, 50)
GRID_LINE_WIDTH = 1

# Camera settings
CAMERA_SPEED = 500
ZOOM_SPEED = 0.1
MIN_ZOOM = 0.5
MAX_ZOOM = 2.0

# Theme colors
THEME = {
    # Backgrounds
    "bg_dark": (20, 20, 30),
    "bg_panel": (30, 30, 45),
    "bg_card": (40, 40, 60),

    # Accents
    "accent_blue": (80, 150, 255),
    "accent_green": (100, 255, 150),
    "accent_purple": (200, 100, 255),
    "accent_gold": (255, 215, 0),
    "accent_red": (255, 80, 80),

    # Text
    "text_primary": (255, 255, 255),
    "text_secondary": (180, 180, 200),
    "text_disabled": (100, 100, 120),

    # UI States
    "button_normal": (60, 60, 90),
    "button_hover": (80, 80, 120),
    "button_active": (100, 100, 150),
    "button_disabled": (40, 40, 60),

    # Building categories
    "infrastructure": (255, 180, 0),
    "downloader": (100, 200, 255),
    "processor": (150, 100, 255),
    "quality": (255, 100, 200),
    "uploader": (100, 255, 150),
    "collector": (255, 215, 0),
    "research": (200, 100, 255),
    "crypto": (255, 180, 0),

    # Resources
    "money": (100, 255, 100),
    "gems": (255, 100, 255),
    "research": (100, 200, 255),
    "prestige": (255, 215, 0),
    "bandwidth_down": (100, 200, 255),
    "bandwidth_up": (255, 150, 100),
    "electricity": (255, 255, 100),

    # File types
    "file_text": (200, 200, 200),
    "file_image": (100, 200, 255),
    "file_audio": (255, 150, 100),
    "file_video": (255, 100, 200),
    "file_corrupted": (255, 80, 80),
}

# Building sizes (in grid cells)
BUILDING_SIZES = {
    "1x1": (1, 1),
    "1x2": (1, 2),
    "2x1": (2, 1),
    "2x2": (2, 2),
    "3x3": (3, 3),
}

# Connection settings
CONNECTION_WIDTH = 4
CONNECTION_SPEED = 200  # pixels per second for flow animation
CONNECTION_COLORS = {
    "bandwidth_down": (100, 200, 255),
    "bandwidth_up": (255, 150, 100),
    "text": (200, 200, 200),
    "image": (100, 200, 255),
    "audio": (255, 150, 100),
    "video": (255, 100, 200),
    "money": (100, 255, 100),
    "electricity": (255, 255, 100),
}

# UI Layout
UI_PANEL_WIDTH = 400
UI_PANEL_PADDING = 20
UI_BUTTON_HEIGHT = 50
UI_BUTTON_SPACING = 10

HOTBAR_HEIGHT = 100
HOTBAR_SLOT_SIZE = 80
HOTBAR_SLOT_SPACING = 10

TOP_BAR_HEIGHT = 60

# Gameplay constants
STARTING_MONEY = 1000.0
MAX_BUILDINGS = 100
MAX_CONNECTIONS = 500

# Prestige
PRESTIGE_MIN_LIFETIME = 10_000_000  # $10M minimum

# File processing
FILE_TYPES = ["text", "image", "audio", "video"]
FILE_BASE_VALUES = {
    "text": 1,
    "image": 5,
    "audio": 25,
    "video": 100,
}

# Audio
DEFAULT_MASTER_VOLUME = 1.0
DEFAULT_SFX_VOLUME = 1.0
DEFAULT_MUSIC_VOLUME = 0.5
