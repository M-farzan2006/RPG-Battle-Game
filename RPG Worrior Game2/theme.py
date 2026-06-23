"""
theme.py
--------
Every color, font, and style constant lives here. Nothing else in the
project hard-codes a hex color - they all reference Theme.XXX. Change the
look of the entire game by editing this one file.
"""


class Theme:
    # ---- Palette: dark fantasy ----
    BG_DARK = "#161221"
    BG_DARK2 = "#221b33"
    PANEL = "#2b2440"
    PANEL_LIGHT = "#3a3155"

    ACCENT_GOLD = "#e8c170"
    ACCENT_RED = "#e74c3c"
    ACCENT_GREEN = "#2ecc71"
    ACCENT_BLUE = "#5dade2"

    TEXT_LIGHT = "#f5f0e6"
    TEXT_MUTED = "#a99fc4"

    HP_GREEN = "#3ddc84"
    HP_YELLOW = "#f4c542"
    HP_RED = "#e84545"
    HP_BG = "#3a3145"

    MANA_BLUE = "#4fc3f7"
    RAGE_RED = "#e74c3c"

    ARENA_TOP = "#3a2f55"
    ARENA_BOTTOM = "#1d1830"
    GROUND = "#26331f"
    GROUND_LINE = "#1a2316"

    # ---- Fonts ----
    FONT_TITLE = ("Georgia", 30, "bold")
    FONT_HEADING = ("Georgia", 20, "bold")
    FONT_BODY = ("Verdana", 11)
    FONT_BODY_B = ("Verdana", 12, "bold")
    FONT_SMALL = ("Verdana", 8)
    FONT_LOG = ("Consolas", 10)
    FONT_BTN = ("Verdana", 13, "bold")
