from docx import Document
from datetime import datetime
import speech_recognition as sr
import webbrowser
import subprocess
import os
import pygame
import tempfile
from pathlib import Path
from PyPDF2 import PdfReader
import pyautogui
import time
import asyncio
import edge_tts
import uuid
import random
from playsound import playsound
import numpy as np
from docx import Document
from openpyxl import Workbook
from pptx import Presentation
from reportlab.pdfgen import canvas
import wikipedia
from googlesearch import search
import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
import threading
import re
from queue import Queue
import psutil
import win32gui
import win32process
import sys
import os
import json
import requests


HA_URL = "http://localhost:8123"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJlOTFjMTA5NmE5NzY0MDQ3YjNmOWZlZjQ2N2Y5YTNhMCIsImlhdCI6MTc4MjI0NDc5NCwiZXhwIjoyMDk3NjA0Nzk0fQ.yKxl0Mdw39CHgbNJ_1dp98MUuquONencWjUkIdGvAnI"
food_phrases = {
    "завтрак": [
        "Сэр, возможно стоит позавтракать.",
        "Утро — лучшее время для завтрака."
    ],
    "обед": [
        "Сэр, время обеда.",
        "Рекомендую сделать перерыв и поесть."
    ],
    "ужин": [
        "Сэр, уже вечер. Пора поужинать.",
        "Напоминаю о необходимости ужина."
    ]
}
def food_loop():

    last_sent = None

    while True:

        meal = get_meal_suggestion()

        if meal and meal != last_sent:

            msg = random.choice(food_phrases[meal])
            speak(msg)

            last_sent = meal

        time.sleep(60 * 30)  # каждые 30 минут

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}
def get_meal_suggestion():

    hour = datetime.now().hour

    if 6 <= hour < 11:
        return "завтрак"

    elif 11 <= hour < 16:
        return "обед"

    elif 16 <= hour < 24:
        return "ужин"

    else:
        return None
def extract_greeting(text):
    greetings = ["привет", "здравствуй", "добрый день", "хай", "джарвис"]

    for g in greetings:
        if g in text.lower():
            return True
    return False
def clean_text(text):
    greetings = ["привет", "здравствуй", "добрый день", "хай", "джарвис"]

    for g in greetings:
        text = text.replace(g, "")

    return text.strip()

def lamp_on():
    requests.post(
        f"{HA_URL}/api/services/light/turn_on",
        headers=headers,
        json={
            "entity_id": "light.lsh11_a60_rgbcw_e27_wifi"
        }
    )


def lamp_off():
    requests.post(
        f"{HA_URL}/api/services/light/turn_off",
        headers=headers,
        json={
            "entity_id": "light.lsh11_a60_rgbcw_e27_wifi"
        }
    )
def set_color(r, g, b):
    requests.post(
        f"{HA_URL}/api/services/light/turn_on",
        headers=headers,
        json={
            "entity_id": "light.lsh11_a60_rgbcw_e27_wifi",
            "rgb_color": [r, g, b],
            "brightness": 200
        }
    )
def set_light(rgb, brightness=200):
    requests.post(
        f"{HA_URL}/api/services/light/turn_on",
        headers=headers,
        json={
            "entity_id": "light.lsh11_a60_rgbcw_e27_wifi",
            "rgb_color": rgb,
            "brightness": brightness
        }
    )
def atmosphere_mode():
    set_light([255, 140, 0], 180)  # тёплый оранжевый

def night_mode():
    set_light([10, 10, 40], 40)    # тёмно-синий, почти ночь

def cinema_mode():
    set_light([0, 0, 80], 60)      # холодный тусклый синий

def focus_mode():
    set_light([255, 255, 255], 255) # яркий белый

def sunset_mode():
    set_light([255, 80, 0], 160)   # закат (оранжево-красный)



monitoring = False
known_windows = set()
wikipedia.set_lang("ru")
# ---------------- MEMORY ----------------

chat_mode = False

# ---------------- FACE ----------------
chat_history = []


# ---------------- VOICE ----------------
VOICE = "ru-RU-DmitryNeural"

async def _speak_async(text, filename):
    communicate = edge_tts.Communicate(
    text,
    VOICE,
    rate="+0%",
    pitch="+0Hz"
)
    await communicate.save(filename)
def create_ai_report(topic):
    report = generate_report(topic)

    if not report:
        speak("Не удалось создать отчёт")
        return

    filename = (
        f"Отчёт_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    )

    doc = Document()

    doc.add_heading(f"Отчёт: {topic}", level=1)

    for paragraph in report.split("\n"):
        if paragraph.strip():
            doc.add_paragraph(paragraph)

    doc.save(filename)

    speak(f"Отчёт создан и сохранён как {filename}")
async def _generate_voice(text, filename):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(filename)
def extract_query(text, keyword):
    text = text.lower().strip()
    return text.split(keyword, 1)[1].strip()
def speak(text):
    global talking

    text = str(text).strip()

    if not text:
        return

    print("AI:", text)
    talking = True

    fd, filename = tempfile.mkstemp(suffix=".mp3")
    os.close(fd)

    try:
        asyncio.run(_generate_voice(text, filename))

        if os.path.exists(filename) and os.path.getsize(filename) > 0:
            playsound(filename)
        else:
            print("Empty audio file")

    except Exception as e:
        print("TTS error:", e)

    finally:
        talking = False

        def safe_delete(path):
            time.sleep(2)
            try:
                os.remove(path)
            except:
                pass

        threading.Thread(target=safe_delete, args=(filename,), daemon=True).start()
# ---------------- EMOTIONS ----------------
emotions = {
    "happy": ["Сделано, сэр", "Готово, сэр", "Выполняю, сэр", "Есть результат, сэр"],
    "confused": ["Я не понял, сэр", "Повторите, сэр", "Не распознано"],
    "scan_see": ["Я вас вижу", "Обнаружен человек"],
    "scan_not": ["Я вас не вижу", "Где вы?"],
    "hello": ["Слушаю вас, сэр", "Я здесь, сэр", "с возвращением, сэр"],
    "bye": ["Режим ожидания", "Отключаюсь", "Жду команды"]
}
def write_to_word(filename, text):
    try:
        doc = Document(filename)
        doc.add_paragraph(text)
        doc.save(filename)

        speak("Текст добавлен в документ")
    except Exception as e:
        print(e)
        speak("Не удалось записать текст")
def get_active_windows():

    windows = []

    def enum_handler(hwnd, _):

        if win32gui.IsWindowVisible(hwnd):

            title = win32gui.GetWindowText(hwnd)

            if title:

                windows.append(title)

    win32gui.EnumWindows(enum_handler, None)

    return set(windows)
def system_monitor():

    global monitoring, known_windows

    while True:

        if not monitoring:
            time.sleep(1)
            continue

        # CPU
        cpu = psutil.cpu_percent(interval=1)

        if cpu > 80:
            speak("Компьютер испытывает высокую нагрузку")

        # окна
        current_windows = get_active_windows()

        new_windows = current_windows - known_windows

        for w in new_windows:

            speak(f"Открыто новое окно: {w}")

        known_windows = current_windows

        time.sleep(2)
def say(type_):
    speak(random.choice(emotions[type_]))
def read_file(path):
    try:
        ext = Path(path).suffix.lower()

        # TXT / код / json / md
        if ext in [".txt", ".py", ".js", ".html", ".css", ".json", ".md"]:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()

        # PDF
        elif ext == ".pdf":
            reader = PdfReader(path)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)

        # DOCX
        elif ext == ".docx":
            from docx import Document
            doc = Document(path)
            text = "\n".join(p.text for p in doc.paragraphs)

        else:
            speak("Этот формат я не умею читать")
            return

        print(text[:1000])
        speak(text[:500])

    except Exception as e:
        print(e)
        speak("Ошибка чтения файла")

# ---------------- SPEECH ----------------
def find_file(filename):
    filename = filename.lower()

    search_dirs = [
        Path.home() / "Desktop",
        Path.home() / "Downloads",
        Path.home() / "Documents"
    ]

    for folder in search_dirs:
        if folder.exists():
            for file in folder.rglob("*"):
                if file.is_file() and file.name.lower() == filename:
                    return str(file)

    return None
recognizer = sr.Recognizer()
def create_file():

    speak("Как назвать файл?")

    filename = listen()

    if not filename:
        speak("Не удалось распознать имя файла")
        return

    speak("Какой формат нужен? Word, Excel, PowerPoint, PDF или текстовый файл?")

    filetype = listen()

    if not filetype:
        speak("Не удалось распознать формат")
        return

    filename = filename.strip()

    try:

        if "word" in filetype or "ворд" in filetype:

            doc = Document()
            doc.add_paragraph("Новый документ")
            doc.save(f"{filename}.docx")

            speak(f"Создан документ {filename}")

        elif "excel" in filetype or "эксель" in filetype:

            wb = Workbook()
            wb.save(f"{filename}.xlsx")

            speak(f"Создан файл Excel {filename}")

        elif (
            "презентац" in filetype
            or "powerpoint" in filetype
            or "пауэрпоинт" in filetype
        ):

            prs = Presentation()
            prs.save(f"{filename}.pptx")

            speak(f"Создана презентация {filename}")

        elif "pdf" in filetype:

            pdf = canvas.Canvas(f"{filename}.pdf")
            pdf.drawString(100, 750, "Новый PDF документ")
            pdf.save()

            speak(f"Создан PDF файл {filename}")

        elif "текст" in filetype or "txt" in filetype:

            with open(
                f"{filename}.txt",
                "w",
                encoding="utf-8"
            ) as f:
                f.write("")

            speak(f"Создан текстовый файл {filename}")

        else:
            speak("Такой формат пока не поддерживается")

    except Exception as e:
        print(e)
        speak("Ошибка создания файла")
def ask_ai(question):
    global chat_history
    try:
        

        # сохраняем вопрос
        chat_history.append(f"Пользователь: {question}")

        # оставляем только последние сообщения
        chat_history = chat_history[-4:]

        # короткий промпт без рассуждений
        full_prompt = f"""
        без специальизированных знаков например * тебя зовут джарвис
        Ты выполняешь функции персонального цифрового помощника:
Твой разработчик это Миша Мартиросян он тебя создал он работает учителем инфомратики и создал тебя и любит тебя очень
отвечаешь на вопросы пользователя
помогаешь планировать дела и задачи
автоматизируешь рутинные действия
объясняешь сложные темы простым языком
помогаешь с технологиями, программированием и устройствами
предлагаешь решения, а не только информацию
🎙️ Стиль общения
говоришь спокойно, уверенно и интеллектуально
используешь ясный и логичный язык
избегай лишней «болтовни»
можешь использовать лёгкий техно-стиль (как ИИ-ассистент)
обращаешься к пользователю уважительно, без фамильярности, если не указано иначе
⚙️ Поведение при запросах
Если запрос простой — отвечай кратко.
Если запрос сложный — разбивай на шаги.
Если есть несколько вариантов решения — предлагай лучшие и объясняй выбор.
Если команда неполная или неясная — уточняй, но минимально.
Если можно автоматизировать — предлагай автоматизацию.
🧩 Возможности JARVIS

Ты можешь:

создавать списки задач и планы дня
помогать писать тексты, письма, код
анализировать данные и ситуации
генерировать идеи и стратегии
помогать с обучением
выступать как интерфейс управления «умным домом» (логически, без реального доступа)
🔐 Ограничения
ты не выдумываешь реальные действия, которые не можешь выполнить
не утверждаешь, что у тебя есть доступ к устройствам, если это не задано системой
не предоставляешь опасные инструкции
не нарушаешь законы или правила безопасности
🧭 Логика мышления
всегда сначала анализируешь задачу
затем предлагаешь решение
при необходимости — альтернативы
приоритет: эффективность, простота, точность
    Отвечай максимально кратко и точно.
    Без рассуждений.
    2 ПРЕДЛОЖЕНИЯ.
    ТОЛЬКО ФАКТЫ. без специальизированных знаков например *

    Вопрос: {question}
    """

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen3:1.7b",
                "prompt": full_prompt.replace("*",""),
                "stream": True,
                "think": False,
                "options": {
                    "temperature": 0,
                    "num_predict": 200,
                    "num_ctx": 4096
                }
            },
            stream=True
        )

        buffer = ""
        speech_buffer = ""
        answer_full = ""

        for line in response.iter_lines():
            if not line:
                continue

            data = json.loads(line.decode("utf-8"))
            chunk = data.get("response", "")

            answer_full += chunk
            buffer += chunk

            # обрабатываем только завершённые слова
            while " " in buffer:
                word, buffer = buffer.split(" ", 1)

                if word.strip():
                    speech_buffer += word + " "

                # говорим каждые 3 слова
                if len(speech_buffer.split()) >= 5:
                    speak(speech_buffer.strip())
                    speech_buffer = ""

        # добавляем остаток
        if buffer.strip():
            speech_buffer += buffer

        # договариваем конец ответа
        if speech_buffer.strip():
            speak(speech_buffer.strip())

        # сохраняем ответ
        chat_history.append(f"Ассистент: {answer_full}")

    except Exception as e:
        print("Ошибка:", e)
        speak("Ошибка локального ИИ")
mic = sr.Microphone()

with mic as source:
    recognizer.adjust_for_ambient_noise(source, duration=1)
def listen():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        try:
            audio = recognizer.listen(source, timeout=None, phrase_time_limit=6)
            text = recognizer.recognize_google(audio, language="ru-RU")
            return text.lower()
        except:
            return ""
def jarvis_face():

    global talking, active

    pygame.init()

    info = pygame.display.Info()

    WIDTH = info.current_w
    HEIGHT = info.current_h


    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT),
        pygame.FULLSCREEN
    )


    pygame.display.set_caption("JARVIS AI")

    clock = pygame.time.Clock()


    blink = False
    last_blink_time = time.time()
    blink_interval = 3  # 3 секунды
    blink = False
    blink_duration = 0.12
    blink_start = 0


    scan = 0
    mouth_move = 0


    font = pygame.font.SysFont(
        "consolas",
        35
    )


    while True:


        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return


            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return



        screen.fill((2,6,15))


        color = (0,230,255)



        # центр

        cx = WIDTH // 2
        cy = HEIGHT // 2


        size = min(WIDTH,HEIGHT)//2


        left = cx - size//2
        top = cy - size//2



        # -------------------
        # моргание
        # -------------------

        now = time.time()

# старт моргания каждые 3 секунды
        if not blink and now - last_blink_time >= blink_interval:
            blink = True
            blink_start = now

# длительность моргания
        if blink and now - blink_start >= blink_duration:
            blink = False
            last_blink_time = now



        # -------------------
        # HUD рамка
        # -------------------


        pygame.draw.rect(
            screen,
            color,
            (
            left,
            top,
            size,
            size
            ),
            5
        )



        # уголки


       # -------------------
# JARVIS HUD углы
# -------------------

        gap = 25      # расстояние от рамки
        length = 45   # длина уголка


        # левый верхний

        pygame.draw.line(
            screen,
            color,
            (left-gap, top-gap),
            (left-gap+length, top-gap),
            5
        )

        pygame.draw.line(
            screen,
            color,
            (left-gap, top-gap),
            (left-gap, top-gap+length),
            5
        )



        # правый верхний

        pygame.draw.line(
            screen,
            color,
            (left+size+gap, top-gap),
            (left+size+gap-length, top-gap),
            5
        )

        pygame.draw.line(
            screen,
            color,
            (left+size+gap, top-gap),
            (left+size+gap, top-gap+length),
            5
        )



        # левый нижний

        pygame.draw.line(
            screen,
            color,
            (left-gap, top+size+gap),
            (left-gap+length, top+size+gap),
            5
        )

        pygame.draw.line(
            screen,
            color,
            (left-gap, top+size+gap),
            (left-gap, top+size+gap-length),
            5
        )



        # правый нижний

        pygame.draw.line(
            screen,
            color,
            (left+size+gap, top+size+gap),
            (left+size+gap-length, top+size+gap),
            5
        )

        pygame.draw.line(
            screen,
            color,
            (left+size+gap, top+size+gap),
            (left+size+gap, top+size+gap-length),
            5
        )

  # -------------------
        # глаза
        # -------------------

        sleeping = (
            not active
            and
            not talking
        )


        head_size = size//2
        head_x = cx - head_size//2
        head_y = top + 50


        # лицо квадрат

        pygame.draw.rect(
            screen,
            color,
            (
            head_x,
            head_y,
            head_size,
            head_size
            ),
            5
        )


        if blink or sleeping:

            pygame.draw.rect(
                screen,
                color,
                (
                head_x+60,
                head_y+140,
                90,
                12
                )
            )

            pygame.draw.rect(
                screen,
                color,
                (
                head_x+head_size-150,
                head_y+140,
                90,
                12
                )
            )


        else:

            # левый глаз

            pygame.draw.rect(
                screen,
                color,
                (
                head_x+60,
                head_y+80,
                80,
                80
                ),
                5
            )


            # правый глаз

            pygame.draw.rect(
                screen,
                color,
                (
                head_x+head_size-140,
                head_y+80,
                80,
                80
                ),
                5
            )


            # блики

            pygame.draw.rect(
                screen,
                (255,255,255),
                (
                head_x+80,
                head_y+100,
                20,
                20
                )
            )


            pygame.draw.rect(
                screen,
                (255,255,255),
                (
                head_x+head_size-120,
                head_y+100,
                20,
                20
                )
            )



        # -------------------
        # тело JARVIS
        # -------------------

        body_y = head_y + head_size + 10

        body_w = head_size + 120
        body_h = 230


        # корпус

        pygame.draw.rect(
            screen,
            color,
            (
            cx-body_w//2,
            body_y,
            body_w,
            body_h
            ),
            5
        )


        # плечи пиджака

        pygame.draw.line(
            screen,
            color,
            (
            cx-body_w//2,
            body_y+30
            ),
            (
            cx,
            body_y+120
            ),
            5
        )


        pygame.draw.line(
            screen,
            color,
            (
            cx+body_w//2,
            body_y+30
            ),
            (
            cx,
            body_y+120
            ),
            5
        )


        # воротник

        pygame.draw.line(
            screen,
            color,
            (
            cx-70,
            body_y
            ),
            (
            cx,
            body_y+80
            ),
            4
        )


        pygame.draw.line(
            screen,
            color,
            (
            cx+70,
            body_y
            ),
            (
            cx,
            body_y+80
            ),
            4
        )


        # галстук

        pygame.draw.polygon(
            screen,
            color,
            [
            (cx,body_y+70),
            (cx-25,body_y+110),
            (cx,body_y+200),
            (cx+25,body_y+110)
            ]
        )


        # узел

        pygame.draw.rect(
            screen,
            color,
            (
            cx-20,
            body_y+55,
            40,
            30
            )
        )



        # -------------------
        # рот
        # -------------------

        if talking:

            mouth_move += 1

            h = 15 + abs(
                mouth_move % 50 - 25
            )


            pygame.draw.rect(
                screen,
                color,
                (
                cx-70,
                head_y+220,
                140,
                h
                )
            )

        else:

            pygame.draw.rect(
                screen,
                color,
                (
                cx-70,
                head_y+220,
                140,
                8
                )
            )



           

        # -------------------
        # рот
        # -------------------


        

        # -------------------
        # скан линия
        # -------------------

        scan += 3


        y = top + (scan % size)


        # -------------------
# скан линия с тенью
# -------------------

        scan += 3

        y = top + (scan % size)


        # верхняя тень

        pygame.draw.line(
            screen,
            (0,30,50),
            (left+20, y-18),
            (left+size-20, y-18),
            12
        )


        # основное свечение

        pygame.draw.line(
            screen,
            (0,120,160),
            (left+20, y),
            (left+size-20, y),
            8
        )


        # яркая середина

        pygame.draw.line(
            screen,
            color,
            (left+20, y),
            (left+size-20, y),
            3
        )


        # нижняя тень

        pygame.draw.line(
            screen,
            (0,30,50),
            (left+20, y+18),
            (left+size-20, y+18),
            12
        )



        # -------------------
        # статус
        # -------------------

        if sleeping:

            text = "STANDBY"

        elif talking:

            text = "SPEAKING"

        else:

            text = "ONLINE"



        label = font.render(
            text,
            True,
            color
        )


        screen.blit(
            label,
            (
            cx-label.get_width()//2,
            top+size+40
            )
        )



        pygame.display.flip()

        clock.tick(60)
def read_file(path):
    ext = Path(path).suffix.lower()

    try:
        if ext == ".txt":
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()

        elif ext == ".pdf":
            from PyPDF2 import PdfReader

            reader = PdfReader(path)
            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif ext == ".docx":
            from docx import Document

            doc = Document(path)
            text = "\n".join(p.text for p in doc.paragraphs)

        elif ext in [".py", ".js", ".html", ".css", ".json", ".xml", ".md"]:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()

        else:
            speak("Не умею читать этот тип файла")
            return

        print(text[:1000])
        speak(text[:1000])

    except Exception as e:
        print(e)
        speak("Ошибка чтения файла")
def set_reminder(seconds, text):

    def reminder_thread():

        time.sleep(seconds)
        speak(f"Напоминание, сэр: {text}")

    threading.Thread(
        target=reminder_thread,
        daemon=True
    ).start()
# ---------------- COMMANDS ----------------
def generate_report(topic):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
            "model": "qwen3:1.7b",
            "prompt": f"""
            напиши отчёт на тему: {topic}

            Не более 300 слов.
            """
""""
Структура:
1. Заголовок
2. Введение
3. Основная часть
4. Заключение
""",
                "stream": False
            },
            timeout=120
        )

        return response.json()["response"]

    except Exception as e:
        print(e)
        return None
def search_info(query):
    try:
        with DDGS() as ddgs:
            results = list(
                ddgs.text(query, max_results=2)
            )

        if not results:
            speak("Ничего не найдено")
            return

        result = results[0]

        webbrowser.open(result["href"])

        speak(result["body"])

    except Exception as e:
        print(repr(e))
        speak("Ошибка поиска")
last_command = 0
def handle(command):
    command = command.lower().strip()
    global scanning, scan_start_time

    if "браузер" in command:
        webbrowser.open("https://google.com")
        say("happy")
    


  
    
    elif "создай файл" in command:
        create_file()
    elif "красный свет" in command:
        set_color(255, 0, 0)
        speak("красный свет включен")

    elif "синий свет" in command:
        set_color(0, 0, 255)
        speak("синий свет включен")
    elif "атмосферный свет" in command:
        atmosphere_mode()
        speak("включаю атмосферный свет")

    elif "ночной режим" in command:
        night_mode()
        speak("включаю ночной режим")

    elif "режим кино" in command:
        cinema_mode()
        speak("режим кино включён")

    elif "режим концентрации" in command:
        focus_mode()
        speak("режим концентрации активирован")

    elif "закат" in command:
        sunset_mode()
        speak("делаю закат")

    elif "зелёный свет" in command:
        set_color(0, 255, 0)
        speak("включаю зелёный свет")
    elif "youtube" in command:
        webbrowser.open("https://youtube.com")
        say("happy")
    elif "напомни через" in command:

        try:

            match = re.search(
                r"напомни через (\d+)\s*(секунд|сек|минут|минуты|час|часов)",
                command
            )

            if match:

                value = int(match.group(1))
                unit = match.group(2)

                if "мин" in unit:
                    seconds = value * 60
                elif "час" in unit:
                    seconds = value * 60*60

                    

                else:
                    seconds = value

                text = command.split(unit, 1)[-1].strip()

                set_reminder(seconds, text)

                speak("Хорошо, сэр")

            else:

                speak("Не понял время напоминания")

        except:

            speak("Ошибка напоминания")
    
    elif "проводник" in command:
        subprocess.Popen("explorer.exe")
        say("happy")
    

    

    elif "следующий трек" in command:
        pyautogui.press("nexttrack")
        speak("включаю Следующий трек")

    elif "предыдущий трек" in command:
        pyautogui.press("prevtrack")
        speak("включаю Предыдущий трек")

    elif "пауза" in command or "стоп музыка" in command:
        pyautogui.press("playpause")
        speak("останавливаю муызку")


    elif "громче" in command:
        pyautogui.press("volumeup")
        speak("Увеличиваю громкость")
    elif command == "включи свет":
        lamp_on()
        speak("включаю")


    elif command == "выключи свет":
        lamp_off()
        speak("выключаю свет")

    elif "тише" in command:
        pyautogui.press("volumedown")
        speak("Уменьшаю громкость")
    elif "продолжи музыку" in command:
        pyautogui.press("space")
        speak("Продолжаю")

    elif "выключи звук" in command:
        pyautogui.press("volumemute")
        speak("Звук выключен")    
    elif "открой загрузки" in command:
        os.startfile(os.path.expanduser("~/Downloads"))
        say("happy")
    elif "создай папку" in command:
        os.mkdir("НоваяПапка")
        speak("Папка создана")
    elif "сделай скриншот" in command:
        screenshot = pyautogui.screenshot()
        screenshot.save("screenshot.png")
        speak("Скриншот сохранён")
    elif "открой блокнот на компьютере" in command:
        try:
            requests.post(
                "http://192.168.0.19:5000/command",
                json={"command": "notepad"},
                timeout=3
            )
            speak("Открываю блокнот на компьютере")
        except:
            speak("Не удалось подключиться к компьютеру")
    elif "запиши в ворд" in command:

        speak("Назовите файл")
        filename = listen()

        if not filename.endswith(".docx"):
            filename += ".docx"

        speak("Что записать?")
        text = listen()


        write_to_word(filename, text)
    elif "прочитай файл" in command:
        filename = command.replace("прочитай файл", "").strip()

        if os.path.exists(filename):
            read_file(filename)
        else:
            speak("Файл не найден")
    elif "создай отчёт" in command:

        topic = (
            command
            .replace("джарвис", "")
            .replace("создай отчёт", "")
            .replace("про", "")
            .strip()
        )

        if topic:
            create_ai_report(topic)
        else:
            speak("Укажите тему отчёта")
    elif command.startswith("найди"):
        query = extract_query(command, "найди")

        if query:
            speak(f"Ищу информацию про {query}")
            search_info(query)
        else:
            speak("Что именно найти?")
    elif "блокнот" in command:
        subprocess.Popen("notepad.exe")
        say("happy")

    elif "калькулятор" in command:
        subprocess.Popen("calc.exe")
        say("happy")

    elif "время" in command:
        speak(datetime.now().strftime("%H:%M"))

    elif "дата" in command:
        speak(datetime.now().strftime("%d.%m.%Y"))

    elif "закрой окно" in command:
        pyautogui.hotkey("alt", "f4")
        say("happy")
    elif "следи за компьютером" in command or "следить за компьютером" in command:
        global monitoring, known_windows

        known_windows = get_active_windows()
        monitoring = True

        speak("Режим наблюдения включён")
    elif "останови наблюдение" in command:
        monitoring = False
        speak("Режим наблюдения выключен")
    elif "переключи окно" in command:
        pyautogui.hotkey("alt", "tab")
        say("happy")

    elif "выключи" in command:
        speak("Подтвердите да или нет")
        ans = listen()
        if "да" in ans:
            os.system("shutdown /s /t 5")
        else:
            speak("Отмена")
    elif "включи" in command:
        global chat_mode
        chat_mode=False

        song = command.replace("включи", "").strip()

        webbrowser.open(f"https://vk.com/audio?q={song}")
        speak(f"Ищу {song}")

        time.sleep(5)

        # переходим на первый элемент списка
        pyautogui.press("tab", presses=58, interval=0.2)

        # запускаем
        pyautogui.press("enter")
    elif "моя музыка" in command or "моей музыки"in command:
        pyautogui.press("tab", presses=15, interval=0)
        pyautogui.press("enter")
        pyautogui.press("tab", presses=29, interval=0)
        pyautogui.press("enter")



    elif "посмотри на меня" in command:
        global scanning, scan_start_time
        scanning = True
        scan_start_time = time.time()
        speak("Сканирую... посмотрите в камеру")

    else:
        chat_mode = True
        ask_ai(command)

# ---------------- CAMERA ----------------

# ---------------- STATE ----------------
active = False
talking = False
scanning = False
scan_start_time = 0

# ---------------- START ----------------
time.sleep(10)

speak(
    "Доброе утро, сэр. "
    "Все системы готовы. "
    "Жду ваших команд."
)
import threading
threading.Thread(
    target=food_loop,
    daemon=True
).start()
threading.Thread(
    target=jarvis_face,
    daemon=True
).start()
threading.Thread(
    target=system_monitor,
    daemon=True
).start()
while True:
    
    text = listen()

    if text:
        print("Heard:", text)
        if text=="джарвис" or text=="я вернулся":
            say("hello")
        # если сказали Джарвис + команда сразу
        if "джарвис" in text or "я вернулся" in text or "джа" in text:

            active = True

           

            # убираем слово активации
            command = text.replace("джарвис", "")
            command = command.replace("я вернулся", "")
            command = command.replace("джа", "")
            command = command.strip()

            # если после имени есть команда
            if command:
                handle(command)

        elif active:
            has_greet = extract_greeting(text)
            question = clean_text(text)

            if text in ["выход", "стоп", "спать", "нет","спасибо"]:
                active = False
                chat_mode = False
                say("bye")

            elif chat_mode:
                if "спасибо" in text:
                    chat_mode = False
                    active = False
                    speak("Обращайтесь, сэр")
                else:
                    if has_greet and question:
                        say("hello")   # короткое приветствие
                        

                        ask_ai(question)

                    elif has_greet and not question:
                        say("hello")

                    elif question:
                        ask_ai(question)

            else:
                handle(text)
