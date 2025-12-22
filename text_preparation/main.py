from __future__ import annotations

import re
from pathlib import Path

from custom_ky_phonemizer.pipeline import prepare_text
from custom_ky_phonemizer.phonemizer import CustomKyrgyzPhonemizer


SENT_SPLIT_RE = re.compile(r"(?<=[.!?…])\s+", flags=re.MULTILINE)


def split_sentences(text: str) -> list[str]:
    """
    Простая сегментация по конечной пунктуации.
    1) схлопываем переносы строк в пробел
    2) делим по [. ! ? …] + пробел(ы)
    """
    if not text:
        return []

    # превращаем любые пробельные последовательности (включая переносы) в один пробел
    text = re.sub(r"\s+", " ", text).strip()

    # делим на предложения
    parts = SENT_SPLIT_RE.split(text)

    # чистим пустые
    parts = [p.strip() for p in parts if p and p.strip()]
    return parts


def process_file(
    input_path: Path,
    output_path: Path,
    *,
    keep_punct_in_phonemes: bool = False,
    with_stress: bool = True,
    remove_ascii_symbols: bool = True,
) -> None:
    raw = input_path.read_text(encoding="utf-8", errors="ignore")
    sentences = split_sentences(raw)

    phonemizer = CustomKyrgyzPhonemizer(
        preserve_punctuation=keep_punct_in_phonemes,
        with_stress=with_stress,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        for sent in sentences:
            # строка 1: оригинал (как есть, но с нормальными пробелами)
            original = sent.strip()

            # подготовка: символы->слова, сокращения, цифры->слова, чистка латиницы/ASCII
            prepared = prepare_text(
                original,
                remove_latin=True,
                remove_ascii_symbols=remove_ascii_symbols,
            )

            # фонемизация (на вход уже подготовленный текст)
            phon = phonemizer.phonemize([prepared])[0].strip()

            # записываем 2 строки
            f.write(original + "\n")
            f.write(phon + "\n\n")


def main():
    input_path = Path("dataset/uncleaned_data/literature.txt")
    output_path = Path("dataset/cleaned_data/literature.txt")

    process_file(
        input_path,
        output_path,
        keep_punct_in_phonemes=False,  # <- если хочешь точки/запятые в фонемах, поставь True
        with_stress=True,              # ударение ˈ включено
        remove_ascii_symbols=True,     # убирает латиницу/ASCII-шум (например "OK")
    )

    print(f"OK: written -> {output_path.resolve()}")


if __name__ == "__main__":
    main()
