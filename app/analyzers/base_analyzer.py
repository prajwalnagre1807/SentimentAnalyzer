"""
Base Analyzer — Abstract Interface
====================================
Defines the contract all sentiment analyzers must implement.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SentimentResult:
    """Standardized result from any sentiment analyzer."""
    sentiment: str           # "Positive", "Negative", "Neutral"
    confidence: float        # 0.0 to 1.0
    positive_score: float    # 0.0 to 1.0
    negative_score: float    # 0.0 to 1.0
    neutral_score: float     # 0.0 to 1.0
    engine: str              # Engine name
    raw_text: str            # Original input
    subjectivity: Optional[float] = None  # TextBlob only
    details: dict = field(default_factory=dict)  # Engine-specific extras


class BaseAnalyzer(ABC):
    """Abstract base class for all sentiment analyzers."""

    @property
    @abstractmethod
    def engine_name(self) -> str:
        """Return the human-readable engine name."""
        ...

    @property
    @abstractmethod
    def engine_key(self) -> str:
        """Return the engine key identifier."""
        ...

    @abstractmethod
    def analyze(self, text: str) -> SentimentResult:
        """
        Analyze the sentiment of the given text.

        Args:
            text: The input text to analyze.

        Returns:
            SentimentResult with classification, confidence, and scores.
        """
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the analyzer's dependencies are available."""
        ...

    def analyze_batch(self, texts: list[str]) -> list[SentimentResult]:
        """
        Analyze a batch of texts. Default implementation processes sequentially.
        Subclasses can override for optimized batch processing.
        """
        return [self.analyze(text) for text in texts]
