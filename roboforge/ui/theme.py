from pathlib import Path

# Background colors
BACKGROUND = (255, 249, 237)
PANEL_BACKGROUND = (255, 254, 248)

# Accent colors
PRIMARY = (82, 113, 184)
SECONDARY = (245, 215, 122)
PRIMARY_HOVER = (63, 93, 162)
SECONDARY_HOVER = (232, 192, 85)

# Text colors
TEXT_ON_BEIGE = (36, 52, 81)
TEXT_ON_BLUE = (104, 118, 139)

# Status colors
SUCCESS = (77, 155, 120)
ERROR = (212, 106, 106)

# Other colors
BORDER_COLOR = (221, 217, 205)
SELECTED_COLOR = (221, 217, 205)

# Layout constants
PADDING = 16
PANEL_RADIUS = 12
BUTTON_RADIUS = 8

# Font related
FONT_SMALL = 14
FONT_MEDIUM = 18
FONT_LARGE = 24
FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
FONT_TITLE = FONT_DIR / "Sora-Bold.ttf"
FONT_BRAND = FONT_DIR / "Sora-ExtraBold.ttf"
FONT_BODY = FONT_DIR / "JetBrainsMono-Regular.ttf"
FONT_BODY_MEDIUM = FONT_DIR / "JetBrainsMono-Medium.ttf"

# Handling shadows
SHADOW_BLUR = 12
SHADOW_COLOR = (36, 52, 81, 100)
SHADOW_OFFSET = (4, 8)