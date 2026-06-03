"""
History Page
==============
View past analysis results with search, filter, and clear functionality.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

from app.config import COLORS, FONTS
from app.ui.widgets import SectionHeader, StatCard
from app.database.db_manager import DatabaseManager
from app.utils.export_manager import ExportManager


class HistoryPage(ctk.CTkScrollableFrame):
    """Page showing analysis history with search and filter."""

    def __init__(self, master, db: DatabaseManager, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_dark"],
                         scrollbar_button_color=COLORS["border"],
                         scrollbar_button_hover_color=COLORS["border_light"],
                         **kwargs)
        self.db = db
        self._build_ui()

    def _build_ui(self):
        SectionHeader(self, "Analysis History",
                      "Browse and search your past sentiment analyses"
                      ).pack(fill="x", padx=24, pady=(20, 16))

        # ── Stats Row ──
        self.stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame.pack(fill="x", padx=24, pady=(0, 12))

        # ── Controls Card ──
        ctrl_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12,
                                  border_width=1, border_color=COLORS["border"])
        ctrl_card.pack(fill="x", padx=24, pady=(0, 12))

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=16, pady=12)

        # Search
        ctk.CTkLabel(ctrl_inner, text="🔍", font=("Segoe UI", 16)).pack(side="left")
        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(
            ctrl_inner, placeholder_text="Search analyses...",
            textvariable=self.search_var, font=FONTS["body"],
            fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"],
            border_color=COLORS["border"], width=200, height=34,
        )
        self.search_entry.pack(side="left", padx=(6, 12))

        # Sentiment filter
        self.sent_filter = ctk.StringVar(value="All")
        ctk.CTkComboBox(
            ctrl_inner, variable=self.sent_filter,
            values=["All", "Positive", "Negative", "Neutral"],
            font=FONTS["body_sm"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], button_color=COLORS["accent_blue"],
            dropdown_fg_color=COLORS["bg_card"], width=130,
        ).pack(side="left", padx=(0, 8))

        # Engine filter
        self.engine_filter = ctk.StringVar(value="All")
        ctk.CTkComboBox(
            ctrl_inner, variable=self.engine_filter,
            values=["All", "VADER", "TextBlob", "DistilBERT"],
            font=FONTS["body_sm"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], button_color=COLORS["accent_blue"],
            dropdown_fg_color=COLORS["bg_card"], width=130,
        ).pack(side="left", padx=(0, 8))

        # Buttons
        ctk.CTkButton(ctrl_inner, text="🔍 Search", font=FONTS["button"],
                      fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_purple"],
                      height=34, width=90, corner_radius=8,
                      command=self.refresh).pack(side="left", padx=(0, 6))

        ctk.CTkButton(ctrl_inner, text="📥 Export", font=FONTS["button"],
                      fg_color=COLORS["positive"], hover_color="#2ea043",
                      height=34, width=90, corner_radius=8,
                      command=self._export_history).pack(side="left", padx=(0, 6))

        ctk.CTkButton(ctrl_inner, text="🗑️ Clear", font=FONTS["button"],
                      fg_color=COLORS["negative"], hover_color="#da3633",
                      height=34, width=90, corner_radius=8,
                      command=self._clear_history).pack(side="left")

        # ── Table ──
        self.table_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"],
                                         corner_radius=12, border_width=1,
                                         border_color=COLORS["border"])
        self.table_frame.pack(fill="x", padx=24, pady=(0, 24))

        self.status_label = ctk.CTkLabel(self, text="", font=FONTS["caption"],
                                          text_color=COLORS["text_muted"])
        self.status_label.pack(padx=24, pady=(0, 12))

        self.refresh()

    def refresh(self):
        """Reload history data and update the table."""
        # Update stats
        stats = self.db.get_stats()
        for w in self.stats_frame.winfo_children():
            w.destroy()

        row = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        row.pack(fill="x")
        row.columnconfigure((0, 1, 2, 3, 4), weight=1)

        for i, (val, lbl, clr) in enumerate([
            (stats["total"], "Total", COLORS["accent_blue"]),
            (stats["positive"], "Positive", COLORS["positive"]),
            (stats["negative"], "Negative", COLORS["negative"]),
            (stats["neutral"], "Neutral", COLORS["neutral"]),
            (f"{stats['avg_confidence']*100:.0f}%", "Avg Conf.", COLORS["accent_purple"]),
        ]):
            StatCard(row, val, lbl, clr).grid(row=0, column=i, padx=4, pady=4, sticky="nsew")

        # Get filtered data
        search = self.search_var.get().strip() or None
        sent = self.sent_filter.get()
        eng = self.engine_filter.get()

        history = self.db.get_history(limit=200, engine_filter=eng,
                                      sentiment_filter=sent, search_query=search)

        # Rebuild table
        for w in self.table_frame.winfo_children():
            w.destroy()

        ctk.CTkLabel(self.table_frame, text=f"📋  Showing {len(history)} results",
                     font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=16, pady=(12, 8))

        if not history:
            ctk.CTkLabel(self.table_frame, text="No records found.",
                         font=FONTS["body"], text_color=COLORS["text_muted"]
                         ).pack(padx=16, pady=(0, 20))
            return

        # Treeview table
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Hist.Treeview", background=COLORS["bg_dark"],
                        foreground=COLORS["text_primary"],
                        fieldbackground=COLORS["bg_dark"],
                        borderwidth=0, font=("Segoe UI", 10))
        style.configure("Hist.Treeview.Heading", background=COLORS["bg_card"],
                        foreground=COLORS["text_primary"],
                        font=("Segoe UI", 10, "bold"))
        style.map("Hist.Treeview",
                  background=[("selected", COLORS["sidebar_active"])])

        cols = ("timestamp", "text", "engine", "sentiment", "confidence")
        tree = ttk.Treeview(self.table_frame, columns=cols, show="headings",
                            height=min(18, len(history)), style="Hist.Treeview")

        tree.heading("timestamp", text="Time")
        tree.heading("text", text="Text")
        tree.heading("engine", text="Engine")
        tree.heading("sentiment", text="Sentiment")
        tree.heading("confidence", text="Confidence")

        tree.column("timestamp", width=140)
        tree.column("text", width=320)
        tree.column("engine", width=80, anchor="center")
        tree.column("sentiment", width=80, anchor="center")
        tree.column("confidence", width=80, anchor="center")

        for h in history:
            ts = str(h.get("timestamp", ""))[:16]
            txt = str(h.get("text_preview", h.get("text", "")))[:65]
            tree.insert("", "end", values=(
                ts, txt, h.get("engine", ""),
                h.get("sentiment", ""), f"{h.get('confidence', 0):.2f}"))

        tree.pack(fill="x", padx=16, pady=(0, 12))

    def _export_history(self):
        history = self.db.get_history(limit=1000)
        if history:
            path = ExportManager.export_to_csv(history)
            self.status_label.configure(
                text=f"📥 Exported {len(history)} records to CSV",
                text_color=COLORS["positive"])

    def _clear_history(self):
        if messagebox.askyesno("Clear History", "Delete ALL analysis history? This cannot be undone."):
            self.db.clear_history()
            self.refresh()
            self.status_label.configure(text="🗑️ History cleared.",
                                         text_color=COLORS["text_muted"])
