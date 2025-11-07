from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, List

from num2words import num2words


@dataclass
class TextProcessingConfig:
    """Configuration for text segmentation and normalization."""

    max_chars_per_segment: int = 280


class TextProcessor:
    """Prepare Vietnamese text for neural TTS models."""

    _number_pattern = re.compile(r"(?<!\w)([0-9]+(?:[\.,][0-9]+)*)")

    def __init__(self, config: TextProcessingConfig | None = None) -> None:
        self.config = config or TextProcessingConfig()

    def normalize(self, text: str) -> str:
        """Apply lightweight normalization (spacing + number expansion)."""
        cleaned = text.replace("\u00a0", " ")
        cleaned = re.sub(r"[\s\u200b]+", " ", cleaned)
        cleaned = cleaned.replace("…", "...")
        cleaned = cleaned.strip()

        def _expand(match: re.Match[str]) -> str:
            token = match.group(1)
            digits_only = re.sub(r"[\s\.,]", "", token)
            try:
                if not digits_only:
                    return token

                if "," in token and not "." in token:
                    value = float(token.replace(".", "").replace(",", "."))
                elif "." in token and token.count(".") == 1 and not "," in token:
                    value = float(token)
                else:
                    value = int(token.replace(".", "").replace(",", ""))

                words = num2words(value, lang="vi")
                return words.replace("-", " ")
            except Exception:
                return token

        def _date_repl(match: re.Match[str]) -> str:
            day, month, year = match.groups()
            try:
                day_words = num2words(int(day), lang="vi")
                month_words = num2words(int(month), lang="vi")
                year_words = num2words(int(year), lang="vi")
                return f"ngày {day_words} tháng {month_words} năm {year_words}"
            except Exception:
                return match.group(0)

        cleaned = re.sub(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{2,4})(?!\d)", _date_repl, cleaned)
        cleaned = self._number_pattern.sub(_expand, cleaned)
        cleaned = re.sub(r"\b(ngày|tháng|năm)\s+\1\b", r"\1", cleaned)
        return cleaned

    def split(self, text: str, *, pre_normalized: bool = False) -> List[str]:
        """Split text into chunks suitable for TTS inference.

        Set ``pre_normalized`` to True when ``text`` already passed through ``normalize``.
        """
        normalized = text if pre_normalized else self.normalize(text)
        if not normalized:
            return []

        sentences = re.split(r"(?<=[\.!?…])\s+", normalized)
        segments: List[str] = []
        buffer: List[str] = []
        current_len = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            sentence = sentence.replace(" ,", ",").replace(" .", ".")
            sentence_len = len(sentence)
            limit = self.config.max_chars_per_segment

            if sentence_len > limit:
                if buffer:
                    segments.append(" ".join(buffer).strip())
                    buffer, current_len = [], 0
                segments.extend(self._chunk_long_sentence(sentence, limit))
                continue

            prospective_len = current_len + (1 if buffer else 0) + sentence_len
            if prospective_len <= limit:
                buffer.append(sentence)
                current_len = prospective_len
            else:
                if buffer:
                    segments.append(" ".join(buffer).strip())
                buffer = [sentence]
                current_len = sentence_len

        if buffer:
            segments.append(" ".join(buffer).strip())

        return segments

    def _chunk_long_sentence(self, sentence: str, limit: int) -> List[str]:
        words = sentence.split()
        if not words:
            return []

        chunks: List[str] = []
        current: List[str] = []
        current_len = 0

        for word in words:
            w_len = len(word)
            if current and current_len + 1 + w_len > limit:
                chunks.append(" ".join(current))
                current = [word]
                current_len = w_len
            else:
                if current:
                    current_len += 1 + w_len
                    current.append(word)
                else:
                    current = [word]
                    current_len = w_len

        if current:
            chunks.append(" ".join(current))

        return chunks

    def iter_segments(self, text: str, *, pre_normalized: bool = False) -> Iterable[str]:
        """Yield normalized segments lazily (optionally skipping re-normalization)."""
        for segment in self.split(text, pre_normalized=pre_normalized):
            yield segment
