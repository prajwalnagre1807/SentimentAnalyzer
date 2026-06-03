"""
Bulk Analysis Page
====================
CSV/Excel import, batch processing with progress bar, and results table.
"""

import os
import threading
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from tkinter import filedialog

from app.config import COLORS, FONTS
from app.ui.widgets import SectionHeader, StatCard
from app.analyzers.vader_analyzer import VaderAnalyzer
from app.analyzers.textblob_analyzer import TextBlobAnalyzer
from app.analyzers.transformer_analyzer import TransformerAnalyzer
from app.utils.text_preprocessor import TextPreprocessor
from app.utils.export_manager import ExportManager
from app.database.db_manager import DatabaseManager


class BulkAnalysisPage(ctk.CTkScrollableFrame):
    """Page for bulk CSV/Excel analysis with progress tracking."""

    def __init__(self, master, db: DatabaseManager, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_dark"],
                         scrollbar_button_color=COLORS["border"],
                         scrollbar_button_hover_color=COLORS["border_light"],
                         **kwargs)
        self.db = db
        self.df = None
        self.results_data = []
        self.analyzers = {
            "vader": VaderAnalyzer(),
            "textblob": TextBlobAnalyzer(),
            "transformer": TransformerAnalyzer(),
        }
        self.selected_engine = ctk.StringVar(value="vader")
        self.selected_column = ctk.StringVar(value="")
        self._build_ui()

    def _build_ui(self):
        SectionHeader(self, "Bulk Analysis",
                      "Import CSV or Excel files to analyze hundreds of reviews at once"
                      ).pack(fill="x", padx=24, pady=(20, 16))

        # ── File Import Card ──
        import_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12,
                                    border_width=1, border_color=COLORS["border"])
        import_card.pack(fill="x", padx=24, pady=(0, 12))

        ctk.CTkLabel(import_card, text="📁  Import Data File", font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=16, pady=(16, 8))

        btn_row = ctk.CTkFrame(import_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkButton(btn_row, text="📂  Choose File", font=FONTS["button"],
                      fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_purple"],
                      height=38, corner_radius=8,
                      command=self._import_file).pack(side="left")

        self.file_label = ctk.CTkLabel(btn_row, text="No file selected",
                                        font=FONTS["body_sm"],
                                        text_color=COLORS["text_muted"])
        self.file_label.pack(side="left", padx=(12, 0))

        # Column selector
        col_frame = ctk.CTkFrame(import_card, fg_color="transparent")
        col_frame.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(col_frame, text="Text Column:", font=FONTS["body_bold"],
                     text_color=COLORS["text_secondary"]).pack(side="left")

        self.col_dropdown = ctk.CTkComboBox(
            col_frame, variable=self.selected_column, values=["Load a file first"],
            font=FONTS["body_sm"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], button_color=COLORS["accent_blue"],
            dropdown_fg_color=COLORS["bg_card"], width=250,
        )
        self.col_dropdown.pack(side="left", padx=(8, 0))

        # ── Engine + Analyze ──
        ctrl_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12,
                                  border_width=1, border_color=COLORS["border"])
        ctrl_card.pack(fill="x", padx=24, pady=(0, 12))

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=16, pady=14)

        ctk.CTkLabel(ctrl_inner, text="Engine:", font=FONTS["body_bold"],
                     text_color=COLORS["text_secondary"]).pack(side="left")

        self.engine_dropdown = ctk.CTkComboBox(
            ctrl_inner, variable=self.selected_engine,
            values=["vader", "textblob", "transformer"],
            font=FONTS["body_sm"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], button_color=COLORS["accent_blue"],
            dropdown_fg_color=COLORS["bg_card"], width=180,
        )
        self.engine_dropdown.pack(side="left", padx=(8, 16))

        self.run_btn = ctk.CTkButton(
            ctrl_inner, text="🚀  Run Bulk Analysis", font=FONTS["button"],
            fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_purple"],
            height=38, corner_radius=8, command=self._run_bulk,
        )
        self.run_btn.pack(side="right")

        # ── Progress ──
        self.progress_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"],
                                            corner_radius=12, border_width=1,
                                            border_color=COLORS["border"])
        self.progress_frame.pack(fill="x", padx=24, pady=(0, 12))

        self.progress_label = ctk.CTkLabel(self.progress_frame, text="Ready",
                                            font=FONTS["body_sm"],
                                            text_color=COLORS["text_secondary"])
        self.progress_label.pack(anchor="w", padx=16, pady=(12, 4))

        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame, height=10, corner_radius=5,
            fg_color=COLORS["bg_dark"], progress_color=COLORS["accent_blue"],
        )
        self.progress_bar.pack(fill="x", padx=16, pady=(0, 12))
        self.progress_bar.set(0)

        # ── Stats Row ──
        self.stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame.pack(fill="x", padx=24, pady=(0, 12))

        # ── Results Table ──
        self.table_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"],
                                         corner_radius=12, border_width=1,
                                         border_color=COLORS["border"])
        self.table_frame.pack(fill="x", padx=24, pady=(0, 12))

        # Export button
        self.export_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.export_frame.pack(fill="x", padx=24, pady=(0, 24))

    def _import_file(self):
        filetypes = [("CSV files", "*.csv"), ("Excel files", "*.xlsx *.xls"), ("All", "*.*")]
        path = filedialog.askopenfilename(title="Select Data File", filetypes=filetypes)
        if not path:
            return

        try:
            import pandas as pd
            if path.endswith((".xlsx", ".xls")):
                self.df = pd.read_excel(path)
            else:
                self.df = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")

            filename = os.path.basename(path)
            rows = len(self.df)
            cols = list(self.df.columns)

            self.file_label.configure(text=f"✅ {filename}  ({rows} rows, {len(cols)} columns)",
                                       text_color=COLORS["positive"])
            self.col_dropdown.configure(values=cols)
            if cols:
                self.selected_column.set(cols[0])

        except Exception as e:
            self.file_label.configure(text=f"❌ Error: {str(e)[:60]}",
                                       text_color=COLORS["negative"])

    def _run_bulk(self):
        if self.df is None:
            self.progress_label.configure(text="⚠️ Please import a file first",
                                           text_color=COLORS["negative"])
            return

        col = self.selected_column.get()
        if col not in self.df.columns:
            self.progress_label.configure(text="⚠️ Please select a valid column",
                                           text_color=COLORS["negative"])
            return

        engine_key = self.selected_engine.get()
        analyzer = self.analyzers.get(engine_key)
        texts = self.df[col].dropna().astype(str).tolist()
        total = len(texts)

        if total == 0:
            self.progress_label.configure(text="⚠️ No text data found in selected column",
                                           text_color=COLORS["negative"])
            return

        self.run_btn.configure(state="disabled", text="⏳  Processing...")
        self.results_data = []

        def worker():
            for i, text in enumerate(texts):
                try:
                    cleaned = TextPreprocessor.clean_text(text)
                    if len(cleaned.strip()) < 3:
                        r_sent, r_conf = "Neutral", 0.5
                    else:
                        r = analyzer.analyze(cleaned)
                        r_sent, r_conf = r.sentiment, r.confidence
                except Exception:
                    r_sent, r_conf = "Neutral", 0.5

                self.results_data.append({"text": text[:100], "sentiment": r_sent,
                                          "confidence": r_conf, "engine": engine_key})

                if (i + 1) % max(1, total // 50) == 0 or i == total - 1:
                    prog = (i + 1) / total
                    self.after(0, lambda p=prog, c=i+1: self._update_progress(p, c, total))

            self.after(0, lambda: self._on_bulk_complete(texts, engine_key))

        threading.Thread(target=worker, daemon=True).start()

    def _update_progress(self, progress, current, total):
        self.progress_bar.set(progress)
        self.progress_label.configure(text=f"Analyzing... {current}/{total}  ({progress*100:.0f}%)",
                                       text_color=COLORS["accent_blue"])

    def _on_bulk_complete(self, texts, engine_key):
        self.run_btn.configure(state="normal", text="🚀  Run Bulk Analysis")
        total = len(self.results_data)
        pos = sum(1 for r in self.results_data if r["sentiment"] == "Positive")
        neg = sum(1 for r in self.results_data if r["sentiment"] == "Negative")
        neu = sum(1 for r in self.results_data if r["sentiment"] == "Neutral")
        avg_conf = sum(r["confidence"] for r in self.results_data) / max(total, 1)

        self.progress_label.configure(text=f"✅ Complete! {total} texts analyzed.",
                                       text_color=COLORS["positive"])
        self.progress_bar.set(1.0)

        # Save session to DB
        self.db.save_bulk_session("bulk_import", total, pos, neg, neu, engine_key, avg_conf)

        # Stats
        for w in self.stats_frame.winfo_children():
            w.destroy()

        stats_row = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        stats_row.pack(fill="x")
        stats_row.columnconfigure((0, 1, 2, 3), weight=1)

        for i, (val, lbl, clr) in enumerate([
            (total, "Total", COLORS["accent_blue"]),
            (pos, "Positive", COLORS["positive"]),
            (neg, "Negative", COLORS["negative"]),
            (neu, "Neutral", COLORS["neutral"]),
        ]):
            StatCard(stats_row, val, lbl, clr).grid(row=0, column=i, padx=4, pady=4, sticky="nsew")

        # Results table
        for w in self.table_frame.winfo_children():
            w.destroy()

        ctk.CTkLabel(self.table_frame, text="📋  Results Preview (first 100 rows)",
                     font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=16, pady=(12, 8))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background=COLORS["bg_dark"],
                        foreground=COLORS["text_primary"], fieldbackground=COLORS["bg_dark"],
                        borderwidth=0, font=("Segoe UI", 10))
        style.configure("Dark.Treeview.Heading", background=COLORS["bg_card"],
                        foreground=COLORS["text_primary"], font=("Segoe UI", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", COLORS["sidebar_active"])])

        tree = ttk.Treeview(self.table_frame, columns=("text", "sentiment", "confidence"),
                            show="headings", height=min(15, total), style="Dark.Treeview")
        tree.heading("text", text="Text")
        tree.heading("sentiment", text="Sentiment")
        tree.heading("confidence", text="Confidence")
        tree.column("text", width=400)
        tree.column("sentiment", width=100, anchor="center")
        tree.column("confidence", width=100, anchor="center")

        for r in self.results_data[:100]:
            tree.insert("", "end", values=(r["text"][:80], r["sentiment"], f"{r['confidence']:.2f}"))

        tree.pack(fill="x", padx=16, pady=(0, 12))

        # Export buttons
        for w in self.export_frame.winfo_children():
            w.destroy()

        exp_row = ctk.CTkFrame(self.export_frame, fg_color="transparent")
        exp_row.pack(fill="x", pady=(4, 0))

        ctk.CTkButton(exp_row, text="📥  Export CSV", font=FONTS["button"],
                      fg_color=COLORS["positive"], hover_color="#2ea043",
                      height=38, corner_radius=8,
                      command=self._export_csv).pack(side="left", padx=(0, 8))

        ctk.CTkButton(exp_row, text="📄  Export PDF", font=FONTS["button"],
                      fg_color=COLORS["accent_purple"], hover_color="#9a6dd7",
                      height=38, corner_radius=8,
                      command=self._export_pdf).pack(side="left")

    def _export_csv(self):
        if self.results_data:
            path = ExportManager.export_to_csv(self.results_data)
            self.progress_label.configure(text=f"📥 CSV exported: {os.path.basename(path)}",
                                           text_color=COLORS["positive"])

    def _export_pdf(self):
        if self.results_data:
            path = ExportManager.export_to_pdf(self.results_data)
            self.progress_label.configure(text=f"📄 PDF exported: {os.path.basename(path)}",
                                           text_color=COLORS["positive"])
