"""
VADER Sentiment Analyzer
=========================
Rule-based sentiment analysis optimized for social media text.
Understands emojis, slang, capitalization, and punctuation emphasis.
"""

import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

from app.config import SENTIMENT_POSITIVE, SENTIMENT_NEGATIVE, SENTIMENT_NEUTRAL
from .base_analyzer import BaseAnalyzer, SentimentResult


class VaderAnalyzer(BaseAnalyzer):
    """VADER (Valence Aware Dictionary and sEntiment Reasoner) analyzer."""

    def __init__(self):
        self._analyzer = None
        self._ensure_data()

    def _ensure_data(self):
        """Download VADER lexicon if not present."""
        try:
            nltk.data.find("sentiment/vader_lexicon.zip")
        except LookupError:
            nltk.download("vader_lexicon", quiet=True)

    def _get_analyzer(self):
        if self._analyzer is None:
            self._analyzer = SentimentIntensityAnalyzer()
        return self._analyzer

    @property
    def engine_name(self) -> str:
        return "VADER"

    @property
    def engine_key(self) -> str:
        return "vader"

    def is_available(self) -> bool:
        try:
            self._get_analyzer()
            return True
        except Exception:
            return False

    def analyze(self, text: str) -> SentimentResult:
        """
        Analyze text using VADER.
        Returns compound score mapped to Positive/Negative/Neutral.
        """
        analyzer = self._get_analyzer()
        scores = analyzer.polarity_scores(text)

        compound = scores["compound"]
        pos = scores["pos"]
        neg = scores["neg"]
        neu = scores["neu"]

        # Classify based on compound score thresholds
        if compound >= 0.05:
            sentiment = SENTIMENT_POSITIVE
            confidence = min(1.0, (compound + 1) / 2)  # Map [-1,1] to [0,1]
        elif compound <= -0.05:
            sentiment = SENTIMENT_NEGATIVE
            confidence = min(1.0, (-compound + 1) / 2)
        else:
            sentiment = SENTIMENT_NEUTRAL
            confidence = 1.0 - abs(compound) * 10  # Higher confidence near 0

        # Normalize confidence to a reasonable range
        confidence = max(0.3, min(1.0, confidence))

        return SentimentResult(
            sentiment=sentiment,
            confidence=round(confidence, 4),
            positive_score=round(pos, 4),
            negative_score=round(neg, 4),
            neutral_score=round(neu, 4),
            engine="VADER",
            raw_text=text,
            details={
                "compound": round(compound, 4),
                "method": "Rule-based lexicon",
                "description": "Optimized for social media & informal text",
            },
        )
