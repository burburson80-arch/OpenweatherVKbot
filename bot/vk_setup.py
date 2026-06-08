"""Проверка и настройка Long Poll API сообщества VK."""

from __future__ import annotations

import logging

from vkbottle import API

logger = logging.getLogger(__name__)


async def ensure_long_poll(api: API, group_id: int) -> None:
    """
    Проверяет, что Long Poll включён и событие message_new активно.

    Без message_new бот запускается, но не получает входящие сообщения.
    """
    settings = await api.groups.get_long_poll_settings(group_id=group_id)
    message_new = bool(getattr(settings.events, "message_new", False))

    if not message_new:
        logger.warning("message_new выключен — включаю автоматически...")
        await api.groups.set_long_poll_settings(
            group_id=group_id,
            enabled=1,
            api_version="5.199",
            message_new=1,
            message_reply=1,
        )
        logger.info("message_new включён")
    else:
        logger.info("Long Poll: message_new уже включён")


async def get_group_id(api: API) -> int:
    """Возвращает ID сообщества по токену."""
    result = await api.groups.get_by_id()
    if not result.groups:
        raise RuntimeError("Не удалось получить ID сообщества по токену.")
    return result.groups[0].id
