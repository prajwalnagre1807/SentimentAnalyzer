"""
TextBlob Sentiment Analyzer
=============================
Pattern-based sentiment analysis providing polarity and subjectivity scores.
Good general-purpose baseline for various text types.
"""

from textblob import TextBlob

from app.config import SENTIMENT_POSITIVE, SENTIMENT_NEGATIVE, SENTIMENT_NEUTRAL
from .base_analyzer import BaseAnalyzer, SentimentResult


class TextBlobAnalyzer(BaseAnalyzer):
    """TextBlob-based sentiment analyzer using pattern analysis."""

    @property
    def engine_name(self) -> str:
        return "TextBlob"

    @property
    def engine_key(self) -> str:
        return "textblob"

    def is_available(self) -> bool:
        try:
            TextBlob("test")
            return True
        except Exception:
            return False

    def analyze(self, text: str) -> SentimentResult:
        """
        Analyze text using TextBlob.
        Polarity ranges from -1.0 (negative) to 1.0 (positive).
        Subjectivity ranges from 0.0 (objective) to 1.0 (subjective).
        """
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity

        # Classify based on polarity
        if polarity > 0.1:
            sentiment = SENTIMENT_POSITIVE
            confidence = min(1.0, 0.5 + polarity * 0.5)
        elif polarity < -0.1:
            sentiment = SENTIMENT_NEGATIVE
            confidence = min(1.0, 0.5 + abs(polarity) * 0.5)
        else:
            sentiment = SENTIMENT_NEUTRAL
            confidence = max(0.4, 1.0 - abs(polarity) * 5)

        confidence = max(0.3, min(1.0, confidence))

        # Derive approximate scores from polarity
        if polarity > 0:
            pos_score = min(1.0, (polarity + 1) / 2)
            neg_score = max(0.0, (1 - polarity) / 4)
            neu_score = max(0.0, 1.0 - pos_score - neg_score)
        elif polarity < 0:
            neg_score = min(1.0, (-polarity + 1) / 2)
            pos_score = max(0.0, (1 + polarity) / 4)
            neu_score = max(0.0, 1.0 - pos_score - neg_score)
        else:
            pos_score = 0.15
            neg_score = 0.15
            neu_score = 0.70

        return SentimentResult(
            sentiment=sentiment,
            confidence=round(confidence, 4),
            positive_score=round(pos_score, 4),
            negative_score=round(neg_score, 4),
            neutral_score=round(neu_score, 4),
            engine="TextBlob",
            raw_text=text,
            subjectivity=round(subjectivity, 4),
            details={
                "polarity": round(polarity, 4),
                "subjectivity": round(subjectivity, 4),
                "method": "Pattern-based analysis",
                "description": "General-purpose sentiment with subjectivity",
            },
        )
