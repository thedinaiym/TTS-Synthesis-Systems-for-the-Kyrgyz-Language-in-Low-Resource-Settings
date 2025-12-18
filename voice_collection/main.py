import sounddevice as sd
import soundfile as sf
import numpy as np
import keyboard
import os
import json 
import time
from scipy.ndimage import gaussian_filter1d

# --- НАСТРОЙКИ ---
FS = 44100  # Частота Thronmax
SAVE_DIR = "./dataset/wavs"
JSON_PATH = "./dataset/metadata.json"
TEXTS_FILE = "./text_preparation/texts.txt" # Создай этот файл со списком предложений

if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

def preprocess_audio(data, fs):
    """Фильтры: Нормализация и удаление тишины"""
    # 1. Удаление постоянной составляющей (DC Offset)
    data = data - np.mean(data)
    
    # 2. Нормализация (делаем звук громким, но без пиков)
    max_val = np.max(np.abs(data))
    if max_val > 0:
        data = data / max_val * 0.9  # Оставляем запас 10% до пика
    
    # 3. Базовая обрезка тишины (Trimming)
    # Находим индекс, где звук становится громче 2% от максимума
    threshold = 0.02
    indices = np.where(np.abs(data) > threshold)[0]
    if len(indices) > 0:
        start_idx = max(0, indices[0] - int(fs * 0.1)) # + 100мс запаса
        end_idx = min(len(data), indices[-1] + int(fs * 0.1))
        data = data[start_idx:end_idx]
    
    return data

def save_json(data):
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# Загрузка текстов
if os.path.exists(TEXTS_FILE):
    with open(TEXTS_FILE, "r", encoding="utf-8") as f:
        texts = [line.strip() for line in f if line.strip()]
else:
    texts = ["Текст эмес, файл табылган жок. texts.txt түзүңүз."]

dataset_metadata = []
i = 0

print("-" * 50)
print("TTS DATASET RECORDER (WINDOWS/THRONMAX)")
print("Управление:")
print("[Space] - Зажать для записи")
print("[Enter] - Подтвердить и дальше")
print("[R]     - Перезаписать текущее")
print("[Esc]   - Выход")
print("-" * 50)

while i < len(texts):
    text = texts[i]
    filename = f"kyr_{i:04d}.wav"
    filepath = os.path.join(SAVE_DIR, filename)
    
    print(f"\n>>> ПРЕДЛОЖЕНИЕ {i+1}/{len(texts)}:")
    print(f"\033[1;32m{text}\033[0m") # Подсветка текста зеленым
    
    # Ожидание зажатия пробела
    keyboard.wait('space')
    
    print("● Запись пошла... (отпусти Space, чтобы закончить)", end="\r")
    start_time = time.time()
    # Записываем с запасом в 30 секунд
    recording = sd.rec(int(30 * FS), samplerate=FS, channels=1, dtype='float32')
    
    while keyboard.is_pressed('space'):
        time.sleep(0.1)
    
    sd.stop()
    duration = time.time() - start_time
    print(f"Записано {duration:.2f} сек. Обработка...          ")
    
    # Обрезаем массив по реальному времени
    audio_data = recording[:int(duration * FS)]
    
    # Применяем фильтры
    processed_audio = preprocess_audio(audio_data, FS)
    
    # Прослушивание (опционально можно добавить)
    print("Нажми [Enter] чтобы сохранить, [R] чтобы переснять, [P] чтобы прослушать.")
    
    while True:
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN:
            if event.name == 'enter':
                sf.write(filepath, processed_audio, FS)
                dataset_metadata.append({
                    "audio_filepath": filepath,
                    "text": text,
                    "duration": len(processed_audio)/FS
                })
                save_json(dataset_metadata)
                print(f"✔ Сохранено в {filename}")
                i += 1
                break
            elif event.name == 'r':
                print("♻ Перезапись...")
                break
            elif event.name == 'p':
                sd.play(processed_audio, FS)
            elif event.name == 'esc':
                print("Выход из программы.")
                exit()

print("\n--- ГОТОВО! ---")
print(f"Собрано {len(dataset_metadata)} фраз.")