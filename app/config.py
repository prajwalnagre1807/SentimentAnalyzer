"""
Application Configuration & Constants
======================================
Central configuration for the NLP Sentiment Analyzer application.
"""

import os

# ── Paths ────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
DB_PATH = os.path.join(BASE_DIR, "sentiment_history.db")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(EXPORTS_DIR, exist_ok=True)

# ── Application ──────────────────────────────────────────────────────────
APP_NAME = "SentimentScope"
APP_VERSION = "1.0.0"
APP_SUBTITLE = "NLP-Powered Sentiment Analysis"
WINDOW_SIZE = "1280x780"
MIN_WINDOW_SIZE = (1024, 650)

# ── Color Palette (Premium Dark Theme) ───────────────────────────────────
COLORS = {
    # Base
    "bg_dark":          "#0D1117",
    "bg_secondary":     "#161B22",
    "bg_card":          "#1C2333",
    "bg_card_hover":    "#242D3D",
    "bg_input":         "#0D1117",
    "border":           "#30363D",
    "border_light":     "#484F58",

    # Text
    "text_primary":     "#E6EDF3",
    "text_secondary":   "#8B949E",
    "text_muted":       "#6E7681",

    # Accent
    "accent_blue":      "#58A6FF",
    "accent_purple":    "#BC8CFF",
    "accent_cyan":      "#39D2C0",

    # Sentiment Colors
    "positive":         "#3FB950",
    "positive_bg":      "#0D2818",
    "negative":         "#F85149",
    "negative_bg":      "#2D1115",
    "neutral":          "#D29922",
    "neutral_bg":       "#2B1F04",

    # Gradient accents
    "gradient_start":   "#58A6FF",
    "gradient_end":     "#BC8CFF",

    # Sidebar
    "sidebar_bg":       "#0D1117",
    "sidebar_hover":    "#1C2333",
    "sidebar_active":   "#1F2A3D",
}

# ── Font Configuration ───────────────────────────────────────────────────
FONTS = {
    "heading_xl":       ("Segoe UI", 28, "bold"),
    "heading_lg":       ("Segoe UI", 22, "bold"),
    "heading_md":       ("Segoe UI", 18, "bold"),
    "heading_sm":       ("Segoe UI", 15, "bold"),
    "body":             ("Segoe UI", 13),
    "body_sm":          ("Segoe UI", 11),
    "body_bold":        ("Segoe UI", 13, "bold"),
    "caption":          ("Segoe UI", 10),
    "mono":             ("Cascadia Code", 12),
    "mono_sm":          ("Cascadia Code", 10),
    "button":           ("Segoe UI Semibold", 13),
    "sidebar":          ("Segoe UI Semibold", 13),
    "sidebar_header":   ("Segoe UI", 10, "bold"),
    "badge":            ("Segoe UI", 9, "bold"),
}

# ── NLP Engine Names ─────────────────────────────────────────────────────
ENGINES = {
    "vader":        "VADER  (Social Media)",
    "textblob":     "TextBlob  (General)",
    "transformer":  "DistilBERT  (Deep Learning)",
}

ENGINE_DESCRIPTIONS = {
    "vader":        "Rule-based, optimized for social media & informal text. Understands emojis, slang, capitalization.",
    "textblob":     "Pattern-based, provides polarity & subjectivity scores. Good general-purpose baseline.",
    "transformer":  "Deep learning (DistilBERT). State-of-the-art accuracy. First run downloads ~260MB model.",
}

# ── Sentiment Labels ─────────────────────────────────────────────────────
SENTIMENT_POSITIVE = "Positive"
SENTIMENT_NEGATIVE = "Negative"
SENTIMENT_NEUTRAL = "Neutral"

# ── Chart Configuration ──────────────────────────────────────────────────
CHART_COLORS = {
    SENTIMENT_POSITIVE: "#3FB950",
    SENTIMENT_NEGATIVE: "#F85149",
    SENTIMENT_NEUTRAL:  "#D29922",
}

CHART_BG_COLOR = "#161B22"
CHART_TEXT_COLOR = "#E6EDF3"
CHART_GRID_COLOR = "#30363D"

# ── Transformer Model ────────────────────────────────────────────────────
TRANSFORMER_MODEL = "distilbert-base-uncased-finetuned-sst-2-english"
