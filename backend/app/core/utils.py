# app/core/utils.py
from datetime import datetime

def build_filename(original_text: str) -> str:
    cleaned = " ".join(original_text.strip().split())
    if not cleaned:
        return "tts-output"
    words = cleaned.split()[:6]
    slug = "-".join(words).lower()
    safe = "".join(c for c in slug if c.isalnum() or c == "-") or "tts-output"
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{timestamp}-{safe}.wav"

def approximate_g2p(text: str) -> str:
    mapping = {
        "ch": "t͡ʃ", "ngh": "ŋ", "ng": "ŋ", "nh": "ɲ", "th": "tʰ",
        "ph": "f", "kh": "x", "gh": "ɣ", "tr": "ʈ", "gi": "z",
        "d": "z", "đ": "ɗ",
    }
    out_tokens = []
    for word in text.split():
        w = word.lower()
        w = ''.join(ch for ch in w if ch.isalpha() or ch in 'ăâêôơư')
        i = 0
        tokens = []
        while i < len(w):
            if i + 3 <= len(w) and w[i:i+3] in mapping:
                tokens.append(mapping[w[i:i+3]])
                i += 3
                continue
            if i + 2 <= len(w) and w[i:i+2] in mapping:
                tokens.append(mapping[w[i:i+2]])
                i += 2
                continue
            tokens.append(w[i])
            i += 1
        out_tokens.append(' '.join(tokens))
    return ' | '.join(out_tokens)