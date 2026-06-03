"""
Text Preprocessor
==================
Text cleaning and preprocessing pipeline for NLP analysis.
"""

import re
import string


class TextPreprocessor:
    """Cleans and preprocesses text for sentiment analysis."""

    # Common contractions mapping
    CONTRACTIONS = {
        "can't": "cannot", "won't": "will not", "n't": " not",
        "i'm": "i am", "i've": "i have", "i'll": "i will",
        "i'd": "i would", "you're": "you are", "you've": "you have",
        "you'll": "you will", "he's": "he is", "she's": "she is",
        "it's": "it is", "we're": "we are", "they're": "they are",
        "we've": "we have", "they've": "they have", "we'll": "we will",
        "they'll": "they will", "isn't": "is not", "aren't": "are not",
        "wasn't": "was not", "weren't": "were not", "hasn't": "has not",
        "haven't": "have not", "hadn't": "had not", "doesn't": "does not",
        "don't": "do not", "didn't": "did not", "shouldn't": "should not",
        "wouldn't": "would not", "couldn't": "could not", "mustn't": "must not",
        "let's": "let us", "that's": "that is", "who's": "who is",
        "what's": "what is", "here's": "here is", "there's": "there is",
    }

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean text while preserving sentiment-relevant features.
        Suitable for VADER and TextBlob which use punctuation/caps as signals.
        """
        if not text or not isinstance(text, str):
            return ""

        # Remove URLs
        text = re.sub(r"https?://\S+|www\.\S+", "", text)

        # Remove HTML tags
        text = re.sub(r"<[^>]+>", "", text)

        # Remove email addresses
        text = re.sub(r"\S+@\S+", "", text)

        # Remove @mentions
        text = re.sub(r"@\w+", "", text)

        # Remove hashtag symbol but keep the word
        text = re.sub(r"#(\w+)", r"\1", text)

        # Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()

        return text

    @staticmethod
    def deep_clean(text: str) -> str:
        """
        Aggressive cleaning for word cloud and frequency analysis.
        Removes all special chars, lowercases, etc.
        """
        if not text or not isinstance(text, str):
            return ""

        text = text.lower()

        # Remove URLs
        text = re.sub(r"https?://\S+|www\.\S+", "", text)

        # Remove HTML tags
        text = re.sub(r"<[^>]+>", "", text)

        # Expand contractions
        for contraction, expansion in TextPreprocessor.CONTRACTIONS.items():
            text = text.replace(contraction, expansion)

        # Remove special characters (keep letters, numbers, spaces)
        text = re.sub(r"[^a-z\s]", "", text)

        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text).strip()

        return text

    @staticmethod
    def get_word_list(text: str, remove_stopwords: bool = True) -> list[str]:
        """Extract word list from text, optionally removing stopwords."""
        STOPWORDS = {
            "i", "me", "my", "myself", "we", "our", "ours", "ourselves",
            "you", "your", "yours", "yourself", "yourselves", "he", "him",
            "his", "himself", "she", "her", "hers", "herself", "it", "its",
            "itself", "they", "them", "their", "theirs", "themselves",
            "what", "which", "who", "whom", "this", "that", "these", "those",
            "am", "is", "are", "was", "were", "be", "been", "being",
            "have", "has", "had", "having", "do", "does", "did", "doing",
            "a", "an", "the", "and", "but", "if", "or", "because", "as",
            "until", "while", "of", "at", "by", "for", "with", "about",
            "against", "between", "through", "during", "before", "after",
            "above", "below", "to", "from", "up", "down", "in", "out",
            "on", "off", "over", "under", "again", "further", "then",
            "once", "here", "there", "when", "where", "why", "how",
            "all", "both", "each", "few", "more", "most", "other", "some",
            "such", "no", "nor", "not", "only", "own", "same", "so",
            "than", "too", "very", "s", "t", "can", "will", "just",
            "don", "should", "now", "d", "ll", "m", "o", "re", "ve",
            "y", "ain", "aren", "couldn", "didn", "doesn", "hadn",
            "hasn", "haven", "isn", "ma", "mightn", "mustn", "needn",
            "shan", "shouldn", "wasn", "weren", "won", "wouldn",
            "also", "would", "could", "might", "shall", "may",
            "get", "got", "one", "two", "like", "even", "still",
            "really", "much", "well", "back", "us",
        }

        cleaned = TextPreprocessor.deep_clean(text)
        words = cleaned.split()

        if remove_stopwords:
            words = [w for w in words if w not in STOPWORDS and len(w) > 2]

        return words

    @staticmethod
    def truncate_display(text: str, max_length: int = 100) -> str:
        """Truncate text for display with ellipsis."""
        if len(text) <= max_length:
            return text
        return text[:max_length - 3] + "..."

    @staticmethod
    def validate_text(text: str) -> tuple[bool, str]:
        """Validate text input and return (is_valid, message)."""
        if not text or not text.strip():
            return False, "Please enter some text to analyze."

        stripped = text.strip()
        if len(stripped) < 3:
            return False, "Text is too short. Please enter at least 3 characters."

        if len(stripped) > 10000:
            return False, "Text is too long. Maximum 10,000 characters allowed."

        # Check if text is only special characters / numbers
        alpha_chars = sum(1 for c in stripped if c.isalpha())
        if alpha_chars < 2:
            return False, "Text must contain at least 2 alphabetic characters."

        return True, "Valid"
