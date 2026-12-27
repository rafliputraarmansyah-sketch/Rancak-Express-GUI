import os

# Identitas Aplikasi
APP_TITLE = "Rancak Express (RAX) — Sistem Logistik & Rute Pengiriman Kampus"
APP_SHORT_NAME = "RANCAK EXPRESS"
TAGLINE = "RANCAK ANTAR, RANCAK SAMPAI!"
LOGO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo_rax.jpg")

# Palet Warna Dark-Orange (Diturunkan dari Logo Resmi Rancak Express)
BG_DARK = "#0D0D0F"          # Primary Dark Background & Canvas
BG_SIDEBAR = "#121214"       # Surface / Sidebar Matte
BG_CARD = "#1C1C22"          # Elevated Card Surface
BG_CARD_ALT = "#23232B"      # Hover / Alternate Surface
BG_INPUT = "#141419"         # Input / Field Surface
BORDER = "#2E2E38"           # Subtle Border & Idle Graph Edge

ORANGE = "#FF7A00"           # Primary Accent Orange
ORANGE_HOVER = "#FF5500"     # Hover / Deep Flame Orange
ORANGE_SOFT = "#FFA040"      # Soft Orange Highlight
ORANGE_GLOW = "#5A2B00"      # Subtle Warm Glow

TEXT_PRIMARY = "#FFFFFF"     # Primary Text & Icons
TEXT_SECONDARY = "#A1A1AA"   # Secondary / Muted Text
TEXT_DIM = "#71717A"         # Dim Caption Text

SUCCESS = "#22C55E"          # Semantic Success (Selesai / Connected)
SUCCESS_DARK = "#14532D"
DFS_CYAN = "#38BDF8"         # Semantic Compare (Jalur DFS Overlay)
DFS_CYAN_DARK = "#0C4A6E"
DANGER = "#EF4444"           # Semantic Danger (Batal / Error)
DANGER_HOVER = "#DC2626"
DANGER_DARK = "#450A0A"
WARNING = "#F59E0B"          # Warning / Tertunda

# Konstanta Graf Kanvas
NODE_IDLE_FILL = "#18181B"
NODE_IDLE_OUTLINE = "#4A4A57"
EDGE_IDLE_COLOR = "#30303B"
GRID_DOT_COLOR = "#1B1B22"

# Tipografi
FONT_UI = "Segoe UI"
FONT_MONO = "Consolas"


def ui_font(size: int = 13, weight: str = "normal") -> tuple[str, int, str]:
    return (FONT_UI, size, weight)


def mono_font(size: int = 12, weight: str = "normal") -> tuple[str, int, str]:
    return (FONT_MONO, size, weight)
