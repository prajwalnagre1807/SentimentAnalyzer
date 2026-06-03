"""
Export Manager
===============
Export analysis results to CSV and PDF formats.
"""

import os
import csv
from datetime import datetime
from app.config import EXPORTS_DIR


class ExportManager:
    """Handles exporting analysis results to various formats."""

    @staticmethod
    def export_to_csv(results: list[dict], filename: str = None) -> str:
        """Export results to CSV file. Returns the file path."""
        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sentiment_results_{ts}.csv"

        filepath = os.path.join(EXPORTS_DIR, filename)

        if not results:
            return filepath

        fieldnames = ["text", "engine", "sentiment", "confidence",
                      "positive_score", "negative_score", "neutral_score"]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for row in results:
                writer.writerow(row)

        return filepath

    @staticmethod
    def export_bulk_to_csv(texts, sentiments, confidences, engine, filename=None):
        """Export bulk analysis results to CSV."""
        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"bulk_results_{ts}.csv"

        filepath = os.path.join(EXPORTS_DIR, filename)

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Text", "Sentiment", "Confidence", "Engine"])
            for text, sent, conf in zip(texts, sentiments, confidences):
                writer.writerow([text, sent, f"{conf:.4f}", engine])

        return filepath

    @staticmethod
    def export_to_pdf(results: list[dict], title: str = "Sentiment Analysis Report",
                      filename: str = None) -> str:
        """Export results to a formatted PDF report."""
        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sentiment_report_{ts}.pdf"

        filepath = os.path.join(EXPORTS_DIR, filename)

        try:
            from fpdf import FPDF

            pdf = FPDF()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.add_page()

            # Title
            pdf.set_font("Helvetica", "B", 20)
            pdf.cell(0, 15, title, ln=True, align="C")
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
            pdf.ln(10)

            # Summary stats
            total = len(results)
            pos = sum(1 for r in results if r.get("sentiment") == "Positive")
            neg = sum(1 for r in results if r.get("sentiment") == "Negative")
            neu = sum(1 for r in results if r.get("sentiment") == "Neutral")

            pdf.set_font("Helvetica", "B", 14)
            pdf.cell(0, 10, "Summary", ln=True)
            pdf.set_font("Helvetica", "", 11)
            pdf.cell(0, 7, f"Total Analyzed: {total}", ln=True)
            pdf.cell(0, 7, f"Positive: {pos} ({pos/max(total,1)*100:.1f}%)", ln=True)
            pdf.cell(0, 7, f"Negative: {neg} ({neg/max(total,1)*100:.1f}%)", ln=True)
            pdf.cell(0, 7, f"Neutral: {neu} ({neu/max(total,1)*100:.1f}%)", ln=True)
            pdf.ln(8)

            # Results table
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 10, "Detailed Results", ln=True)

            # Table header
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_fill_color(40, 40, 60)
            pdf.set_text_color(255, 255, 255)
            col_w = [90, 25, 25, 25, 25]
            headers = ["Text", "Engine", "Sentiment", "Confidence", "Pos Score"]
            for w, h in zip(col_w, headers):
                pdf.cell(w, 8, h, border=1, fill=True, align="C")
            pdf.ln()

            # Table rows
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(0, 0, 0)
            for r in results[:200]:  # Limit to 200 rows
                text = str(r.get("text", ""))[:55] + ("..." if len(str(r.get("text", ""))) > 55 else "")
                engine = str(r.get("engine", ""))[:12]
                sent = str(r.get("sentiment", ""))
                conf = f"{r.get('confidence', 0):.2f}"
                ps = f"{r.get('positive_score', 0):.2f}"

                pdf.cell(col_w[0], 7, text, border=1)
                pdf.cell(col_w[1], 7, engine, border=1, align="C")
                pdf.cell(col_w[2], 7, sent, border=1, align="C")
                pdf.cell(col_w[3], 7, conf, border=1, align="C")
                pdf.cell(col_w[4], 7, ps, border=1, align="C")
                pdf.ln()

            pdf.output(filepath)

        except ImportError:
            # Fallback: save as text
            filepath = filepath.replace(".pdf", ".txt")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"{title}\n{'='*60}\n")
                f.write(f"Generated: {datetime.now()}\n\n")
                for r in results:
                    f.write(f"Text: {r.get('text', '')[:80]}...\n")
                    f.write(f"  Sentiment: {r.get('sentiment')} | Confidence: {r.get('confidence'):.2f}\n\n")

        return filepath
