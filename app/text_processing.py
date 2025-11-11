from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable, List

from num2words import num2words


DIGIT_WORDS = {
    "0": "không",
    "1": "một",
    "2": "hai",
    "3": "ba",
    "4": "bốn",
    "5": "năm",
    "6": "sáu",
    "7": "bảy",
    "8": "tám",
    "9": "chín",
}


RANK_AND_TITLE_ABBREVIATIONS = {
}


ORGANIZATION_ABBREVIATIONS = {
    "BQP": "Bộ Quốc phòng",
    "QDND": "Quân đội nhân dân",
    "QĐND": "Quân đội nhân dân",
    "BCHQS": "Bộ Chỉ huy Quân sự",
}


MEASUREMENT_UNITS = {
    "km": "kilômét",
    "m": "mét",
    "kg": "kilôgam",
    "g": "gam",
    "l": "lít",
    "ml": "mililít",
    "phút": "phút",
    "giây": "giây",
}


LETTER_PHONETIC = {
    "A": "a",
    "B": "bê",
    "C": "cê",
    "D": "dê",
    "Đ": "đê",
    "E": "e",
    "G": "gờ",
    "H": "hát",
    "I": "i",
    "K": "ca",
    "L": "lờ",
    "M": "mờ",
    "N": "nờ",
    "O": "o",
    "P": "pê",
    "Q": "quy",
    "R": "rờ",
    "S": "ét",
    "T": "tê",
    "U": "u",
    "Ư": "ư",
    "V": "vê",
    "X": "ích",
    "Y": "i dài",
}


UNIT_KEYWORDS = (
    "Sư đoàn",
    "Lữ đoàn",
    "Trung đoàn",
    "Tiểu đoàn",
    "Đại đội",
    "Trung đội",
    "Quân đoàn",
    "Quân khu",
)


TIME_RANGE_PATTERN = re.compile(
    r"\b(?P<start>(?:\d{1,2}[:h]\s*\d{2})|(?:0\d{3})|(?:\d{1,2}\s*giờ\s*\d{1,2})|(?:\d{1,2}\s*giờ))\s*[\-\u2013\u2014]\s*(?P<end>(?:\d{1,2}[:h]\s*\d{2})|(?:0\d{3})|(?:\d{1,2}\s*giờ\s*\d{1,2})|(?:\d{1,2}\s*giờ))",
    re.IGNORECASE,
)


TIME_PATTERN = re.compile(
    r"\b(\d{1,2}:\d{2}|\d{1,2}h\s*\d{2}|\d{1,2}h|0\d{3}|\d{1,2}\s*giờ\s*\d{1,2}|\d{1,2}\s*giờ)\b",
    re.IGNORECASE,
)


DOCUMENT_CODE_PATTERN = re.compile(
    r"\b(Số)\s*:?\s*(\d+)\s*((?:/\s*[A-Za-zĐđ0-9\-]+)+)",
    re.UNICODE | re.IGNORECASE,
)


TITLE_PATTERN = re.compile(r"(?<!\w)(?:Đ|đ)[/]?(?:C|c)(?!\w)")


UNIT_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(label) for label in UNIT_KEYWORDS) + r")\s+(\d{2,4})\b",
    re.IGNORECASE,
)


MEASUREMENT_WITH_NUMBER_PATTERN = re.compile(
    r"\b(\d+(?:[\.,]\d+)?)\s*(km|m|kg|g|l|ml|phút|giây)\b",
    re.IGNORECASE,
)


MEASUREMENT_STANDALONE_PATTERN = re.compile(
    r"\b(km|kg|ml|phút|giây)\b",
    re.IGNORECASE,
)


CURRENCY_PATTERN = re.compile(
    r"\b(\d{1,3}(?:[\.,]\d{3})+|\d+(?:[\.,]\d+)?)(\s*(triệu|nghìn|ngàn|tỷ))?\s*(?:đ|đồng|₫)\b",
    re.IGNORECASE,
)


NUMBER_RANGE_PATTERN = re.compile(
    r"(?<![\w/])(?P<start>\d{1,3}(?:[\.,]\d{3})+|\d+(?:[\.,]\d+)?)(?P<sep>\s+[-\u2013\u2014]\s+)(?P<end>\d{1,3}(?:[\.,]\d{3})+|\d+(?:[\.,]\d+)?)"
)


@dataclass
class TextProcessingConfig:
    """Configuration for text segmentation and normalization."""

    max_chars_per_segment: int = 400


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

        cleaned = self._expand_titles(cleaned)
        cleaned = self._normalize_document_codes(cleaned)
        cleaned = self._normalize_time_ranges(cleaned)
        cleaned = self._normalize_number_ranges(cleaned)
        cleaned = self._normalize_time_tokens(cleaned)
        cleaned = self._expand_unit_numbers(cleaned)
        cleaned = self._expand_rank_abbreviations(cleaned)
        cleaned = self._expand_measurement_units(cleaned)
        cleaned = self._expand_organization_abbreviations(cleaned)
        cleaned = self._expand_currency_amounts(cleaned)

        def _expand(match: re.Match[str]) -> str:
            token = match.group(1)
            words = self._number_token_to_words(token)
            return words if words is not None else token

        def _date_repl(match: re.Match[str]) -> str:
            day, month, year = match.groups()
            try:
                day_words = num2words(int(day), lang="vi")
                month_words = num2words(int(month), lang="vi")
                year_words = num2words(int(year), lang="vi")
                year_words = year_words.replace("-", " ")
                year_words = year_words.replace(" nghìn lẻ ", " nghìn không trăm ")
                year_words = year_words.replace(" ngàn lẻ ", " ngàn không trăm ")
                if year_words.endswith(" nghìn lẻ"):
                    year_words = year_words[:-len(" nghìn lẻ")] + " nghìn không trăm"
                if year_words.endswith(" ngàn lẻ"):
                    year_words = year_words[:-len(" ngàn lẻ")] + " ngàn không trăm"
                return f"ngày {day_words} tháng {month_words} năm {year_words}"
            except Exception:
                return match.group(0)

        cleaned = re.sub(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{2,4})(?!\d)", _date_repl, cleaned)
        cleaned = self._number_pattern.sub(_expand, cleaned)
        cleaned = re.sub(r"\b(ngày|tháng)\s+\1\b", r"\1", cleaned)
        cleaned = self._normalize_punctuation_spacing(cleaned)
        return cleaned

    @staticmethod
    def _number_to_words_vi(value: int | float, original: str | None = None) -> str:
        if original:
            token = original.strip()
            token = token.replace("−", "-")
            compact = token.replace(" ", "")
            thousands_pattern = re.compile(r"^-?\d{1,3}(,\d{3})+$")
            if thousands_pattern.match(compact):
                original = None
            else:
                match = re.match(r"^(-?)([\d\.]+)[,.](\d+)$", compact)
                if match:
                    sign, integer_part_raw, fractional_digits = match.groups()
                    if not (match.group(0).find(",") != -1 and "." not in integer_part_raw and thousands_pattern.match(compact)):
                        integer_digits = re.sub(r"\D", "", integer_part_raw)
                        if not integer_digits:
                            integer_value = 0
                        else:
                            integer_value = int(f"{sign}{integer_digits}") if sign else int(integer_digits)
                        integer_words = num2words(integer_value, lang="vi").replace("-", " ")
                        fractional_words = " ".join(DIGIT_WORDS.get(ch, ch) for ch in fractional_digits)
                        combined = f"{integer_words} phẩy {fractional_words}".strip()
                        return " ".join(combined.split())

        words = num2words(value, lang="vi")
        words = TextProcessor._tidy_vi_number_words(words, value)
        return words

    @staticmethod
    def _tidy_vi_number_words(words: str, value: int | float) -> str:
        words = words.replace("-", " ")
        words = " ".join(words.split())

        if isinstance(value, int):
            abs_value = abs(value)
            if abs_value >= 1000:
                hundreds_digit = (abs_value // 100) % 10
                tens_digit = (abs_value // 10) % 10
                if hundreds_digit == 0 and tens_digit > 0:
                    words = re.sub(r"\b(nghìn|ngàn) lẻ\b", r"\1", words)
                    if not re.search(r"\b(nghìn|ngàn)\s+không trăm\b", words):
                        words = re.sub(
                            r"\b(nghìn|ngàn)\b",
                            lambda m: f"{m.group(0)} không trăm",
                            words,
                            count=1,
                        )

        return " ".join(words.split())

    @staticmethod
    def _number_token_to_words(token: str) -> str | None:
        digits_only = re.sub(r"[\s\.,]", "", token)
        if not digits_only:
            return None

        try:
            normalized_token = token.replace(" ", "")
            thousands_pattern = re.compile(r"^-?\d{1,3}(,\d{3})+$")
            if thousands_pattern.match(normalized_token):
                value: int | float = int(token.replace(".", "").replace(",", ""))
            elif "," in token and "." in token:
                value = float(token.replace(".", "").replace(",", "."))
            elif "," in token and "." not in token:
                value = float(token.replace(".", "").replace(",", "."))
            elif "." in token and token.count(".") == 1 and "," not in token:
                value = float(token)
            else:
                value = int(token.replace(".", "").replace(",", ""))

            words = TextProcessor._number_to_words_vi(value, token)
            return words
        except Exception:
            return None

    @staticmethod
    def _digits_to_words(value: str) -> str:
        return " ".join(DIGIT_WORDS.get(ch, ch) for ch in value if ch.isdigit())

    @staticmethod
    def _parse_number_string(token: str) -> float | None:
        normalized = token.replace(" ", "")
        normalized = normalized.replace(".", "")
        normalized = normalized.replace(",", ".")
        try:
            return float(normalized)
        except ValueError:
            return None

    @staticmethod
    def _normalize_token_key(token: str) -> str:
        normalized = unicodedata.normalize("NFD", token)
        normalized = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
        normalized = normalized.replace("Đ", "D").replace("đ", "d")
        return normalized.upper()

    @staticmethod
    def _normalize_punctuation_spacing(text: str) -> str:
        # Collapse spaces that appear immediately before sentence punctuation marks.
        text = re.sub(r"\s+([,;:!\?])", r"\1", text)
        text = re.sub(r"\s+(?=\.)", "", text)

        # Ensure hyphen-like separators are surrounded by single spaces to encourage slight pauses.
        text = re.sub(r"(?<=\S)\s*[-\u2013\u2014]\s*(?=\S)", " - ", text)

    # Convert colons to commas for a softer pause in speech (without affecting URLs or protocols).
        text = re.sub(r"(?<=\w)\s*:\s*(?=\w)", ", ", text)

        # Ensure there's a single trailing space after punctuation when followed by content.
        text = re.sub(r"([,;:!\?])(?!\s|$)", r"\1 ", text)
        text = re.sub(r"(\.)(?!\s|$|\.)", r"\1 ", text)

        # Collapse repeated spaces produced by the adjustments.
        text = re.sub(r"\s{2,}", " ", text)
        return text.strip()

    def _apply_token_mapping(self, text: str, mapping: dict[str, str]) -> str:
        pattern = re.compile(r"\b[^\W\d_]{2,10}\b", re.UNICODE)

        def repl(match: re.Match[str]) -> str:
            token = match.group(0)
            if token.islower() or (token[0].isupper() and token[1:].islower()):
                return token
            normalized = self._normalize_token_key(token)
            replacement = mapping.get(normalized)
            return replacement if replacement else token

        return pattern.sub(repl, text)

    def _normalize_number_ranges(self, text: str) -> str:
        def repl(match: re.Match[str]) -> str:
            start = match.group("start")
            end = match.group("end")

            start_words = self._number_token_to_words(start)
            end_words = self._number_token_to_words(end)
            if start_words is None or end_words is None:
                return match.group(0)

            return f"{start_words}, {end_words}"

        return NUMBER_RANGE_PATTERN.sub(repl, text)

    def _expand_titles(self, text: str) -> str:
        return TITLE_PATTERN.sub("đồng chí", text)

    def _expand_rank_abbreviations(self, text: str) -> str:
        return self._apply_token_mapping(text, RANK_AND_TITLE_ABBREVIATIONS)

    def _expand_organization_abbreviations(self, text: str) -> str:
        pattern = re.compile(r"\b[^\W\d_]{2,10}\b", re.UNICODE)

        def repl(match: re.Match[str]) -> str:
            token = match.group(0)
            normalized = self._normalize_token_key(token)
            replacement = ORGANIZATION_ABBREVIATIONS.get(normalized)
            if not replacement:
                spelled = self._spell_out_letters(token)
                return spelled if spelled else token
            prefix = match.string[max(0, match.start() - 15):match.start()].lower()
            if "gạch ngang" in prefix:
                return token
            return replacement

        return pattern.sub(repl, text)

    def _expand_unit_numbers(self, text: str) -> str:
        def repl(match: re.Match[str]) -> str:
            label = match.group(1)
            number = match.group(2)
            digits_words = self._digits_to_words(number)
            return f"{label} {digits_words}" if digits_words else match.group(0)

        return UNIT_PATTERN.sub(repl, text)

    def _expand_measurement_units(self, text: str) -> str:
        def repl_number(match: re.Match[str]) -> str:
            value = match.group(1)
            unit = match.group(2)
            word = MEASUREMENT_UNITS.get(unit.lower(), unit)
            return f"{value} {word}"

        text = MEASUREMENT_WITH_NUMBER_PATTERN.sub(repl_number, text)

        def repl_unit(match: re.Match[str]) -> str:
            unit = match.group(1)
            return MEASUREMENT_UNITS.get(unit.lower(), unit)

        return MEASUREMENT_STANDALONE_PATTERN.sub(repl_unit, text)

    def _expand_currency_amounts(self, text: str) -> str:
        def repl(match: re.Match[str]) -> str:
            number_part = match.group(1)
            scale_group = match.group(3)

            amount = self._parse_number_string(number_part)
            if amount is None:
                return match.group(0)

            scale_multiplier = 1
            if scale_group:
                scale = scale_group.lower().strip()
                if "triệu" in scale:
                    scale_multiplier = 1_000_000
                elif "nghìn" in scale or "ngàn" in scale:
                    scale_multiplier = 1_000
                elif "tỷ" in scale:
                    scale_multiplier = 1_000_000_000

            total = int(round(amount * scale_multiplier))
            words = self._number_to_words_vi(total)
            return f"{words} đồng"

        return CURRENCY_PATTERN.sub(repl, text)

    def _spell_out_letters(self, token: str) -> str | None:
        if len(token) < 2:
            return None
        if token != token.upper():
            return None

        letter_words: list[str] = []
        for ch in token:
            if not ch.isalpha():
                return None
            word = LETTER_PHONETIC.get(ch.upper())
            if not word:
                return None
            letter_words.append(word)

        return " ".join(letter_words)

    def _normalize_document_codes(self, text: str) -> str:
        def repl(match: re.Match[str]) -> str:
            prefix = match.group(1)
            number = match.group(2)
            suffix = match.group(3)
            number_words = self._digits_to_words(number)
            suffix_text = self._expand_document_suffix(suffix)
            prefix_word = prefix.lower()
            if suffix_text:
                return f"{prefix_word} {number_words}, {suffix_text}"
            return f"{prefix_word} {number_words}"

        return DOCUMENT_CODE_PATTERN.sub(repl, text)

    def _expand_document_suffix(self, suffix: str) -> str:
        parts = [part.strip() for part in suffix.split('/') if part.strip()]
        expanded_parts: list[str] = []
        for part in parts:
            segments = [seg.strip() for seg in re.split(r"[-\u2013\u2014]", part) if seg.strip()]
            if not segments:
                continue
            expanded_segments: list[str] = []
            for seg in segments:
                spelled = self._spell_out_letters(seg)
                if spelled:
                    expanded_segments.append(spelled)
                    continue
                if seg.isdigit():
                    expanded_segments.append(self._digits_to_words(seg))
                    continue
                expanded_segments.append(seg)
            expanded_parts.append(" gạch ngang ".join(expanded_segments))
        return ", ".join(expanded_parts)

    def _normalize_time_ranges(self, text: str) -> str:
        def repl(match: re.Match[str]) -> str:
            start_words = self._time_token_to_words(match.group("start"))
            end_words = self._time_token_to_words(match.group("end"))
            if not start_words or not end_words:
                return match.group(0)
            prefix = match.string[:match.start()]
            if re.search(r"(?i)\btừ\s*$", prefix):
                return f"{start_words} đến {end_words}"
            return f"từ {start_words} đến {end_words}"

        return TIME_RANGE_PATTERN.sub(repl, text)

    def _normalize_time_tokens(self, text: str) -> str:
        def repl(match: re.Match[str]) -> str:
            token = match.group(1)
            words = self._time_token_to_words(token)
            return words if words else match.group(0)

        return TIME_PATTERN.sub(repl, text)

    def _time_token_to_words(self, token: str) -> str | None:
        token = token.strip()
        lower = token.lower()

        hour: int | None = None
        minute: int | None = None

        match_gio = re.match(r"(\d{1,2})\s*giờ\s*(\d{1,2})?", lower)
        if match_gio:
            hour = int(match_gio.group(1))
            minute = int(match_gio.group(2)) if match_gio.group(2) else None
        elif 'h' in lower:
            hour_part, minute_part = lower.split('h', 1)
            hour_part = hour_part.strip()
            minute_part = minute_part.strip()
            if hour_part.isdigit():
                hour = int(hour_part)
                if minute_part:
                    if minute_part.isdigit():
                        minute = int(minute_part)
                else:
                    minute = None
        elif ':' in lower:
            hour_part, minute_part = lower.split(':', 1)
            if hour_part.isdigit() and minute_part.isdigit():
                hour = int(hour_part)
                minute = int(minute_part)
        elif re.fullmatch(r"0\d{3}", token):
            hour = int(token[:2])
            minute = int(token[2:])
        else:
            return None

        if hour is None:
            return None
        if hour > 23:
            return None
        if minute is not None and minute > 59:
            return None

        hour_words = self._number_to_words_vi(hour)
        if minute is None or minute == 0:
            return f"{hour_words} giờ"

        minute_words = self._number_to_words_vi(minute)
        return f"{hour_words} giờ {minute_words}"

    def split(self, text: str, *, pre_normalized: bool = False) -> List[str]:
        """Split text into chunks suitable for TTS inference.

        Set ``pre_normalized`` to True when ``text`` already passed through ``normalize``.
        """
        normalized = text if pre_normalized else self.normalize(text)
        if not normalized:
            return []

        sentences = re.split(r"(?<=[\.\!?…;:])\s+|[\r\n]+", normalized)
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
                if sentence and sentence[-1] in {'.', ';'}:
                    segments.append(" ".join(buffer).strip())
                    buffer, current_len = [], 0
            else:
                if buffer:
                    segments.append(" ".join(buffer).strip())
                buffer = [sentence]
                current_len = sentence_len

        if buffer:
            segments.append(" ".join(buffer).strip())

        return segments

    def _chunk_long_sentence(self, sentence: str, limit: int) -> List[str]:
        if not sentence:
            return []

        length = len(sentence)
        segments: List[str] = []
        start = 0

        while start < length:
            while start < length and sentence[start].isspace():
                start += 1
            if start >= length:
                break

            remaining_len = length - start
            if remaining_len <= limit:
                segments.append(sentence[start:].strip())
                break

            window_end = min(length, start + limit)
            break_pos = None

            for idx in range(window_end, start, -1):
                ch = sentence[idx - 1]
                if ch in {';', ':'}:
                    break_pos = idx - 1
                    break
                if ch in {'–', '—'}:
                    break_pos = idx - 1
                    break
                if (
                    ch == '-'
                    and idx - 2 >= start
                    and sentence[idx - 2].isspace()
                    and (idx < length and sentence[idx].isspace())
                ):
                    break_pos = idx - 1
                    break

            if break_pos is None:
                for idx in range(window_end, start, -1):
                    if sentence[idx - 1].isspace():
                        break_pos = idx - 1
                        break

            if break_pos is None or break_pos <= start:
                break_pos = window_end - 1

            segment = sentence[start : break_pos + 1].strip()
            if segment:
                segments.append(segment)

            start = break_pos + 1
            while start < length and sentence[start].isspace():
                start += 1

        return segments

    def iter_segments(self, text: str, *, pre_normalized: bool = False) -> Iterable[str]:
        """Yield normalized segments lazily (optionally skipping re-normalization)."""
        for segment in self.split(text, pre_normalized=pre_normalized):
            yield segment
