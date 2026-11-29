"""Identidad visual de codepunk: paleta, tipografías y formato."""
import os

from manim import config

# Tipografías (se pueden sobreescribir con variables de entorno)
FONT = os.getenv("CP_FONT", "Inter")
MONO = os.getenv("CP_MONO", "JetBrains Mono")

# Paleta
BG = "#0F1420"
K8S_BLUE = "#326CE5"
GREEN = "#3DDC97"
RED = "#FF5C5C"
AMBER = "#FFB547"
MUTED = "#8A94A6"
WHITE = "#FFFFFF"


def formato_vertical():
    """9:16 para Reels / TikTok / Shorts (1080x1920)."""
    config.pixel_width = 1080
    config.pixel_height = 1920
    config.frame_width = 9
    config.frame_height = 16
    config.background_color = BG

# Tarjetas de código (YAML): fondo claro, texto negro, resaltado en color
CARD_BG = "#F4F6FA"
INK = "#1B2030"
INK_MUTED = "#7A8499"
HL_BLUE = "#1F55C9"
HL_GREEN = "#0F8A5F"
HL_AMBER = "#B86E00"
HL_RED = "#D93636"
