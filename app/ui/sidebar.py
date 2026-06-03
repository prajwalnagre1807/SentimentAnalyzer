"""
Sidebar Navigation
====================
Premium dark sidebar with navigation buttons and app branding.
"""

import customtkinter as ctk
from app.config import COLORS, FONTS, APP_NAME, APP_VERSION


class Sidebar(ctk.CTkFrame):
    """Microsoft Fluent-inspired sidebar navigation."""

    NAV_ITEMS = [
        ("single",   "🔬", "Analyze Text"),
        ("bulk",     "📊", "Bulk Analysis"),
        ("charts",   "📈", "Visualizations"),
        ("history",  "🕐", "History"),
    ]

    def __init__(self, master, on_navigate, **kwargs):
        super().__init__(master, fg_color=COLORS["sidebar_bg"], corner_radius=0,
                         width=220, **kwargs)
        self.on_navigate = on_navigate
        self.active_page = "single"
        self.nav_buttons = {}

        self.pack_propagate(False)
        self._build_ui()

    def _build_ui(self):
        # ── App Logo / Branding ──
        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=16, pady=(24, 8))

        ctk.CTkLabel(brand, text="🧠", font=("Segoe UI", 32)).pack(anchor="w")
        ctk.CTkLabel(brand, text=APP_NAME, font=FONTS["heading_md"],
                     text_color=COLORS["accent_blue"]).pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(brand, text="NLP Sentiment Analysis",
                     font=FONTS["caption"],
                     text_color=COLORS["text_muted"]).pack(anchor="w")

        # Divider
        ctk.CTkFrame(self, fg_color=COLORS["border"], height=1,
                      corner_radius=0).pack(fill="x", padx=16, pady=(16, 12))

        # ── Section label ──
        ctk.CTkLabel(self, text="NAVIGATION", font=FONTS["sidebar_header"],
                     text_color=COLORS["text_muted"]).pack(anchor="w", padx=20, pady=(4, 8))

        # ── Nav Buttons ──
        for key, icon, label in self.NAV_ITEMS:
            btn = ctk.CTkButton(
                self,
                text=f"  {icon}   {label}",
                font=FONTS["sidebar"],
                fg_color="transparent",
                hover_color=COLORS["sidebar_hover"],
                text_color=COLORS["text_secondary"],
                anchor="w",
                height=42,
                corner_radius=8,
                command=lambda k=key: self._navigate(k),
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[key] = btn

        # Set initial active state
        self._set_active("single")

        # ── Bottom section ──
        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        # Divider
        ctk.CTkFrame(self, fg_color=COLORS["border"], height=1,
                      corner_radius=0).pack(fill="x", padx=16, pady=(0, 8))

        # Engine status
        status_frame = ctk.CTkFrame(self, fg_color="transparent")
        status_frame.pack(fill="x", padx=16, pady=(0, 6))
        ctk.CTkLabel(status_frame, text="ENGINES", font=FONTS["sidebar_header"],
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))

        for engine, color in [("VADER", COLORS["positive"]),
                               ("TextBlob", COLORS["accent_blue"]),
                               ("DistilBERT", COLORS["accent_purple"])]:
            row = ctk.CTkFrame(status_frame, fg_color="transparent")
            row.pack(fill="x", pady=1)
            ctk.CTkLabel(row, text="●", font=("Segoe UI", 7),
                         text_color=color).pack(side="left")
            ctk.CTkLabel(row, text=engine, font=FONTS["caption"],
                         text_color=COLORS["text_secondary"]).pack(side="left", padx=(5, 0))

        # Version
        ctk.CTkLabel(self, text=f"v{APP_VERSION}", font=FONTS["caption"],
                     text_color=COLORS["text_muted"]).pack(pady=(8, 16))

    def _navigate(self, page_key):
        self.active_page = page_key
        self._set_active(page_key)
        self.on_navigate(page_key)

    def _set_active(self, active_key):
        for key, btn in self.nav_buttons.items():
            if key == active_key:
                btn.configure(fg_color=COLORS["sidebar_active"],
                              text_color=COLORS["accent_blue"])
            else:
                btn.configure(fg_color="transparent",
                              text_color=COLORS["text_secondary"])
