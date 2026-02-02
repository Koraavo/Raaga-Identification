"""
Utilities for parsing Saraga annotation files (phrases, sections, tempo, sama).

This module focuses on phrase annotations that contain solfège symbols:
{S, r, R, g, G, m, M, P, d, D, n, N}
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple


SOLFEGE_TO_NOTE = {
    "S": "Sa",
    "r": "Re1",
    "R": "Re2",
    "g": "Ga1",
    "G": "Ga2",
    "m": "Ma1",
    "M": "Ma2",
    "P": "Pa",
    "d": "Dha1",
    "D": "Dha2",
    "n": "Ni1",
    "N": "Ni2",
}


def _parse_phrase_tokens(text: str) -> List[str]:
    """Parse solfège tokens and map to note names."""
    tokens = []
    for raw in text.replace("-", " ").split():
        token = raw.strip()
        if token in SOLFEGE_TO_NOTE:
            tokens.append(SOLFEGE_TO_NOTE[token])
    return tokens


def parse_phrase_annotations(file_path: Path) -> List[Dict]:
    """
    Parse phrase annotation file.

    Expected formats (best-effort):
      - TSV/CSV with: start  end  phrase
      - Space-separated with: start end phrase
    """
    phrases: List[Dict] = []
    if not file_path.exists():
        return phrases

    for line in file_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        # Try tab-separated first
        if "\t" in line:
            parts = [p.strip() for p in line.split("\t") if p.strip()]
        else:
            parts = [p.strip() for p in line.split() if p.strip()]

        if len(parts) < 3:
            continue

        try:
            start = float(parts[0])
            end = float(parts[1])
        except ValueError:
            continue

        phrase_text = " ".join(parts[2:])
        notes = _parse_phrase_tokens(phrase_text)

        phrases.append(
            {
                "start": start,
                "end": end,
                "solfege": phrase_text,
                "notes": notes,
            }
        )

    return phrases


def compute_phrase_ngrams(phrases: List[Dict], n: int = 3) -> Dict[str, int]:
    """Compute n-grams from annotated phrases."""
    ngrams: Dict[str, int] = {}
    for phrase in phrases:
        notes = phrase.get("notes", [])
        if len(notes) < n:
            continue
        for i in range(len(notes) - n + 1):
            ngram = "-".join(notes[i : i + n])
            ngrams[ngram] = ngrams.get(ngram, 0) + 1
    return ngrams


def find_phrase_annotation(annotation_dir: Path, audio_stem: str) -> Optional[Path]:
    """Find a phrase annotation file matching an audio stem."""
    if not annotation_dir.exists():
        return None

    candidates = []
    for path in annotation_dir.rglob("*"):
        if path.is_file():
            name = path.name.lower()
            if audio_stem.lower() in name and "phrase" in name:
                candidates.append(path)

    return candidates[0] if candidates else None