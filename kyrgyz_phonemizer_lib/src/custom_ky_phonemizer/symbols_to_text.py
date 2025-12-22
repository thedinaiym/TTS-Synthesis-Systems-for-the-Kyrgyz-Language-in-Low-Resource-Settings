import re

# Расширенный набор: можно дополнять под свой корпус
MATCHES = {
    "%": "процент",
    "№": "номер",
    "+": "плюс",
    "=": "тең",
    "&": "жана",
    "@": "эт",
    "#": "хэш",
    "$": "доллар",
    "€": "евро",
    "₽": "рубль",
    "₸": "тенге",
}

# оставляем базовую пунктуацию
_ALLOWED_PUNCT = set(list(".,!?;:()[]{}«»\"'—–- "))

def convert_symbols_to_text(text: str, *, remove_ascii: bool = False) -> str:
    """Заменяет известные символы на слова.
    remove_ascii=True дополнительно удалит "шум" из ASCII (кроме базовой пунктуации).
    """
    text_list = list(text)
    for i, ch in enumerate(text_list):
        if ch in MATCHES:
            repl = MATCHES[ch]
            # добавим пробел слева, если нужно
            if i > 0 and text_list[i-1] not in (" ", "\n", "\t"):
                repl = " " + repl
            text_list[i] = repl

    text = "".join(text_list)

    if remove_ascii:
        # Удаляем "английские" символы, которые часто попадают в текст (в т.ч. латиница),
        # но сохраняем цифры/пробелы/пунктуацию — цифры потом разворачиваем отдельно.
        out = []
        for ch in text:
            if ch in _ALLOWED_PUNCT:
                out.append(ch)
            elif "0" <= ch <= "9":
                out.append(ch)
            elif "A" <= ch <= "Z" or "a" <= ch <= "z":
                # выбрасываем латиницу
                continue
            else:
                out.append(ch)
        text = "".join(out)

    return text
