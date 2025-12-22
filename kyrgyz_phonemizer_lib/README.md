# custom-ky-phonemizer

Библиотека для:
- очистки/нормализации кыргызского текста
- разворачивания чисел (12 -> "он эки")
- разворачивания распространённых символов (% -> "процент")
- разворачивания сокращений (СССР -> "эсэсэсэр")
- постановки ударения (ˈ) по правилам
- фонемизации в IPA (broad transcription)

## Установка (из папки проекта)
```bash
pip install -e .
# если нужен детектор русских слов через pymorphy2
pip install -e ".[russian]"
```

## Быстрый старт
```python
from custom_ky_phonemizer.pipeline import phonemize_text

print(phonemize_text("Мен бүгүн тоого чыгышым керек. 12%"))
# men bygˈyn to:ʁo tʃɯʁɯˈʃɯm keˈrek. on eˈki процент
```

## CLI
```bash
ky-phonemize -i input.txt -o output_phonemes.txt --keep-punct --stress
```
