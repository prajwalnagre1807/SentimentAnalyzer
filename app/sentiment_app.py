"""
SentimentScope — Main Application
====================================
Root application class that manages the sidebar navigation and page switching.
"""

import customtkinter as ctk

from app.config import COLORS, APP_NAME, APP_SUBTITLE, WINDOW_SIZE, MIN_WINDOW_SIZE
from app.database.db_manager import DatabaseManager
from app.ui.sidebar import Sidebar
from app.ui.single_analysis import SingleAnalysisPage
from app.ui.bulk_analysis import BulkAnalysisPage
from app.ui.visualization import VisualizationPage
from app.ui.history_page import HistoryPage


class SentimentApp(ctk.CTk):
    """Main application window."""

    def __init__(self):
        super().__init__()

        # ── Window Configuration ──
        self.title(f"{APP_NAME} — {APP_SUBTITLE}")
        self.geometry(WINDOW_SIZE)
        self.minsize(*MIN_WINDOW_SIZE)
        self.configure(fg_color=COLORS["bg_dark"])

        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # ── Database ──
        self.db = DatabaseManager()

        # ── Layout: Sidebar + Main Content ──
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = Sidebar(self, on_navigate=self._navigate)
        self.sidebar.grid(row=0, column=0, sticky="ns")

        # Main content container
        self.main_container = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"],
                                            corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

        # ── Create Pages ──
        self.pages = {}
        self._create_pages()
        self._show_page("single")

    def _create_pages(self):
        """Instantiate all page frames."""
        pages_config = {
            "single": SingleAnalysisPage,
            "bulk": BulkAnalysisPage,
            "charts": VisualizationPage,
            "history": HistoryPage,
        }

        for key, PageClass in pages_config.items():
            page = PageClass(self.main_container, db=self.db)
            self.pages[key] = page

    def _navigate(self, page_key: str):
        """Handle sidebar navigation click."""
        self._show_page(page_key)

    def _show_page(self, page_key: str):
        """Show the selected page and hide all others."""
        for key, page in self.pages.items():
            page.grid_forget()

        if page_key in self.pages:
            self.pages[page_key].grid(row=0, column=0, sticky="nsew")

            # Refresh data-dependent pages
            if page_key == "charts":
                self.pages[page_key].refresh_charts()
            elif page_key == "history":
                self.pages[page_key].refresh()

    def run(self):
        """Start the application main loop."""
        self.mainloop()
