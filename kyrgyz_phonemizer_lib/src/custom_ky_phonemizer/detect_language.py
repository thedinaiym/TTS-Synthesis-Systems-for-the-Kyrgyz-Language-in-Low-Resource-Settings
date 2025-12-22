"""
Опциональный детектор русских слов.

Главная идея:
- если в слове есть ң/ө/ү => почти наверняка кыргызское => False
- сильные русские маркеры: ё/щ/ъ => True
- русские суффиксы: -ция/-ство/-ский/... => True
- если установлен pymorphy2 + dicts: используем как основной сигнал
"""

from __future__ import annotations

import re

# Кыргызские сильные буквы
_KY_STRONG = re.compile(r"[ңҢөӨүҮ]")

# Русские сильные маркеры
_RU_STRONG = re.compile(r"[ёЁщЩъЪ]")

# Частые русские суффиксы (заимствования/термины)
_RU_SUFFIX = re.compile(
    r"(ция|ство|ский|тель|ировать|ирование|ология|мент|изм|ист|ческий|тация|факция|"
    r"логия|графия|педия|сервис|банк|номер|профиль|аккаунт)$",
    re.IGNORECASE
)


def check_word_is_russian_pymorphy(word: str) -> bool:
    w = (word or "").strip()
    if not w:
        return False

    # 1) Кыргызские специфичные буквы => НЕ русское
    if _KY_STRONG.search(w):
        return False

    # 2) Сильные русские маркеры
    if _RU_STRONG.search(w):
        return True

    # 3) Суффиксы русских/международных терминов
    if _RU_SUFFIX.search(w):
        return True

    # 4) pymorphy2 (если есть) — самый полезный сигнал
    try:
        import pymorphy2  # type: ignore

        morph = pymorphy2.MorphAnalyzer()
        parses = morph.parse(w)
        if not parses:
            return False

        best = parses[0]
        # score >= 0.2 достаточно, чтобы считать "похоже на русское"
        return best.score >= 0.2

    except Exception:
        # если нет pymorphy2 — не считаем русским по умолчанию
        return False
