"""
Transformer Sentiment Analyzer
================================
Deep learning (DistilBERT) sentiment analysis using Hugging Face Transformers.
State-of-the-art accuracy. Model is downloaded on first use (~260MB).
"""

from app.config import (
    SENTIMENT_POSITIVE, SENTIMENT_NEGATIVE, SENTIMENT_NEUTRAL,
    TRANSFORMER_MODEL
)
from .base_analyzer import BaseAnalyzer, SentimentResult


class TransformerAnalyzer(BaseAnalyzer):
    """DistilBERT-based transformer sentiment analyzer."""

    def __init__(self):
        self._pipeline = None
        self._available = None

    def _get_pipeline(self):
        """Lazily load the transformer pipeline (first call downloads model)."""
        if self._pipeline is None:
            try:
                from transformers import pipeline as hf_pipeline
                self._pipeline = hf_pipeline(
                    "sentiment-analysis",
                    model=TRANSFORMER_MODEL,
                    top_k=None,   # Return all label scores
                )
                self._available = True
            except Exception as e:
                self._available = False
                raise RuntimeError(
                    f"Failed to load transformer model: {e}\n"
                    f"Try: pip install transformers torch"
                )
        return self._pipeline

    @property
    def engine_name(self) -> str:
        return "DistilBERT"

    @property
    def engine_key(self) -> str:
        return "transformer"

    def is_available(self) -> bool:
        if self._available is not None:
            return self._available
        try:
            from transformers import pipeline as hf_pipeline  # noqa: F401
            import torch  # noqa: F401
            self._available = True
        except ImportError:
            self._available = False
        return self._available

    def analyze(self, text: str) -> SentimentResult:
        """
        Analyze text using DistilBERT transformer.
        The SST-2 model classifies into POSITIVE/NEGATIVE.
        We infer NEUTRAL from low-confidence results.
        """
        pipe = self._get_pipeline()

        # Truncate text to model's max length
        truncated = text[:512]

        results = pipe(truncated)

        # results is a list of lists: [[{'label': ..., 'score': ...}, ...]]
        if isinstance(results[0], list):
            scores_list = results[0]
        else:
            scores_list = results

        # Extract scores for each label
        pos_score = 0.0
        neg_score = 0.0
        for item in scores_list:
            label = item["label"].upper()
            score = item["score"]
            if label == "POSITIVE":
                pos_score = score
            elif label == "NEGATIVE":
                neg_score = score

        # Determine sentiment and confidence
        diff = abs(pos_score - neg_score)
        if diff < 0.2:
            # Low confidence difference → Neutral
            sentiment = SENTIMENT_NEUTRAL
            confidence = max(0.3, 1.0 - diff)
            neu_score = max(0.0, 1.0 - pos_score - neg_score)
        elif pos_score > neg_score:
            sentiment = SENTIMENT_POSITIVE
            confidence = pos_score
            neu_score = max(0.0, 1.0 - pos_score - neg_score)
        else:
            sentiment = SENTIMENT_NEGATIVE
            confidence = neg_score
            neu_score = max(0.0, 1.0 - pos_score - neg_score)

        return SentimentResult(
            sentiment=sentiment,
            confidence=round(confidence, 4),
            positive_score=round(pos_score, 4),
            negative_score=round(neg_score, 4),
            neutral_score=round(max(0, neu_score), 4),
            engine="DistilBERT",
            raw_text=text,
            details={
                "model": TRANSFORMER_MODEL,
                "method": "Deep Learning (Transformer)",
                "description": "State-of-the-art accuracy via fine-tuned DistilBERT",
                "raw_scores": {item["label"]: round(item["score"], 4) for item in scores_list},
            },
        )

    def analyze_batch(self, texts: list[str]) -> list[SentimentResult]:
        """
        Optimized batch processing using transformer pipeline.
        """
        pipe = self._get_pipeline()
        truncated = [t[:512] for t in texts]
        batch_results = pipe(truncated, top_k=None, batch_size=8)

        results = []
        for text, result_set in zip(texts, batch_results):
            if isinstance(result_set, dict):
                result_set = [result_set]

            pos_score = 0.0
            neg_score = 0.0
            for item in result_set:
                label = item["label"].upper()
                if label == "POSITIVE":
                    pos_score = item["score"]
                elif label == "NEGATIVE":
                    neg_score = item["score"]

            diff = abs(pos_score - neg_score)
            if diff < 0.2:
                sentiment = SENTIMENT_NEUTRAL
                confidence = max(0.3, 1.0 - diff)
            elif pos_score > neg_score:
                sentiment = SENTIMENT_POSITIVE
                confidence = pos_score
            else:
                sentiment = SENTIMENT_NEGATIVE
                confidence = neg_score

            neu_score = max(0.0, 1.0 - pos_score - neg_score)

            results.append(SentimentResult(
                sentiment=sentiment,
                confidence=round(confidence, 4),
                positive_score=round(pos_score, 4),
                negative_score=round(neg_score, 4),
                neutral_score=round(max(0, neu_score), 4),
                engine="DistilBERT",
                raw_text=text,
                details={
                    "model": TRANSFORMER_MODEL,
                    "method": "Deep Learning (Transformer)",
                },
            ))

        return results
