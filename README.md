# VKbot Weather

Модульный Python-сервис для [OpenWeatherMap API](https://openweathermap.org/api) и VK-бот сообщества на [vkbottle](https://github.com/vkbottle/vkbottle).

Возможности:

- геокодирование (прямое и обратное);
- 5-дневный прогноз погоды (шаг 3 часа);
- прогноз загрязнения воздуха и аналитика AQI;
- CLI для терминала;
- VK-бот с командами на русском.

---

## Содержание

- [Требования](#требования)
- [Быстрый старт](#быстрый-старт)
- [Настройка](#настройка)
- [CLI](#cli)
- [VK-бот](#vk-бот)
- [Структура проекта](#структура-проекта)
- [Использование как библиотеки](#использование-как-библиотеки)
- [Сеть и таймауты](#сеть-и-таймауты)
- [Типичные ошибки](#типичные-ошибки)
- [Публикация в Git](#публикация-в-git)

---

## Требования

| Компонент | Версия |
|-----------|--------|
| Python | 3.10+ |
| OpenWeatherMap API key | [получить на openweathermap.org](https://home.openweathermap.org/api_keys) |
| VK community token | для запуска бота (см. [VK-бот](#vk-бот)) |
| Интернет | обязателен |

Зависимости — в `requirements.txt`:

- `requests` — HTTP-запросы к OpenWeatherMap
- `python-dotenv` — переменные из `.env`
- `vkbottle` — VK Long Poll API
- `loguru` — логирование vkbottle

---

## Быстрый старт

```bash
git clone <url-репозитория>
cd VKbot_weather

python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # Windows: copy .env.example .env
```

Заполните `.env` своими ключами, затем проверьте API:

```bash
python OpenWeatherAPI.py check
python OpenWeatherAPI.py forecast "Moscow,RU" --max 3
```

Запуск VK-бота:

```bash
python -m bot.app
```

---

## Настройка

Создайте файл `.env` в корне проекта (шаблон — `.env.example`):

```env
OPENWEATHER_API_KEY=ваш_ключ_openweathermap
VK_BOT_TOKEN=ваш_токен_сообщества_vk
```

| Переменная | Назначение |
|------------|------------|
| `OPENWEATHER_API_KEY` | Ключ OpenWeatherMap (CLI и бот) |
| `VK_BOT_TOKEN` | Токен сообщества VK (только бот) |

**Не коммитьте `.env` в git** — файл уже добавлен в `.gitignore`.

Альтернатива для CLI — передать ключ аргументом:

```bash
python OpenWeatherAPI.py --api-key "ваш_ключ" geocode "Minsk,BY"
```

Приоритет: `--api-key` → переменная окружения → `.env`.

### Кириллица в Windows PowerShell

Если русский текст в терминале отображается некорректно:

```powershell
chcp 65001
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::UTF8
python OpenWeatherAPI.py forecast "Moscow,RU"
```

---

## CLI

Синтаксис:

```text
python OpenWeatherAPI.py [опции] <команда> [аргументы]
```

### Глобальные опции

| Опция | Описание |
|-------|----------|
| `--api-key KEY` | API-ключ (если не задан в `.env`) |
| `-v`, `--verbose` | Подробные логи |
| `-h`, `--help` | Справка |

### Команды

| Команда | Назначение |
|---------|------------|
| `geocode` | Город → координаты (`/geo/1.0/direct`) |
| `reverse` | Координаты → город (`/geo/1.0/reverse`) |
| `forecast` | Прогноз на 5 дней (`/data/2.5/forecast`) |
| `air` | Загрязнение воздуха по координатам |
| `analyze` | Аналитика AQI |
| `report` | Полный отчёт по городу |
| `check` | Проверка доступа к API |

### Примеры

```bash
python OpenWeatherAPI.py geocode "Moscow,RU"
python OpenWeatherAPI.py reverse 55.75 37.62
python OpenWeatherAPI.py forecast "London,GB" --units metric --lang ru --max 5
python OpenWeatherAPI.py air 55.75 37.62
python OpenWeatherAPI.py analyze 55.75 37.62
python OpenWeatherAPI.py report "Kazan,RU"
python OpenWeatherAPI.py check
```

Код завершения: `0` — успех, `1` — ошибка (текст в stderr).

---

## VK-бот

Бот отвечает в **личных сообщениях сообщества** и в **чате сообщества**.

### Получение токена VK

1. Создайте или откройте [сообщество VK](https://vk.com/groups).
2. **Управление → Работа с API → Создать ключ**.
3. Включите права: **Управление сообществом**, **Сообщения сообщества**, **Фотографии** (по необходимости).
4. Скопируйте токен в `.env` как `VK_BOT_TOKEN`.

### Настройка Long Poll

При старте бот автоматически проверяет Long Poll и включает событие `message_new`, если оно выключено (`bot/vk_setup.py`).

Вручную: **Управление → Работа с API → Long Poll API → Включить**, событие **Входящее сообщение**.

### Запуск

```bash
python -m bot.app
```

В логах появится имя сообщества и строка `VK-бот слушает сообщения`.

### Команды бота

| Команда | Пример | Описание |
|---------|--------|----------|
| `помощь` / `help` | `помощь` | Список команд |
| `погода` | `погода Minsk,BY` | Прогноз на 5 дней |
| `геокод` | `геокод Moscow,RU` | Координаты города |
| `воздух` | `воздух Kazan,RU` | Аналитика качества воздуха |
| `отчёт` | `отчёт London,GB` | Полный отчёт |
| `ping` | `ping` | Проверка связи (`pong`) |

Длинные ответы автоматически разбиваются на части (лимит VK — 4096 символов).

---

## Структура проекта

```text
VKbot_weather/
├── OpenWeatherAPI.py       # Фасад API и точка входа CLI
├── requirements.txt
├── .env.example            # Шаблон переменных окружения
├── README.md
├── openweather/            # Ядро модуля погоды
│   ├── client.py           # HTTP-клиент с DNS-обходом
│   ├── dns.py              # Резолвинг через публичные DNS
│   ├── geocoding.py
│   ├── forecast.py
│   ├── air_pollution.py
│   ├── formatters.py
│   ├── models.py
│   └── exceptions.py
└── bot/                    # VK-бот
    ├── app.py              # Точка входа: python -m bot.app
    ├── config.py
    ├── vk_setup.py         # Настройка Long Poll
    ├── utils.py
    └── handlers/
        ├── decorators.py   # ЛС + чат сообщества
        └── router.py       # Разбор команд
```

---

## Использование как библиотеки

```python
from OpenWeatherAPI import OpenWeatherAPI

api = OpenWeatherAPI()  # ключ из .env

locations = api.geocode_direct("Moscow,RU", limit=1)
lat, lon = locations[0].lat, locations[0].lon

forecast = api.get_forecast("Moscow,RU")
print(api.format_forecast(forecast, max_entries=5))

analysis = api.analyze_air_quality(lat, lon)
print(api.format_air_quality_analysis(analysis))

print(api.weather_report("Moscow,RU"))
```

---

## Сеть и таймауты

В некоторых сетях DNS роутера отдаёт недоступный IP для `api.openweathermap.org`, тогда как браузер работает через DoH.

Модуль `openweather/dns.py` резолвит адреса через публичные DNS (`1.1.1.1`, `8.8.8.8`), а `openweather/client.py` перебирает IP с заголовком `Host: api.openweathermap.org`. При таймауте подключения или чтения клиент пробует следующий адрес.

Таймауты по умолчанию: **5 с** на подключение, **15 с** на ответ.

Если команда `отчёт` иногда падает с таймаутом — это обычно кратковременная нагрузка на сеть или API. Повторите запрос через минуту; для диагностики:

```bash
python OpenWeatherAPI.py -v check
```

---

## Типичные ошибки

### `API-ключ OpenWeatherMap не задан`

Создайте `.env` из `.env.example` и укажите `OPENWEATHER_API_KEY`.

### `VK_BOT_TOKEN не задан`

Добавьте токен сообщества в `.env` (см. [VK-бот](#vk-бот)).

### `Недействительный API-ключ OpenWeatherMap`

Проверьте ключ на [странице API keys](https://home.openweathermap.org/api_keys). Новые ключи активируются до 2 часов.

### `Локация не найдена`

Уточните запрос — добавьте код страны: `Paris,FR`, `Kazan,RU`.

### Бот запущен, но не отвечает

- Убедитесь, что Long Poll включён и `message_new` активен (бот включает автоматически при старте).
- Пишите в **ЛС сообщества**, а не в личку пользователя.
- Перезапустите бота после изменения кода: `Ctrl+C`, затем `python -m bot.app`.

### `ModuleNotFoundError: No module named 'openweather'`

Запускайте команды из корня проекта с активированным виртуальным окружением.

### Таймаут OpenWeatherMap

Повторите запрос. При частых сбоях проверьте интернет и выполните `python OpenWeatherAPI.py check`.

---

## Публикация в Git

Репозиторий подготовлен к публикации:

- `.gitignore` — исключает `.env`, `.venv`, `__pycache__`, `.vkbottle`
- `.env.example` — шаблон без секретов

Первый коммит (после проверки, что `.env` не попадёт в индекс):

```bash
git init
git add .
git status          # убедитесь: .env отсутствует в списке
git commit -m "Initial commit: OpenWeather module and VK bot"
git remote add origin <url-вашего-репозитория>
git branch -M main
git push -u origin main
```

---

## Лицензия

Укажите лицензию при публикации (например, MIT), если планируете открытый репозиторий.
