"""
Visualization Page
====================
Charts dashboard with sentiment pie, bar, word cloud, and confidence histogram.
"""

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from app.config import COLORS, FONTS
from app.ui.widgets import SectionHeader
from app.utils.chart_generator import ChartGenerator
from app.utils.text_preprocessor import TextPreprocessor
from app.database.db_manager import DatabaseManager


class VisualizationPage(ctk.CTkScrollableFrame):
    """Dashboard page with embedded matplotlib charts."""

    def __init__(self, master, db: DatabaseManager, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_dark"],
                         scrollbar_button_color=COLORS["border"],
                         scrollbar_button_hover_color=COLORS["border_light"],
                         **kwargs)
        self.db = db
        self.canvases = []
        self._build_ui()

    def _build_ui(self):
        SectionHeader(self, "Visualizations",
                      "Interactive charts generated from your analysis history"
                      ).pack(fill="x", padx=24, pady=(20, 8))

        # Refresh button
        ctk.CTkButton(self, text="🔄  Refresh Charts", font=FONTS["button"],
                      fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_purple"],
                      height=38, corner_radius=8, width=180,
                      command=self.refresh_charts).pack(anchor="w", padx=24, pady=(4, 16))

        # Charts container
        self.charts_container = ctk.CTkFrame(self, fg_color="transparent")
        self.charts_container.pack(fill="x", padx=24, pady=(0, 24))

        self.refresh_charts()

    def refresh_charts(self):
        """Regenerate all charts from current history data."""
        # Clean up old canvases
        for canvas in self.canvases:
            try:
                canvas.get_tk_widget().destroy()
            except Exception:
                pass
        self.canvases.clear()

        for w in self.charts_container.winfo_children():
            w.destroy()

        # Get data
        stats = self.db.get_stats()
        history = self.db.get_history(limit=500)

        if stats["total"] == 0:
            empty = ctk.CTkFrame(self.charts_container, fg_color=COLORS["bg_card"],
                                  corner_radius=12, border_width=1,
                                  border_color=COLORS["border"])
            empty.pack(fill="x", pady=8)
            ctk.CTkLabel(empty, text="📊  No analysis data yet",
                         font=FONTS["heading_sm"],
                         text_color=COLORS["text_muted"]).pack(padx=24, pady=40)
            ctk.CTkLabel(empty, text="Run some analyses first, then come back here!",
                         font=FONTS["body_sm"],
                         text_color=COLORS["text_muted"]).pack(padx=24, pady=(0, 40))
            return

        pos, neg, neu = stats["positive"], stats["negative"], stats["neutral"]

        # ── Charts Grid (2 columns) ──
        row1 = ctk.CTkFrame(self.charts_container, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 8))
        row1.columnconfigure((0, 1), weight=1)

        # Pie Chart
        pie_card = ctk.CTkFrame(row1, fg_color=COLORS["bg_card"], corner_radius=12,
                                 border_width=1, border_color=COLORS["border"])
        pie_card.grid(row=0, column=0, padx=(0, 4), sticky="nsew")
        self._embed_chart(pie_card, ChartGenerator.create_pie_chart(pos, neg, neu, figsize=(4.5, 3.5)))

        # Bar Chart
        bar_card = ctk.CTkFrame(row1, fg_color=COLORS["bg_card"], corner_radius=12,
                                 border_width=1, border_color=COLORS["border"])
        bar_card.grid(row=0, column=1, padx=(4, 0), sticky="nsew")
        self._embed_chart(bar_card, ChartGenerator.create_bar_chart(pos, neg, neu, figsize=(4.5, 3.5)))

        row2 = ctk.CTkFrame(self.charts_container, fg_color="transparent")
        row2.pack(fill="x", pady=(8, 8))
        row2.columnconfigure((0, 1), weight=1)

        # Confidence Histogram
        conf_card = ctk.CTkFrame(row2, fg_color=COLORS["bg_card"], corner_radius=12,
                                  border_width=1, border_color=COLORS["border"])
        conf_card.grid(row=0, column=0, padx=(0, 4), sticky="nsew")
        confidences = [h["confidence"] for h in history if h.get("confidence")]
        self._embed_chart(conf_card, ChartGenerator.create_confidence_histogram(confidences, figsize=(4.5, 3.5)))

        # Word Cloud
        wc_card = ctk.CTkFrame(row2, fg_color=COLORS["bg_card"], corner_radius=12,
                                border_width=1, border_color=COLORS["border"])
        wc_card.grid(row=0, column=1, padx=(4, 0), sticky="nsew")
        all_text = " ".join(h.get("text", "") for h in history)
        cleaned_text = " ".join(TextPreprocessor.get_word_list(all_text))
        self._embed_chart(wc_card, ChartGenerator.create_wordcloud_figure(cleaned_text, figsize=(4.5, 3.5)))

    def _embed_chart(self, parent, fig):
        """Embed a matplotlib figure into a CustomTkinter frame."""
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
        self.canvases.append(canvas)
