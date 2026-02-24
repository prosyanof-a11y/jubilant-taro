# 🔮 Luna — AI Таролог Telegram Bot

Умный Telegram-бот с AI-ядром на базе Groq + Llama 3.3, реализующий полноценного цифрового таролога.

---

## 🛠️ Стек технологий

| Компонент | Технология |
|-----------|-----------|
| Telegram Framework | Aiogram 3.7 |
| AI Model | Groq API + Llama 3.3 70B (бесплатно) |
| База данных | SQLite + SQLAlchemy async |
| Деплой | Railway / Render / Docker |

---

## 🚀 Быстрый старт

### 1. Клонируй и настрой окружение

```bash
git clone <your-repo>
cd taro_bot
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Создай файл .env

```bash
cp .env.example .env
```

Заполни `.env`:

```
BOT_TOKEN=токен_от_@BotFather
GROQ_API_KEY=ключ_от_groq.com
```

### 3. Получи токены

**Telegram Bot Token:**
1. Напиши @BotFather в Telegram
2. Команда /newbot
3. Скопируй токен

**Groq API Key (бесплатно):**
1. Зайди на https://console.groq.com
2. Зарегистрируйся
3. API Keys → Create API Key

### 4. Запусти бота

```bash
python main.py
```

---

## 🌐 Деплой на Railway

1. Создай аккаунт на https://railway.app
2. New Project → Deploy from GitHub Repo
3. Добавь переменные окружения (BOT_TOKEN, GROQ_API_KEY)
4. Railway автоматически обнаружит Dockerfile и задеплоит

---

## 📁 Структура проекта

```
taro_bot/
├── main.py                    # Точка входа
├── requirements.txt
├── Dockerfile
├── .env.example
├── agent/
│   └── luna.py                # AI-агент Луна (Groq + системный промпт)
├── bot/
│   ├── handlers/
│   │   ├── start.py           # /start, профиль, навигация
│   │   ├── spreads.py         # Расклады Таро
│   │   └── chat.py            # Свободный чат, нумерология, астрология
│   └── keyboards/
│       └── menus.py           # Inline клавиатуры
├── db/
│   ├── models.py              # SQLAlchemy модели (User, Reading, ChatHistory)
│   └── crud.py                # CRUD операции
└── services/
    └── tarot.py               # Колода карт, расклады, нумерология, зодиак
```

---

## 🎴 Функционал

- **🃏 Карта дня** — одна карта с интерпретацией
- **🌙 Прошлое · Настоящее · Будущее** — расклад на 3 карты
- **💕 Расклад на отношения** — 5 карт
- **✝️ Кельтский крест** — 10 карт, глубокий анализ
- **🗓️ Год вперёд** — 13 карт по месяцам
- **🌟 Нумерология** — число жизненного пути, число души
- **♈ Астрология** — анализ знака зодиака и транзитов
- **💬 Свободный чат** — любые вопросы Луне с памятью диалога
- **📖 История раскладов** — сохранение всех сессий
- **👤 Профиль пользователя** — персонализация

---

## 🔧 Расширение

Хочешь добавить больше возможностей? Посмотри в `services/tarot.py` — там легко добавить новые типы раскладов в словарь `SPREADS`.

Для смены модели — в `agent/luna.py` измени `model="llama-3.3-70b-versatile"` на любую доступную на Groq.
