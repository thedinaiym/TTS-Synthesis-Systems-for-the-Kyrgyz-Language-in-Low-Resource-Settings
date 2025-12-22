from __future__ import annotations

from .letters import (
    LETTER_PHONEM_MATCHES,
    BACK_VOWEL_PHONEMES,
    DOUBLE_VOWEL,
    FRONT_VOWEL_PHONEMES,
    ALL_PHONEMES,
    STRESS_SYMBOL,
    ANY_CONSONANT,
)

from . import stress
from .detect_language import check_word_is_russian_pymorphy
from . import num_to_text, symbols_to_text, process_abbreviations


class CustomKyrgyzPhonemizer:
    def __init__(self, preserve_punctuation: bool = True, with_stress: bool = True) -> None:
        self.preserve_punctuation = preserve_punctuation
        self.with_stress = with_stress

        self.text: list[str] = []
        self.phonemes: list[str] = []

        # новое: русскость на каждую позицию текста (включая вставки ˈ и й)
        self.is_russian_at: list[bool] = []

    def reset(self):
        self.text = []
        self.phonemes = []
        self.is_russian_at = []

    def phonemize(self, texts_list: list[str]) -> list[str]:
        res_list = []
        for text in texts_list:
            # 1) числа/символы/сокращения
            text = num_to_text.convert_numbers_to_text(text)
            text = symbols_to_text.convert_symbols_to_text(text)
            text = process_abbreviations.process_abbreviations(text)

            # 2) базовая подготовка
            self.text = list(text.lower().strip())

            # 3) если не сохраняем пунктуацию — убираем, но оставляем пробелы
            if not self.preserve_punctuation:
                self.remove_punctuation()

            # 4) определяем русскость по позициям
            self.detect_russian_words()

            # 5) ударения (и синхронно вставляем флаги)
            if self.with_stress:
                self.set_stresses()

            # 6) базовая замена букв на фонемы
            self.make_base_replacement()

            # 7) правила для букв: к г ж л е в б
            self.process_except_letters()

            # 8) долгие гласные
            self.process_double_vowels()

            res_list.append("".join(self.phonemes))
            self.reset()
        return res_list

    def remove_punctuation(self) -> None:
        new_text = []
        for ch in self.text:
            if ch.isalpha() or ch == " " or ch == STRESS_SYMBOL:
                new_text.append(ch)
        self.text = new_text

    # ---------- НОВОЕ: русскость по позициям ----------
    def detect_russian_words(self):
        self.is_russian_at = [False] * len(self.text)

        word = ""
        start = None

        for i in range(len(self.text) + 1):
            ch = self.text[i] if i < len(self.text) else None

            if ch is not None and ch.isalpha():
                if start is None:
                    start = i
                word += ch
            else:
                if word and start is not None:
                    flag = check_word_is_russian_pymorphy(word)
                    for j in range(start, i):
                        self.is_russian_at[j] = flag
                word = ""
                start = None

    def is_russian_pos(self, i: int) -> bool:
        if i < 0 or i >= len(self.is_russian_at):
            return False
        return self.is_russian_at[i]

    # ---------- Ударения ----------
    def set_stresses(self):
        word = ""
        word_start = None
        stress_positions: list[int] = []

        for i in range(len(self.text) + 1):
            ch = self.text[i] if i < len(self.text) else None

            if ch is not None and ch.isalpha():
                if word_start is None:
                    word_start = i
                word += ch
            else:
                if word and word_start is not None:
                    st = stress.get_stress_ky(word)
                    stress_positions.append(word_start + st)
                word = ""
                word_start = None

        # вставляем ˈ с поправкой на сдвиг + синхронизируем is_russian_at
        added = 0
        for idx in stress_positions:
            insert_at = idx + added
            self.text.insert(insert_at, STRESS_SYMBOL)
            self.is_russian_at.insert(insert_at, False)  # ˈ не часть слова
            added += 1

    # ---------- Базовая замена ----------
    def make_base_replacement(self):
        self.phonemes = []
        for ch in self.text:
            self.phonemes.append(LETTER_PHONEM_MATCHES.get(ch, ch))

    # ---------- Правила для отдельных букв ----------
    def process_except_letters(self):
        self.process_k()
        self.process_g()
        self.process_j()
        self.process_l()
        self.process_e()
        self.process_v()
        self.process_b()

    def process_k(self):
        for i in range(len(self.phonemes)):
            if self.phonemes[i] == "k":
                if not self.is_russian_pos(i):
                    left = get_left_neighbor_phoneme(self.phonemes, i)
                    right = get_right_neighbor_phoneme(self.phonemes, i)

                    # жоон үндүүлөр -> q
                    if left in BACK_VOWEL_PHONEMES or right in BACK_VOWEL_PHONEMES:
                        self.phonemes[i] = "q"
                    # к в начале слова перед передними -> g (как у тебя было)
                    elif right in FRONT_VOWEL_PHONEMES and left == "":
                        self.phonemes[i] = "g"

                    # фамилии "-беков-" читаем как k (условие из твоего кода)
                    left_left = get_left_neighbor_phoneme(self.phonemes, i - 1)
                    right_right = get_right_neighbor_phoneme(self.phonemes, i + 1)
                    if left_left + left + self.phonemes[i] + right + right_right == "beqov":
                        self.phonemes[i] = "k"

    def process_g(self):
        for i in range(len(self.phonemes)):
            if self.phonemes[i] == "g":
                if not self.is_russian_pos(i):
                    left = get_left_neighbor_phoneme(self.phonemes, i)
                    right = get_right_neighbor_phoneme(self.phonemes, i)
                    if left in BACK_VOWEL_PHONEMES or right in BACK_VOWEL_PHONEMES:
                        self.phonemes[i] = "ʁ"

    def process_j(self):
        # В LETTER_PHONEM_MATCHES "ж" = "dʒ"
        # если слово русское -> "ʐ"
        for i in range(len(self.phonemes)):
            if self.phonemes[i] == "dʒ":
                if self.is_russian_pos(i):
                    self.phonemes[i] = "ʐ"

    def process_l(self):
        for i in range(len(self.phonemes)):
            if self.phonemes[i] == "l":
                left = get_left_neighbor_phoneme(self.phonemes, i)
                right = get_right_neighbor_phoneme(self.phonemes, i)
                next_letter = self._peek_next_letter(i)
                if left in FRONT_VOWEL_PHONEMES or right in FRONT_VOWEL_PHONEMES or next_letter == "ь":
                    self.phonemes[i] = "lʲ"

    def process_e(self):
        # е после гласной -> je (вставляем j)
        for i in range(len(self.phonemes)):
            if self.phonemes[i] == "e":
                left = get_left_neighbor_phoneme(self.phonemes, i)
                if (
                    not self.is_russian_pos(i)
                    and left in (FRONT_VOWEL_PHONEMES + BACK_VOWEL_PHONEMES)
                    and left != "e"
                ):
                    # вставляем j в phonemes + соответствующий "й" в text
                    self.phonemes.insert(i, "j")
                    self.text.insert(i, "й")
                    # синхронизируем русскость: наследуем от позиции i (внутри того же слова)
                    self.is_russian_at.insert(i, self.is_russian_at[i] if i < len(self.is_russian_at) else False)

    def process_v(self):
        # в конце слова или перед согласной: v -> f
        for i in range(len(self.phonemes)):
            if self.phonemes[i] == "v":
                right_ph = get_right_neighbor_phoneme(self.phonemes, i)
                if right_ph == "":
                    self.phonemes[i] = "f"
                else:
                    right_letter = self._peek_next_letter(i)
                    if right_letter in ANY_CONSONANT:
                        self.phonemes[i] = "f"

    def process_b(self):
        # б между гласными -> ʋ (если не русское)
        for i in range(len(self.phonemes)):
            if self.phonemes[i] == "b":
                if not self.is_russian_pos(i):
                    left = get_left_neighbor_phoneme(self.phonemes, i)
                    right = get_right_neighbor_phoneme(self.phonemes, i)
                    if left in (FRONT_VOWEL_PHONEMES + BACK_VOWEL_PHONEMES) and right in (
                        FRONT_VOWEL_PHONEMES + BACK_VOWEL_PHONEMES
                    ):
                        self.phonemes[i] = "ʋ"

    # ---------- Долгие гласные ----------
    def process_double_vowels(self):
        for i in range(len(self.phonemes) - 1):
            double = self.phonemes[i] + self.phonemes[i + 1]
            if double in DOUBLE_VOWEL:
                self.phonemes[i] = DOUBLE_VOWEL[double]
                self.phonemes[i + 1] = ""

    # ---------- Вспомогательные ----------
    def _peek_next_letter(self, i: int) -> str:
        j = i + 1
        if j >= len(self.text):
            return ""
        if self.text[j] == STRESS_SYMBOL:
            j += 1
        return self.text[j] if j < len(self.text) else ""


def get_left_neighbor_phoneme(phonemes_lst: list[str], current_position: int) -> str:
    for i in range(current_position - 1, -1, -1):
        if phonemes_lst[i] in ALL_PHONEMES:
            return phonemes_lst[i]
        if phonemes_lst[i] == STRESS_SYMBOL:
            continue
        break
    return ""


def get_right_neighbor_phoneme(phonemes_lst: list[str], current_position: int) -> str:
    for i in range(current_position + 1, len(phonemes_lst)):
        if phonemes_lst[i] in ALL_PHONEMES:
            return phonemes_lst[i]
        if phonemes_lst[i] == STRESS_SYMBOL:
            continue
        break
    return ""
