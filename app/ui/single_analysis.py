"""
Single Text Analysis Page
===========================
Main analysis page with text input, engine selection, and rich results display.
"""

import threading
import customtkinter as ctk

from app.config import COLORS, FONTS, ENGINES, ENGINE_DESCRIPTIONS
from app.ui.widgets import SentimentCard, ScoreBar, SectionHeader
from app.analyzers.vader_analyzer import VaderAnalyzer
from app.analyzers.textblob_analyzer import TextBlobAnalyzer
from app.analyzers.transformer_analyzer import TransformerAnalyzer
from app.utils.text_preprocessor import TextPreprocessor
from app.database.db_manager import DatabaseManager


class SingleAnalysisPage(ctk.CTkScrollableFrame):
    """Page for analyzing a single text input with one or all NLP engines."""

    def __init__(self, master, db: DatabaseManager, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_dark"],
                         scrollbar_button_color=COLORS["border"],
                         scrollbar_button_hover_color=COLORS["border_light"],
                         **kwargs)
        self.db = db
        self.analyzers = {
            "vader": VaderAnalyzer(),
            "textblob": TextBlobAnalyzer(),
            "transformer": TransformerAnalyzer(),
        }
        self.selected_engine = ctk.StringVar(value="vader")
        self.results_frame = None
        self._build_ui()

    def _build_ui(self):
        # ── Header ──
        SectionHeader(self, "Analyze Text",
                      "Enter text to classify sentiment as Positive, Negative, or Neutral"
                      ).pack(fill="x", padx=24, pady=(20, 16))

        # ── Input Card ──
        input_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12,
                                   border_width=1, border_color=COLORS["border"])
        input_card.pack(fill="x", padx=24, pady=(0, 16))

        ctk.CTkLabel(input_card, text="📝  Input Text", font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=16, pady=(16, 8))

        self.text_input = ctk.CTkTextbox(
            input_card, height=130, font=FONTS["body"],
            fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"],
            border_width=1, border_color=COLORS["border"], corner_radius=8,
            wrap="word",
        )
        self.text_input.pack(fill="x", padx=16, pady=(0, 8))
        self.text_input.insert("1.0", "Type or paste your text here...")
        self.text_input.bind("<FocusIn>", self._clear_placeholder)

        # Character count
        self.char_label = ctk.CTkLabel(input_card, text="0 characters",
                                        font=FONTS["caption"],
                                        text_color=COLORS["text_muted"])
        self.char_label.pack(anchor="e", padx=16, pady=(0, 12))
        self.text_input.bind("<KeyRelease>", self._update_char_count)

        # ── Engine Selection Card ──
        engine_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12,
                                    border_width=1, border_color=COLORS["border"])
        engine_card.pack(fill="x", padx=24, pady=(0, 16))

        ctk.CTkLabel(engine_card, text="⚙️  Select NLP Engine", font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=16, pady=(16, 8))

        engines_grid = ctk.CTkFrame(engine_card, fg_color="transparent")
        engines_grid.pack(fill="x", padx=16, pady=(0, 16))

        for i, (key, name) in enumerate(ENGINES.items()):
            ef = ctk.CTkFrame(engines_grid, fg_color=COLORS["bg_dark"], corner_radius=8,
                              border_width=1, border_color=COLORS["border"])
            ef.pack(fill="x", pady=3)

            rb = ctk.CTkRadioButton(
                ef, text=name, variable=self.selected_engine, value=key,
                font=FONTS["body_bold"], text_color=COLORS["text_primary"],
                fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_purple"],
                border_color=COLORS["border_light"],
            )
            rb.pack(anchor="w", padx=12, pady=(10, 2))

            ctk.CTkLabel(ef, text=ENGINE_DESCRIPTIONS[key], font=FONTS["caption"],
                         text_color=COLORS["text_muted"], wraplength=500
                         ).pack(anchor="w", padx=34, pady=(0, 10))

        # "All Engines" option
        all_f = ctk.CTkFrame(engines_grid, fg_color=COLORS["bg_dark"], corner_radius=8,
                             border_width=1, border_color=COLORS["accent_blue"])
        all_f.pack(fill="x", pady=3)
        ctk.CTkRadioButton(
            all_f, text="🔄  Compare All Engines", variable=self.selected_engine,
            value="all", font=FONTS["body_bold"], text_color=COLORS["accent_cyan"],
            fg_color=COLORS["accent_cyan"], hover_color=COLORS["accent_purple"],
            border_color=COLORS["accent_blue"],
        ).pack(anchor="w", padx=12, pady=10)

        # ── Analyze Button ──
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=24, pady=(0, 8))

        self.analyze_btn = ctk.CTkButton(
            btn_frame, text="🚀  Analyze Sentiment", font=FONTS["button"],
            fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_purple"],
            text_color="white", height=46, corner_radius=10,
            command=self._run_analysis,
        )
        self.analyze_btn.pack(fill="x")

        self.status_label = ctk.CTkLabel(btn_frame, text="", font=FONTS["caption"],
                                          text_color=COLORS["text_muted"])
        self.status_label.pack(pady=(4, 0))

        # ── Results Container ──
        self.results_container = ctk.CTkFrame(self, fg_color="transparent")
        self.results_container.pack(fill="x", padx=24, pady=(8, 24))

    def _clear_placeholder(self, event=None):
        content = self.text_input.get("1.0", "end-1c")
        if content == "Type or paste your text here...":
            self.text_input.delete("1.0", "end")

    def _update_char_count(self, event=None):
        content = self.text_input.get("1.0", "end-1c")
        if content == "Type or paste your text here...":
            self.char_label.configure(text="0 characters")
        else:
            self.char_label.configure(text=f"{len(content)} characters")

    def _run_analysis(self):
        text = self.text_input.get("1.0", "end-1c").strip()
        valid, msg = TextPreprocessor.validate_text(text)
        if not valid:
            self.status_label.configure(text=f"⚠️ {msg}", text_color=COLORS["negative"])
            return

        cleaned = TextPreprocessor.clean_text(text)
        engine_key = self.selected_engine.get()

        self.analyze_btn.configure(state="disabled", text="⏳  Analyzing...")
        self.status_label.configure(text="Processing...", text_color=COLORS["accent_blue"])

        def worker():
            try:
                results = []
                if engine_key == "all":
                    for key, analyzer in self.analyzers.items():
                        try:
                            r = analyzer.analyze(cleaned)
                            results.append(r)
                        except Exception as e:
                            results.append(None)
                else:
                    r = self.analyzers[engine_key].analyze(cleaned)
                    results.append(r)

                # Save to history
                for r in results:
                    if r:
                        self.db.save_analysis(
                            text=text, engine=r.engine, sentiment=r.sentiment,
                            confidence=r.confidence, positive_score=r.positive_score,
                            negative_score=r.negative_score, neutral_score=r.neutral_score,
                            details=r.details,
                        )

                self.after(0, lambda: self._display_results(results))
            except Exception as e:
                self.after(0, lambda: self._show_error(str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _display_results(self, results):
        self.analyze_btn.configure(state="normal", text="🚀  Analyze Sentiment")
        valid_results = [r for r in results if r is not None]
        self.status_label.configure(
            text=f"✅ Analysis complete — {len(valid_results)} engine(s)",
            text_color=COLORS["positive"])

        # Clear previous results
        for w in self.results_container.winfo_children():
            w.destroy()

        SectionHeader(self.results_container, "Results"
                      ).pack(fill="x", pady=(8, 12))

        for r in valid_results:
            # Sentiment Card
            SentimentCard(self.results_container, sentiment=r.sentiment,
                          confidence=r.confidence, engine=r.engine
                          ).pack(fill="x", pady=(0, 8))

            # Score Breakdown
            scores_frame = ctk.CTkFrame(self.results_container, fg_color=COLORS["bg_card"],
                                         corner_radius=10, border_width=1,
                                         border_color=COLORS["border"])
            scores_frame.pack(fill="x", pady=(0, 12))

            ctk.CTkLabel(scores_frame, text=f"Score Breakdown — {r.engine}",
                         font=FONTS["body_bold"],
                         text_color=COLORS["text_primary"]).pack(anchor="w", padx=16, pady=(12, 8))

            ScoreBar(scores_frame, "Positive", r.positive_score,
                     COLORS["positive"]).pack(fill="x", padx=16, pady=2)
            ScoreBar(scores_frame, "Negative", r.negative_score,
                     COLORS["negative"]).pack(fill="x", padx=16, pady=2)
            ScoreBar(scores_frame, "Neutral", r.neutral_score,
                     COLORS["neutral"]).pack(fill="x", padx=16, pady=(2, 12))

            # Extra details
            if r.subjectivity is not None:
                ctk.CTkLabel(scores_frame,
                             text=f"Subjectivity: {r.subjectivity*100:.1f}%",
                             font=FONTS["caption"],
                             text_color=COLORS["text_muted"]).pack(anchor="w", padx=16, pady=(0, 12))

    def _show_error(self, error_msg):
        self.analyze_btn.configure(state="normal", text="🚀  Analyze Sentiment")
        self.status_label.configure(text=f"❌ Error: {error_msg}",
                                     text_color=COLORS["negative"])
