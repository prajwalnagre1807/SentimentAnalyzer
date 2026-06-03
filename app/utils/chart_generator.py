"""
Chart Generator
================
Creates matplotlib figures for sentiment visualizations.
All charts use the application's dark theme colors.
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.figure import Figure
import numpy as np

from app.config import (
    CHART_COLORS, CHART_BG_COLOR, CHART_TEXT_COLOR, CHART_GRID_COLOR,
    SENTIMENT_POSITIVE, SENTIMENT_NEGATIVE, SENTIMENT_NEUTRAL
)

plt.rcParams.update({
    "figure.facecolor": CHART_BG_COLOR,
    "axes.facecolor": CHART_BG_COLOR,
    "axes.edgecolor": CHART_GRID_COLOR,
    "axes.labelcolor": CHART_TEXT_COLOR,
    "text.color": CHART_TEXT_COLOR,
    "xtick.color": CHART_TEXT_COLOR,
    "ytick.color": CHART_TEXT_COLOR,
    "grid.color": CHART_GRID_COLOR,
    "font.family": "Segoe UI",
    "font.size": 11,
})


class ChartGenerator:
    """Generates matplotlib charts for sentiment analysis results."""

    @staticmethod
    def create_pie_chart(positive, negative, neutral, figsize=(5, 4)):
        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_facecolor(CHART_BG_COLOR)
        labels, sizes, colors, explode_vals = [], [], [], []
        for label, count, color in [
            (SENTIMENT_POSITIVE, positive, CHART_COLORS[SENTIMENT_POSITIVE]),
            (SENTIMENT_NEGATIVE, negative, CHART_COLORS[SENTIMENT_NEGATIVE]),
            (SENTIMENT_NEUTRAL, neutral, CHART_COLORS[SENTIMENT_NEUTRAL]),
        ]:
            if count > 0:
                labels.append(f"{label}\n({count})")
                sizes.append(count)
                colors.append(color)
                explode_vals.append(0.04)
        if not sizes:
            ax.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=16, color=CHART_TEXT_COLOR, transform=ax.transAxes)
            return fig
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, explode=explode_vals,
            autopct="%1.1f%%", startangle=140, pctdistance=0.6,
            textprops={"fontsize": 10, "color": CHART_TEXT_COLOR},
            wedgeprops={"edgecolor": CHART_BG_COLOR, "linewidth": 2})
        for at in autotexts:
            at.set_fontsize(10); at.set_fontweight("bold"); at.set_color("white")
        ax.set_title("Sentiment Distribution", fontsize=14, fontweight="bold", color=CHART_TEXT_COLOR, pad=15)
        plt.tight_layout()
        return fig

    @staticmethod
    def create_bar_chart(positive, negative, neutral, figsize=(5, 4)):
        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_facecolor(CHART_BG_COLOR)
        cats = [SENTIMENT_POSITIVE, SENTIMENT_NEGATIVE, SENTIMENT_NEUTRAL]
        counts = [positive, negative, neutral]
        colors = [CHART_COLORS[c] for c in cats]
        bars = ax.bar(cats, counts, color=colors, width=0.55, edgecolor=CHART_BG_COLOR, linewidth=1.5, zorder=3)
        for bar, count in zip(bars, counts):
            bar.set_alpha(0.9)
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()+0.3, str(count),
                    ha="center", va="bottom", fontsize=13, fontweight="bold", color=CHART_TEXT_COLOR)
        ax.set_ylabel("Count", fontsize=12)
        ax.set_title("Sentiment Counts", fontsize=14, fontweight="bold", color=CHART_TEXT_COLOR, pad=15)
        ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
        ax.grid(axis="y", alpha=0.3, zorder=0)
        for s in ["top", "right"]: ax.spines[s].set_visible(False)
        plt.tight_layout()
        return fig

    @staticmethod
    def create_confidence_histogram(confidences, figsize=(5, 4)):
        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_facecolor(CHART_BG_COLOR)
        if not confidences:
            ax.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=16, color=CHART_TEXT_COLOR, transform=ax.transAxes)
            return fig
        ax.hist(confidences, bins=15, color="#58A6FF", edgecolor=CHART_BG_COLOR, alpha=0.85, zorder=3)
        ax.set_xlabel("Confidence Score", fontsize=12)
        ax.set_ylabel("Frequency", fontsize=12)
        ax.set_title("Confidence Distribution", fontsize=14, fontweight="bold", color=CHART_TEXT_COLOR, pad=15)
        ax.grid(axis="y", alpha=0.3, zorder=0)
        for s in ["top", "right"]: ax.spines[s].set_visible(False)
        plt.tight_layout()
        return fig

    @staticmethod
    def create_comparison_chart(results, figsize=(6, 4)):
        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_facecolor(CHART_BG_COLOR)
        if not results:
            ax.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=16, color=CHART_TEXT_COLOR, transform=ax.transAxes)
            return fig
        engines = [r.engine for r in results]
        x = np.arange(len(engines)); w = 0.22
        ax.bar(x-w, [r.positive_score for r in results], w, label="Positive", color=CHART_COLORS[SENTIMENT_POSITIVE], alpha=0.85, zorder=3)
        ax.bar(x, [r.negative_score for r in results], w, label="Negative", color=CHART_COLORS[SENTIMENT_NEGATIVE], alpha=0.85, zorder=3)
        ax.bar(x+w, [r.neutral_score for r in results], w, label="Neutral", color=CHART_COLORS[SENTIMENT_NEUTRAL], alpha=0.85, zorder=3)
        ax.set_ylabel("Score"); ax.set_title("Engine Comparison", fontsize=14, fontweight="bold", color=CHART_TEXT_COLOR, pad=15)
        ax.set_xticks(x); ax.set_xticklabels(engines); ax.set_ylim(0, 1.05)
        ax.legend(loc="upper right", facecolor=CHART_BG_COLOR, edgecolor=CHART_GRID_COLOR, labelcolor=CHART_TEXT_COLOR)
        ax.grid(axis="y", alpha=0.3, zorder=0)
        for s in ["top", "right"]: ax.spines[s].set_visible(False)
        plt.tight_layout()
        return fig

    @staticmethod
    def create_wordcloud_figure(text, figsize=(6, 4), colormap="cool"):
        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_facecolor(CHART_BG_COLOR)
        if not text or not text.strip():
            ax.text(0.5, 0.5, "No text data", ha="center", va="center", fontsize=14, color=CHART_TEXT_COLOR, transform=ax.transAxes)
            ax.axis("off"); return fig
        try:
            from wordcloud import WordCloud
            wc = WordCloud(width=800, height=400, background_color=CHART_BG_COLOR, colormap=colormap,
                max_words=80, min_font_size=8, max_font_size=60, prefer_horizontal=0.7, collocations=False).generate(text)
            ax.imshow(wc, interpolation="bilinear")
        except Exception:
            ax.text(0.5, 0.5, "Word cloud failed", ha="center", va="center", fontsize=14, color=CHART_TEXT_COLOR, transform=ax.transAxes)
        ax.axis("off")
        ax.set_title("Word Cloud", fontsize=14, fontweight="bold", color=CHART_TEXT_COLOR, pad=10)
        plt.tight_layout()
        return fig
