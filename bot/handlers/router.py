"""Маршрутизатор команд — надёжный разбор текста без VBML."""

from __future__ import annotations

from vkbottle.bot import Message
from vkbottle.modules import logger

from bot.config import weather_api
from bot.handlers.decorators import on_all_messages
from bot.utils import reply_chunks, run_sync
from openweather.exceptions import OpenWeatherError

HELP_TEXT = """\
🌤 Погодный бот OpenWeatherMap

Команды:
  погода <город>   — прогноз на 5 дней
  геокод <город>   — координаты города
  воздух <город>   — аналитика AQI
  отчёт <город>    — полный отчёт

Примеры:
  погода Minsk,BY
  геокод Moscow,RU
  воздух Minsk,BY
  отчёт London,GB
  помощь
"""

# Алиасы команд (включая частые опечатки)
COMMAND_ALIASES: dict[str, str] = {
    "помощь": "help",
    "помошь": "help",
    "help": "help",
    "/help": "help",
    "начать": "help",
    "start": "help",
    "меню": "help",
    "погода": "forecast",
    "forecast": "forecast",
    "геокод": "geocode",
    "geocode": "geocode",
    "гео": "geocode",
    "воздух": "air",
    "air": "air",
    "аqi": "air",
    "отчёт": "report",
    "отчет": "report",
    "report": "report",
    "ping": "ping",
    "пинг": "ping",
}


def _parse_command(text: str) -> tuple[str, str]:
    """Разбирает сообщение на команду и аргумент."""
    cleaned = text.strip()
    if not cleaned:
        return "", ""

    parts = cleaned.split(maxsplit=1)
    cmd_raw = parts[0].lower().rstrip(",.")
    cmd = COMMAND_ALIASES.get(cmd_raw, cmd_raw)
    arg = parts[1].strip() if len(parts) > 1 else ""
    return cmd, arg


@on_all_messages()
async def command_router(message: Message) -> None:
    """Единый обработчик всех текстовых команд."""
    text = message.text
    if not text:
        return

    cmd, arg = _parse_command(text)
    logger.info("команда '{}' (arg='{}') от peer_id={}", cmd, arg, message.peer_id)

    try:
        if cmd == "help":
            await message.answer(HELP_TEXT)
            return

        if cmd == "ping":
            await message.answer("pong")
            return

        if cmd == "forecast":
            if not arg:
                await message.answer("Укажите город: погода Minsk,BY")
                return
            forecast = await run_sync(weather_api.get_forecast, arg)
            reply = await run_sync(weather_api.format_forecast, forecast, max_entries=6)
            await reply_chunks(message, reply)
            return

        if cmd == "geocode":
            if not arg:
                await message.answer("Укажите город: геокод Minsk,BY")
                return
            locations = await run_sync(weather_api.geocode_direct, arg, limit=5)
            reply = await run_sync(weather_api.format_locations, locations)
            await reply_chunks(message, reply)
            return

        if cmd == "air":
            if not arg:
                await message.answer("Укажите город: воздух Minsk,BY")
                return
            locations = await run_sync(weather_api.geocode_direct, arg, limit=1)
            loc = locations[0]
            analysis = await run_sync(weather_api.analyze_air_quality, loc.lat, loc.lon)
            reply = await run_sync(weather_api.format_air_quality_analysis, analysis)
            await reply_chunks(message, reply)
            return

        if cmd == "report":
            if not arg:
                await message.answer("Укажите город: отчёт Minsk,BY")
                return
            reply = await run_sync(weather_api.weather_report, arg)
            await reply_chunks(message, reply)
            return

        await message.answer(
            "Не понял команду. Напишите: помощь\n"
            "Примеры: погода Minsk,BY | геокод Minsk,BY | воздух Minsk,BY"
        )

    except OpenWeatherError as exc:
        await message.answer(f"❌ {exc}")
