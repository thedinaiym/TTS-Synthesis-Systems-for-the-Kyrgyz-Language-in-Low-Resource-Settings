from custom_ky_phonemizer.pipeline import phonemize_text

text = "Ал Жапарбековту 12 балта менен кубалап кетти! 15% OK"
print(phonemize_text(text, keep_punct=True, with_stress=True, remove_ascii_symbols=True))
