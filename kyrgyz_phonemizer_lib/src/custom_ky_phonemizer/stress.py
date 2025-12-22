from . import syllabify
from .stress_exceptions import (
    NUMBERS, QUESTION_NOUNS, QUESTION_BI_SUFFIXES, PERSONAL_SUFFIXES, POWERING_ADJECTIVE_EXCEPTIONS
)
from .letters import ANY_VOWEL

def get_stress_ky(word: str) -> int:
    word = word.lower().strip()
    if word in NUMBERS:
        return 0

    syls = syllabify.syllabify_ky(word).split('-')

    if syls[-1] in QUESTION_BI_SUFFIXES:
        return 0

    # личные окончания: ударение на предпоследний слог (если слогов > 2)
    if syls[-1] in PERSONAL_SUFFIXES and len(syls) > 2:
        counter = 0
        for s in syls[:-2]:
            counter += len(s)
        return counter

    if word in QUESTION_NOUNS:
        return 0

    if is_powering_adjective(syls):
        return 0

    # по умолчанию: последний слог
    counter = 0
    for s in syls[:-1]:
        counter += len(s)
    return counter

def is_powering_adjective(syls: list) -> bool:
    if len(syls) < 2:
        return False

    joined = "".join(syls)
    if joined in POWERING_ADJECTIVE_EXCEPTIONS:
        return True

    first_vowel = get_syl_vowel(syls[0])
    second_vowel = get_syl_vowel(syls[1])
    if first_vowel != second_vowel and syls[0][-1] != "п":
        return False

    # типа "сап-сары": первая часть совпадает по согласной
    if len(syls[0]) == 3 and syls[0][0] == syls[1][0]:
        return True

    if syls[0][-1] == 'п' and syls[1][0] == 'п':
        return True

    return False

def get_syl_vowel(syl: str):
    for vowel in ANY_VOWEL:
        if vowel in syl:
            return vowel
    return None
