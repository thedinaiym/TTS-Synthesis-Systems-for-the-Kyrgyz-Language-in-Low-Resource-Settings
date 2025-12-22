from __future__ import annotations
from .letters import NUMBERS

ENDINGS = {
    'нөл': 'үнчү',
    'бир': 'инчи',
    'эки': 'нчи',
    'үч': 'үнчү',
    'төрт': 'үнчү',
    'беш': 'инчи',
    'алты': 'нчы',
    'жети': 'нчи',
    'сегиз': 'инчи',
    'тогуз': 'унчу',
    'он': 'унчу',
    'жыйырма': 'нчы',
    'отуз': 'унчу',
    'кырк': 'ынчы',
    'элүү': 'нчү',
    'алтымыш': 'ынчы',
    'жетимиш': 'инчи',
    'сексен': 'инчи',
    'токсон': 'унчу',
    'жүз': 'үнчү',
    'миң': 'инчи',
    'миллион': 'унчу',
    'миллиард': 'ынчы',
}

TRANSCRIPTIONS = {
    '1': 'бир',
    '2': 'эки',
    '3': 'үч',
    '4': 'төрт',
    '5': 'беш',
    '6': 'алты',
    '7': 'жети',
    '8': 'сегиз',
    '9': 'тогуз',
    '10': 'он',
    '20': 'жыйырма',
    '30': 'отуз',
    '40': 'кырк',
    '50': 'элүү',
    '60': 'алтымыш',
    '70': 'жетимиш',
    '80': 'сексен',
    '90': 'токсон',
    '100': 'жүз',
    '1000': 'миң',
    '1000000': 'миллион',
    '1000000000': 'миллиард',
}

def convert_numbers_to_text(text: str) -> str:
    """Разворачивает целые числа и простые порядковые формы:
    - "192" -> "жүз токсон эки"
    - "1-" -> "биринчи" (через суффиксы ENDINGS)
    Важно: десятичные дроби (12.5) здесь не поддержаны (можно добавить позже).
    """
    text_list = list(text)
    nums = get_nums(text_list)
    for key, value in nums.items():
        num = text_list[key[0]: key[1]]
        num = add_zeros(num)
        num = base_replacement(num)
        num = join_text(num)
        text_list[key[0]] = num
        for i in range(key[0] + 1, key[1]):
            text_list[i] = "" if text_list[i] != "-" else " "
    return "".join(text_list)

def get_nums(text_list: list[str]) -> dict[tuple[int,int], str]:
    res = {}
    flag, start, end, num = False, 0, 0, ''
    for i, letter in enumerate(text_list):
        if letter in NUMBERS and flag == False:
            start = i
            flag = True
            num += letter
        elif letter not in NUMBERS and flag == True:
            if letter == "-":
                num += letter
                end = i + 1
            else:
                end = i
            res[(start, end)] = num
            flag, start, end, num = False, 0, 0, ''
        elif flag == True and letter in NUMBERS:
            num += letter
    if flag and num:
        res[(start, len(text_list))] = num
    return res

def add_zeros(num: list[str]) -> list[list[str]]:
    num_len = len(num)
    is_defis = 1 if num[-1] == '-' else 0

    while (num_len - is_defis) % 3 != 0:
        num.insert(0, "0")
        num_len = len(num)

    for i, number in enumerate(num):
        if number == "-":
            break
        correct_position = (num_len - i - is_defis) - (3 * ((num_len - i - is_defis) // 3))
        if correct_position % 3 == 0:
            num[i] = number + "00" if number != "0" else "0"
        elif correct_position % 2 == 0:
            num[i] = number + "0" if number != "0" else "0"

    res = []
    for i in range(0, len(num), 3):
        if num[i] == '-':
            res.append(['-'])
            break
        res.append(num[i: i + 3])
    return res

def base_replacement(num: list[list[str]]) -> list[list[str]]:
    res = []
    is_defis = 0
    for group in num:
        if len(group) == 1:
            res.append(group)
            is_defis = 1
            continue
        temp = []
        # сотни
        if group[0] == '0':
            temp.append('')
        elif group[0] == '100':
            temp.append(TRANSCRIPTIONS['100'])
        else:
            temp.append(TRANSCRIPTIONS[group[0][0]] + " " + TRANSCRIPTIONS['100'])

        # десятки
        if group[1] == '0':
            temp.append('')
        else:
            temp.append(TRANSCRIPTIONS[group[1]])

        # единицы
        if group[2] == '0':
            temp.append('')
        else:
            temp.append(TRANSCRIPTIONS[group[2]])

        res.append(temp)

    if len(res) - is_defis == 1 and "".join(res[-1 - is_defis]) == "":
        if is_defis:
            return [['', '', 'нөл'], ['-']]
        return [['', '', 'нөл']]
    return res

def join_text(num: list[list[str]]) -> str:
    res = ''
    addings_len = len(num) if len(num[-1]) == 3 else len(num) - 1
    addings = ["", "миң", "миллион", "миллиард"]
    addings = addings[:addings_len][::-1]
    adding_counter = 0

    for group in num:
        if group == ["-"]:
            # порядковое: "1-" => "биринчи"
            last = res.split()[-1] if res.split() else "нөл"
            res = res.strip() + ENDINGS.get(last, "")
            continue

        group_text = " ".join(group).strip()
        if group_text != "":
            group_text += " " + addings[adding_counter]
            res += group_text + " "
        adding_counter += 1

    return res.strip()
