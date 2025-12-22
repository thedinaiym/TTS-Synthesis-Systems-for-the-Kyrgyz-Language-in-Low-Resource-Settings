import re
from .letters import ANY_VOWEL, ANY_CONSONANT

def syllabify_ky(word: str) -> str:
    word = remove_punctuation(word.lower())
    chain = get_chain(word)
    div_indexes = []

    for i in range(len(chain) - 1, -1, -1):
        if chain[i] == 'v':
            left, right = get_left_neighbor(chain, i), get_right_neighbor(chain, i)
            if left == 'c' and right == 'c':
                div_indexes.append(i - 2)
                chain[i], chain[i + 1], chain[i - 1] = "x", "x", "x"
            elif left == 'c':
                div_indexes.append(i - 2)
                chain[i], chain[i - 1] = 'x', 'x'
            elif right == 'c':
                div_indexes.append(i - 1)
                chain[i], chain[i + 1] = 'x', 'x'
            elif left == "v":
                div_indexes.append(i - 1)
                chain[i] = "x"

    chain, div_indexes = postprocess_chain(chain, div_indexes[::-1])

    for j in div_indexes:
        chain.insert(j + 1, '-')

    res = restore_word(chain, word)
    return res

def remove_punctuation(word: str) -> str:
    return re.sub(r"[^\w\s]", "", word)

def get_chain(word: str):
    word = replace_double_vowels(word)
    res = []
    for ch in word:
        if ch in ANY_CONSONANT:
            res.append('c')
        elif ch in ANY_VOWEL:
            res.append('v')
    return res

def replace_double_vowels(word: str):
    replacements = {"оо": "о", "өө": "ө", "уу": "у", "үү": "ү", "ээ": "э", "аа": "а", "ии": "и"}
    for old, new in replacements.items():
        word = word.replace(old, new)
    return word

def get_left_neighbor(chain, i):
    return None if i == 0 else chain[i - 1]

def get_right_neighbor(chain, i):
    return None if i == len(chain) - 1 else chain[i + 1]

def restore_word(chain, word):
    res = ""
    word_counter = 0
    for i in range(len(chain)):
        if chain[i] != '-':
            if word_counter < len(word) - 1 and word[word_counter] + word[word_counter + 1] in ANY_VOWEL:
                res += word[word_counter] + word[word_counter + 1]
                word_counter += 2
            else:
                res += word[word_counter]
                word_counter += 1
        else:
            res += chain[i]

    res = list(res)
    for i in range(len(res)):
        if res[i] == '-' and i + 3 < len(res) and res[i + 1] == res[i + 2]:
            res[i] = res[i + 1]
            res[i + 1] = '-'
    res = "".join(res).replace("-й", "й-").replace("-ь", "ь-").replace("-ъ", "ъ-")
    return res

def postprocess_chain(chain, div_indexes):
    for i in range(len(chain)):
        if chain[i] == 'c':
            flag_done = False
            for j in range(len(div_indexes)):
                if i <= div_indexes[j] and not flag_done:
                    div_indexes[j] = i - 1
                    for c in range(i, len(chain)):
                        if chain[c] == 'x':
                            flag_done = True
                            break
                        chain[c] = 'x'
    if -1 in div_indexes:
        div_indexes.remove(-1)
    return chain, div_indexes[::-1]
