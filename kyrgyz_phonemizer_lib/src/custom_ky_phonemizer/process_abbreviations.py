ABBREVIATIONS = {
    "СССР": "эсэсэсэр",
    "РСК": "эрэска",
    "ЖК": "жыка",
    "ССР": "эсэсэр",
    "КР": "кыэр",
    "КГУ": "кыгыу",
    "КНУ": "кыныу",
    "МИД": "мид",
    "АКШ": "акышы",
    "ООН": "оон",
    "КТРК": "кытыэрка",
    "МВД": "эмвыды",
    "КГБ": "кыгыбы",
}

def process_abbreviations(text: str) -> str:
    # простая замена (регистрозависимо)
    for abb, repl in ABBREVIATIONS.items():
        text = text.replace(abb, repl)
    return text
