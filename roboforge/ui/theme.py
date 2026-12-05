from pathlib import Path

# background colors
BACKGROUND = (250, 241, 220)
PANEL_BACKGROUND = (255, 249, 235)

# accent colors
PRIMARY = (38, 79, 160)
SECONDARY = (255, 211, 77)
PRIMARY_HOVER = (28, 61, 135)
SECONDARY_HOVER = (245, 190, 48)

# text and header
TEXT_ON_BEIGE = (22, 39, 78)
TEXT_ON_BLUE = (255, 252, 245)
PANEL_HEADER_HEIGHT = 52

# status colors
SUCCESS = (56, 176, 23)
ERROR = (218, 91, 91)

# other colors
BORDER_COLOR = (205, 208, 215)
SELECTED_COLOR = (205, 221, 250)
BUTTON_COLOR = (190, 190, 190)

# layout constants
PADDING = 16
PANEL_RADIUS = 12
BUTTON_RADIUS = 8

# font related
FONT_SMALL = 14
FONT_MEDIUM = 18
FONT_LARGE = 24
FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
FONT_TITLE = FONT_DIR / "Sora-Bold.ttf"
FONT_BRAND = FONT_DIR / "Sora-ExtraBold.ttf"
FONT_BODY = FONT_DIR / "JetBrainsMono-Regular.ttf"
FONT_BODY_MEDIUM = FONT_DIR / "JetBrainsMono-Medium.ttf"

# handling shadows
SHADOW_BLUR = 12
SHADOW_COLOR = (26, 46, 82, 100)
SHADOW_OFFSET = (4, 8)

# graphics
GRAPHICS_DIR = Path(__file__).resolve().parent.parent / "assets" / "graphics"

# navigation bar
NAV_HEIGHT = 72

# notification colors
NOTIFICATION_ERROR = (180, 37, 55)
NOTIFICATION_WARNING = (175, 130, 35)
NOTIFICATION_ROBOT_ERROR = (255, 175, 175, 255)
NOTIFICATION_ROBOT_SUCCESS = (175, 255, 175, 255)
NOTIFICATION_ROBOT_WARNING = (255, 230, 180, 255)
NOTIFICATION_ROBOT_INFO = (190, 220, 255, 255)

# settings colors
SETTINGS_HEADER = (52, 61, 76)
SETTINGS_ACCENT = (180, 193, 210)
SETTINGS_BACKGROUND = (245, 247, 250)
SETTINGS_TEXT = (40, 48, 62)

# programming block colors
PROGRAM_DRIVE = (76, 151, 255)
PROGRAM_LEFT = (235, 65, 75)
PROGRAM_RIGHT = (255, 171, 25)
PROGRAM_SENSOR = (35, 210, 85)
PROGRAM_GRAB = (155, 95, 220)
PROGRAM_RELEASE = (70, 195, 205)

# map graphics
MAPS_DIR = Path(__file__).resolve().parent.parent / "assets" / "maps"