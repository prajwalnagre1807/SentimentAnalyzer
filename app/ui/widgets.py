"""
Custom Widgets
===============
Reusable premium UI widgets for the sentiment analyzer.
"""

import customtkinter as ctk
from app.config import COLORS, FONTS


class SentimentCard(ctk.CTkFrame):
    """A colored card displaying a sentiment result with icon and confidence."""

    ICONS = {"Positive": "✅", "Negative": "❌", "Neutral": "➖"}
    BG_MAP = {
        "Positive": COLORS["positive_bg"],
        "Negative": COLORS["negative_bg"],
        "Neutral": COLORS["neutral_bg"],
    }
    FG_MAP = {
        "Positive": COLORS["positive"],
        "Negative": COLORS["negative"],
        "Neutral": COLORS["neutral"],
    }

    def __init__(self, master, sentiment="Neutral", confidence=0.0, engine="", **kwargs):
        bg = self.BG_MAP.get(sentiment, COLORS["bg_card"])
        fg = self.FG_MAP.get(sentiment, COLORS["text_primary"])
        icon = self.ICONS.get(sentiment, "•")

        super().__init__(master, fg_color=bg, corner_radius=12, border_width=1,
                         border_color=fg, **kwargs)

        # Top row: icon + sentiment label
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(14, 4))

        ctk.CTkLabel(top, text=icon, font=("Segoe UI", 22),
                     text_color=fg).pack(side="left")
        ctk.CTkLabel(top, text=sentiment.upper(), font=FONTS["heading_sm"],
                     text_color=fg).pack(side="left", padx=(8, 0))

        # Confidence bar
        bar_frame = ctk.CTkFrame(self, fg_color="transparent")
        bar_frame.pack(fill="x", padx=16, pady=(4, 2))

        self.bar = ctk.CTkProgressBar(bar_frame, height=8, corner_radius=4,
                                       fg_color=COLORS["bg_dark"],
                                       progress_color=fg)
        self.bar.pack(fill="x")
        self.bar.set(confidence)

        # Confidence text
        ctk.CTkLabel(self, text=f"Confidence: {confidence*100:.1f}%",
                     font=FONTS["body_sm"], text_color=COLORS["text_secondary"]
                     ).pack(padx=16, pady=(2, 4), anchor="w")

        # Engine label
        if engine:
            ctk.CTkLabel(self, text=f"Engine: {engine}",
                         font=FONTS["caption"], text_color=COLORS["text_muted"]
                         ).pack(padx=16, pady=(0, 12), anchor="w")


class ScoreBar(ctk.CTkFrame):
    """A horizontal labeled score bar."""

    def __init__(self, master, label, score, color, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")

        ctk.CTkLabel(row, text=label, font=FONTS["body_sm"],
                     text_color=COLORS["text_secondary"], width=70,
                     anchor="w").pack(side="left")

        bar = ctk.CTkProgressBar(row, height=10, corner_radius=5,
                                  fg_color=COLORS["bg_dark"],
                                  progress_color=color, width=160)
        bar.pack(side="left", padx=(4, 8), fill="x", expand=True)
        bar.set(score)

        ctk.CTkLabel(row, text=f"{score*100:.1f}%", font=FONTS["mono_sm"],
                     text_color=COLORS["text_primary"], width=55,
                     anchor="e").pack(side="right")


class StatCard(ctk.CTkFrame):
    """A small stat card with a value and label."""

    def __init__(self, master, value, label, color=COLORS["accent_blue"], **kwargs):
        super().__init__(master, fg_color=COLORS["bg_card"], corner_radius=10,
                         border_width=1, border_color=COLORS["border"], **kwargs)

        ctk.CTkLabel(self, text=str(value), font=FONTS["heading_lg"],
                     text_color=color).pack(padx=16, pady=(14, 2))
        ctk.CTkLabel(self, text=label, font=FONTS["caption"],
                     text_color=COLORS["text_secondary"]).pack(padx=16, pady=(0, 14))


class SectionHeader(ctk.CTkFrame):
    """A section header with title and optional subtitle."""

    def __init__(self, master, title, subtitle="", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        ctk.CTkLabel(self, text=title, font=FONTS["heading_md"],
                     text_color=COLORS["text_primary"], anchor="w"
                     ).pack(fill="x", anchor="w")

        if subtitle:
            ctk.CTkLabel(self, text=subtitle, font=FONTS["body_sm"],
                         text_color=COLORS["text_secondary"], anchor="w"
                         ).pack(fill="x", anchor="w", pady=(2, 0))


class StatusBadge(ctk.CTkFrame):
    """A small status badge with colored dot and text."""

    COLOR_MAP = {
        "ready": COLORS["positive"],
        "processing": COLORS["neutral"],
        "error": COLORS["negative"],
        "info": COLORS["accent_blue"],
    }

    def __init__(self, master, text, status="info", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        color = self.COLOR_MAP.get(status, COLORS["accent_blue"])

        ctk.CTkLabel(self, text="●", font=("Segoe UI", 8),
                     text_color=color).pack(side="left")
        ctk.CTkLabel(self, text=text, font=FONTS["caption"],
                     text_color=COLORS["text_secondary"]).pack(side="left", padx=(4, 0))
