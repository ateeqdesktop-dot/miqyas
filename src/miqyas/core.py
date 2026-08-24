"""Deterministic OCR quality primitives with Arabic-aware normalization."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass
from difflib import SequenceMatcher
from typing import Any

_DIACRITICS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_TATWEEL = "\u0640"
_ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

@dataclass(frozen=True)
class SampleResult:
    sample_id: str
    reference: str
    prediction: str
    cer: float
    wer: float
    char_errors: int
    word_errors: int
    reference_chars: int
    reference_words: int
    status: str
    error_tags: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["error_tags"] = list(self.error_tags)
        return data

@dataclass(frozen=True)
class EvaluationResult:
    name: str
    samples: tuple[SampleResult, ...]
    mean_cer: float
    mean_wer: float
    pass_rate: float
    threshold_cer: float | None
    threshold_wer: float | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "summary": {
                "samples": len(self.samples),
                "mean_cer": self.mean_cer,
                "mean_wer": self.mean_wer,
                "pass_rate": self.pass_rate,
                "threshold_cer": self.threshold_cer,
                "threshold_wer": self.threshold_wer,
            },
            "samples": [s.to_dict() for s in self.samples],
        }

def normalize_arabic(text: str, *, strip_diacritics: bool = True, remove_tatweel: bool = True, normalize_digits: bool = True) -> str:
    """Normalize text without reversing display order or changing semantic punctuation."""
    text = unicodedata.normalize("NFKC", text or "")
    if normalize_digits:
        text = text.translate(_ARABIC_DIGITS)
    if strip_diacritics:
        text = _DIACRITICS.sub("", text)
    if remove_tatweel:
        text = text.replace(_TATWEEL, "")
    text = text.replace("\u0649", "ى")
    text = re.sub(r"[\t\r\n ]+", " ", text).strip()
    return text

def _edit_distance(a: list[str], b: list[str]) -> tuple[int, list[tuple[str, str | None, str | None]]]:
    rows = len(a) + 1
    cols = len(b) + 1
    dp = [[0] * cols for _ in range(rows)]
    for i in range(rows): dp[i][0] = i
    for j in range(cols): dp[0][j] = j
    for i in range(1, rows):
        for j in range(1, cols):
            cost = 0 if a[i-1] == b[j-1] else 1
            dp[i][j] = min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + cost)
    sm = SequenceMatcher(a=a, b=b)
    ops=[]
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal": continue
        width=max(i2-i1,j2-j1)
        for k in range(width):
            ops.append((tag, a[i1+k] if i1+k<i2 else None, b[j1+k] if j1+k<j2 else None))
    return dp[-1][-1], ops

def _error_tags(reference: str, prediction: str) -> tuple[str, ...]:
    tags=[]
    if any(c in reference for c in "ابتثجحخدذرزسشصضطظعغفقكلمنهوي") and reference != prediction:
        tags.append("arabic-text-mismatch")
    if any(c in reference for c in "٠١٢٣٤٥٦٧٨٩") and not any(c in prediction for c in "٠١٢٣٤٥٦٧٨٩"):
        tags.append("digit-normalization")
    if reference.count(" ") != prediction.count(" "):
        tags.append("segmentation")
    if any(c in prediction for c in "|+-=") and not any(c in reference for c in "|+-="):
        tags.append("structural-noise")
    return tuple(tags)

def evaluate_sample(sample_id: str, reference: str, prediction: str, *, normalize: bool = True, strip_diacritics: bool = True, threshold_cer: float | None = None, threshold_wer: float | None = None) -> SampleResult:
    ref = normalize_arabic(reference, strip_diacritics=strip_diacritics) if normalize else reference
    pred = normalize_arabic(prediction, strip_diacritics=strip_diacritics) if normalize else prediction
    char_errors, _ = _edit_distance(list(ref), list(pred))
    ref_words = ref.split()
    pred_words = pred.split()
    word_errors, _ = _edit_distance(ref_words, pred_words)
    cer = char_errors / max(1, len(ref))
    wer = word_errors / max(1, len(ref_words))
    passed = (threshold_cer is None or cer <= threshold_cer) and (threshold_wer is None or wer <= threshold_wer)
    return SampleResult(sample_id, ref, pred, cer, wer, char_errors, word_errors, len(ref), len(ref_words), "pass" if passed else "fail", _error_tags(ref, pred))

def evaluate(name: str, rows: list[dict[str, str]], *, normalize: bool = True, strip_diacritics: bool = True, threshold_cer: float | None = None, threshold_wer: float | None = None) -> EvaluationResult:
    samples=tuple(evaluate_sample(str(row["id"]), row["reference"], row["prediction"], normalize=normalize, strip_diacritics=strip_diacritics, threshold_cer=threshold_cer, threshold_wer=threshold_wer) for row in rows)
    return EvaluationResult(name, samples, sum(s.cer for s in samples)/max(1,len(samples)), sum(s.wer for s in samples)/max(1,len(samples)), sum(s.status=="pass" for s in samples)/max(1,len(samples)), threshold_cer, threshold_wer)
