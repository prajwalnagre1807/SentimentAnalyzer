"""
Database Manager
=================
SQLite-backed storage for analysis history and bulk session records.
"""

import sqlite3
import json
from datetime import datetime
from typing import Optional

from app.config import DB_PATH


class DatabaseManager:
    """Manages SQLite database for persisting analysis history."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Create tables if they don't exist."""
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                text_preview TEXT NOT NULL,
                engine TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                confidence REAL NOT NULL,
                positive_score REAL,
                negative_score REAL,
                neutral_score REAL,
                details TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bulk_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                total_count INTEGER NOT NULL,
                positive_count INTEGER DEFAULT 0,
                negative_count INTEGER DEFAULT 0,
                neutral_count INTEGER DEFAULT 0,
                engine TEXT NOT NULL,
                avg_confidence REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def save_analysis(self, text: str, engine: str, sentiment: str,
                      confidence: float, positive_score: float = 0,
                      negative_score: float = 0, neutral_score: float = 0,
                      details: Optional[dict] = None):
        """Save a single analysis result."""
        conn = self._get_conn()
        preview = text[:120] + "..." if len(text) > 120 else text

        conn.execute(
            """INSERT INTO analysis_history 
               (text, text_preview, engine, sentiment, confidence, 
                positive_score, negative_score, neutral_score, details)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (text, preview, engine, sentiment, confidence,
             positive_score, negative_score, neutral_score,
             json.dumps(details or {}))
        )
        conn.commit()
        conn.close()

    def save_bulk_session(self, filename: str, total: int, positive: int,
                          negative: int, neutral: int, engine: str,
                          avg_confidence: float):
        """Save a bulk analysis session summary."""
        conn = self._get_conn()
        conn.execute(
            """INSERT INTO bulk_sessions 
               (filename, total_count, positive_count, negative_count, 
                neutral_count, engine, avg_confidence)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (filename, total, positive, negative, neutral, engine, avg_confidence)
        )
        conn.commit()
        conn.close()

    def get_history(self, limit: int = 100, engine_filter: str = None,
                    sentiment_filter: str = None, search_query: str = None) -> list[dict]:
        """Retrieve analysis history with optional filters."""
        conn = self._get_conn()
        query = "SELECT * FROM analysis_history WHERE 1=1"
        params = []

        if engine_filter and engine_filter != "All":
            query += " AND engine = ?"
            params.append(engine_filter)

        if sentiment_filter and sentiment_filter != "All":
            query += " AND sentiment = ?"
            params.append(sentiment_filter)

        if search_query:
            query += " AND text LIKE ?"
            params.append(f"%{search_query}%")

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        rows = conn.execute(query, params).fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_bulk_sessions(self, limit: int = 50) -> list[dict]:
        """Retrieve bulk session history."""
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT * FROM bulk_sessions ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        ).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_stats(self) -> dict:
        """Get overall statistics."""
        conn = self._get_conn()

        total = conn.execute("SELECT COUNT(*) FROM analysis_history").fetchone()[0]
        pos = conn.execute(
            "SELECT COUNT(*) FROM analysis_history WHERE sentiment='Positive'"
        ).fetchone()[0]
        neg = conn.execute(
            "SELECT COUNT(*) FROM analysis_history WHERE sentiment='Negative'"
        ).fetchone()[0]
        neu = conn.execute(
            "SELECT COUNT(*) FROM analysis_history WHERE sentiment='Neutral'"
        ).fetchone()[0]
        avg_conf = conn.execute(
            "SELECT AVG(confidence) FROM analysis_history"
        ).fetchone()[0]

        conn.close()

        return {
            "total": total,
            "positive": pos,
            "negative": neg,
            "neutral": neu,
            "avg_confidence": round(avg_conf, 4) if avg_conf else 0,
        }

    def clear_history(self):
        """Delete all analysis history."""
        conn = self._get_conn()
        conn.execute("DELETE FROM analysis_history")
        conn.execute("DELETE FROM bulk_sessions")
        conn.commit()
        conn.close()

    def get_history_count(self) -> int:
        """Get total number of history records."""
        conn = self._get_conn()
        count = conn.execute("SELECT COUNT(*) FROM analysis_history").fetchone()[0]
        conn.close()
        return count
