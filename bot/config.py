"""Конфигурация VK-бота (глобальные объекты по документации vkbottle)."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from vkbottle.bot import BotLabeler

from OpenWeatherAPI import OpenWeatherAPI

_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_ENV_PATH)

VK_BOT_TOKEN = (os.getenv("VK_BOT_TOKEN") or "").strip()

labeler = BotLabeler()
labeler.vbml_ignore_case = True

weather_api = OpenWeatherAPI()
