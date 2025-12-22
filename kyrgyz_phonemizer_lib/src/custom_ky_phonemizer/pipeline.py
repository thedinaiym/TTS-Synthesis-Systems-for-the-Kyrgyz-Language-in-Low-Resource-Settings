from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from .phonemizer import CustomKyrgyzPhonemizer
from . import num_to_text, symbols_to_text, process_abbreviations

_LATIN_WORD = re.compile(r"[A-Za-z]+")
_SPACES = re.compile(r"\s+")
_DASHES = {"–": "-", "—": "-", "−": "-", "-": "-"}

# Частая проблема датасетов: латинские буквы, похожие на кириллицу
_CONFUSABLES = str.maketrans({
    "a": "а", "c": "с", "e": "е", "o": "о", "p": "р", "x": "х", "y": "у", "k": "к", "m": "м", "t": "т", "b": "в", "h": "н",
    "A": "А", "C": "С", "E": "Е", "O": "О", "P": "Р", "X": "Х", "Y": "У", "K": "К", "M": "М", "T": "Т", "B": "В", "H": "Н",
})

def fix_confusables(text: str) -> str:
    return text.translate(_CONFUSABLES)


def normalize_text(text: str, *, remove_latin: bool = True) -> str:
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)

    # NFC
    text = unicodedata.normalize("NFC", text)

    # исправляем латинские “двойники”
    text = fix_confusables(text)

    # дефисы
    for old, new in _DASHES.items():
        text = text.replace(old, new)

    # невидимые символы
    text = text.replace("\u00ad", "")  # soft hyphen
    text = text.replace("\u200b", "")  # zero width space

    if remove_latin:
        text = _LATIN_WORD.sub("", text)

    # пробелы
    text = _SPACES.sub(" ", text).strip()
    return text


def prepare_text(text: str, *, remove_latin: bool = True, remove_ascii_symbols: bool = False) -> str:
    """
    Полный препроцесс:
    1) normalize_text
    2) symbols -> words
    3) abbreviations
    4) numbers -> words
    """
    text = normalize_text(text, remove_latin=remove_latin)
    text = symbols_to_text.convert_symbols_to_text(text, remove_ascii=remove_ascii_symbols)
    text = process_abbreviations.process_abbreviations(text)
    text = num_to_text.convert_numbers_to_text(text)
    return text


def phonemize_text(
    text: str,
    *,
    keep_punct: bool = True,
    with_stress: bool = True,
    remove_latin: bool = True,
    remove_ascii_symbols: bool = False,
) -> str:
    prepared = prepare_text(text, remove_latin=remove_latin, remove_ascii_symbols=remove_ascii_symbols)
    ph = CustomKyrgyzPhonemizer(preserve_punctuation=keep_punct, with_stress=with_stress)
    return ph.phonemize([prepared])[0]


def phonemize_file(
    input_path: str | Path,
    output_path: str | Path,
    *,
    keep_punct: bool = True,
    with_stress: bool = True,
    encoding: str = "utf-8",
    remove_latin: bool = True,
    remove_ascii_symbols: bool = False,
) -> None:
    input_path = Path(input_path)
    output_path = Path(output_path)

    text = input_path.read_text(encoding=encoding, errors="ignore")

    out = phonemize_text(
        text,
        keep_punct=keep_punct,
        with_stress=with_stress,
        remove_latin=remove_latin,
        remove_ascii_symbols=remove_ascii_symbols,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(out, encoding=encoding)
