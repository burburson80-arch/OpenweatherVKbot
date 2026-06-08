"""
Точка входа VK-бота.

Запуск:
    python -m bot.app
"""

from __future__ import annotations

import sys

from vkbottle import Bot, VKAPIError
from vkbottle.modules import logger

from bot.config import VK_BOT_TOKEN, labeler
from bot.handlers import router  # noqa: F401 — регистрация хендлеров
from bot.vk_setup import ensure_long_poll, get_group_id
from openweather.exceptions import OpenWeatherError


def create_bot() -> Bot:
    """Создаёт и настраивает экземпляр VK-бота."""
    if not VK_BOT_TOKEN:
        raise RuntimeError("VK_BOT_TOKEN не задан. Добавьте токен в файл .env")

    bot = Bot(token=VK_BOT_TOKEN, labeler=labeler)

    async def startup() -> None:
        """Проверяет настройки VK перед polling."""
        group_id = await get_group_id(bot.api)
        info = await bot.api.groups.get_by_id(group_ids=[group_id])
        name = info.groups[0].name if info.groups else str(group_id)
        logger.info("Сообщество: {} (id={})", name, group_id)
        await ensure_long_poll(bot.api, group_id)
        logger.info("VK-бот слушает сообщения. Напишите боту в ЛС сообщества.")

    bot.on_startup.append(startup())

    @bot.error_handler.register_error_handler(OpenWeatherError)
    async def weather_error_handler(error: OpenWeatherError) -> None:
        logger.warning("OpenWeatherError: {}", error)

    @bot.error_handler.register_error_handler(VKAPIError)
    async def vk_api_error_handler(error: VKAPIError) -> None:
        logger.error("VKAPIError [{}]: {}", error.code, error.error_msg)

    return bot


def main() -> int:
    """Запускает long polling."""
    try:
        bot = create_bot()
    except RuntimeError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    bot.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
