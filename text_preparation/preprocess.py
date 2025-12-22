import re
import unicodedata
import random
import json
from nltk.tokenize import sent_tokenize
from nltk.tokenize import word_tokenize


class PreprocessText:
    def __init__(self):

        with open('./utils/interjactions.json', 'r', encoding='utf-8') as f:
            interjactions = json.load(f)
        self.interjactions = interjactions

        with open('./utils/question_words.json', 'r', encoding='utf-8') as f:
            question_words = json.load(f)
        self.question_words = question_words

        with open('./utils/accent_map.json', 'r', encoding='utf-8') as f:
            accent_map = json.load(f)
        self.accent_map = accent_map

        with open('./utils/meta_sounds.json', 'r', encoding='utf-8') as f:
            meta_sounds = json.load(f)
        self.meta_sounds = meta_sounds

        with open('./utils/accent_exceptions.json', 'r', encoding='utf-8') as f:
            accent_exceptions = json.load(f)
        self.accent_exceptions = accent_exceptions

        with open('./utils/affixes.json', 'r', encoding='utf-8') as f:
            affixes = json.load(f)
        self.affixes = affixes

        self.accent = "\u0301"


    def _accent_last_vowel(self, text: str) -> str:
        '''ставить ударение на последнюю гласную слова'''

        pattern = r'[АЕЁИОУЫЭЮЯӨҮаеёиоуыэюяөү]'
        matches = list(re.finditer(pattern, text))
        if matches != []:
            last_match = matches[-1]
            idx = last_match.start()
            char = last_match.group()
            accented_char = char + '\u0301'
            return text[:idx] + accented_char + text[idx + 1:]
        else:
            return text


    def _remove_accents_but_keep_breve(self, text: str) -> str:
        '''удаляет ударения, но оставляет галочку над й'''
        normalized = unicodedata.normalize('NFD', text)
        filtered = ''.join(
            c for c in normalized
            if not (unicodedata.category(c) == 'Mn' and ord(c) != 0x0306)
        )
        return unicodedata.normalize('NFC', filtered)

    def _capitalize_question_words(self, text: str) -> str:
        for k, v in self.question_words.items():
            pattern = r'\b' + re.escape(k) + '[\u0301]?(?!\w)'
            text = re.sub(pattern, v, text, flags=re.IGNORECASE)
        return text


    def _has_suffix_by_accented(self, word: str) -> bool:
        word_nfd = unicodedata.normalize('NFD', word)
        suffixes = [(c, v, '\u0301') for c in ('б', 'п') for v in ('ы', 'и', 'у', 'ү')]
        return any(word_nfd.endswith(''.join(suffix)) for suffix in suffixes)

    def _strip_punctuation(self, word: str) -> str:
        '''используется внутри функции capitalize_last_word'''
        return re.sub(r'[^\w\u0301ёӨҮөү]+$', '', word, flags=re.UNICODE)


    def _capitalize_last_word(self, text: str) -> str:
        '''если слово в конце предложения и заканчивается на -бы, то ставим логическое ударение (выделяем капсом)'''
        text = text.replace(' ?', '?')
        words = text.strip().split()
        if not words:
            return text

        last_word_raw = words[-1]
        last_word_clean = self._strip_punctuation(last_word_raw)

        if self._has_suffix_by_accented(last_word_clean):
            words[-1] = last_word_raw.upper()
        return ' '.join(words)

    # def _delete_wrong_sym(self, text):
    #     text = text.replace('a', 'а').replace('c', 'с').replace('ѳ', 'ө').replace('ӊ', 'ң').replace('Ӊ', 'Ң')
    #     allowed = 'А-ЯЁёа-яңүөҢҮӨ́ ,?!;\.'
    #     return re.sub(f'[^{allowed}]', '', text).strip()

    def add_meta_sounds(self, text):
        text = text or ""
        if not text.strip():
            # If there's nothing to decorate, just return a random meta sound
            return random.choice(self.meta_sounds)
        sentences = sent_tokenize(text)
        sound = random.choices(self.meta_sounds)
        if len(sentences) > 1:
            return ' '.join(sentences[:1] + sound + sentences[1:])
        else:
            return ' '.join(sentences + sound)

    def add_interjection(self, text):
        text = text or ""
        if not text.strip():
            return random.choice(self.interjactions['start'] + self.meta_sounds) + ','
        sentences = sent_tokenize(text)
        if len(sentences) > 1:
            start_inter = random.choice(self.interjactions['start'])
            middle_inter = random.choice(self.interjactions['middle'])
            if len(sentences[1]) > 50 and ', ' in sentences[1]:
                sentences[1] = sentences[1].replace(', ', ', ' + middle_inter + ', ', 1)
            return ' '.join([start_inter + ','] + sentences[:1] + sentences[1:])
        else:
            start_inter = random.choice(self.interjactions['start'] + self.meta_sounds)
            middle_inter = random.choice(self.interjactions['middle'])
            if len(sentences[0]) > 50 and ', ' in sentences[0]:
                sentences[0] = sentences[0].replace(', ', ', ' + middle_inter + ', ', 1)
            return ' '.join([start_inter + ','] + sentences)

        
    def _move_acccent_word(self, word, suffix):
        if word in self.accent_exceptions:
            return word
        else:
            return self._accent_last_vowel(word[:-len(suffix) - 1]) + suffix
            
    
    def move_acccent_sent(self, text):
        result_string = []
        words = word_tokenize(text)
        for word in words:
            for suffix in self.affixes['combo'] + self.affixes['quest_suff'] + self.affixes['predic_suff']:
                # print(suffix, word)
                if self._remove_accents_but_keep_breve(word).endswith(suffix):
                    if self.accent in word[-len(suffix):]:
                        word = self._move_acccent_word(word, suffix)
            result_string.append(word)
            
        return ' '.join(result_string).replace('< ', '<').replace(' >', '>')
    

    def preprocess(self, text):
        # Coerce to string
        if text is None:
            text = ""
        elif not isinstance(text, str):
            text = str(text)

        # Clean + trim
        # text = self._delete_wrong_sym(text).strip()

        # If everything got stripped, bail early
        if not text:
            return ""

        # Use endswith instead of direct indexing
        if text.endswith('?'):
            preproc = ' '.join(self._accent_last_vowel(w) for w in text.split())
            preproc = self._capitalize_question_words(preproc)
            if preproc.islower():
                preproc = self._capitalize_last_word(preproc)
        else:
            preproc = ' '.join(self._accent_last_vowel(w) for w in text.split())

        if len(self._remove_accents_but_keep_breve(preproc)) >= 250:
            print('!!!!')
        return preproc

