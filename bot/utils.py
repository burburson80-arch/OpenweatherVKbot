"""Вспомогательные функции VK-бота."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Any, TypeVar

from vkbottle.bot import Message

T = TypeVar("T")

VK_MESSAGE_LIMIT = 4096


def split_message(text: str, limit: int = VK_MESSAGE_LIMIT) -> list[str]:
    """Разбивает длинный текст на части для лимита VK (4096 символов)."""
    if len(text) <= limit:
        return [text]

    parts: list[str] = []
    current = ""
    for line in text.splitlines(keepends=True):
        if len(current) + len(line) > limit:
            if current:
                parts.append(current.rstrip())
            current = line
        else:
            current += line
    if current:
        parts.append(current.rstrip())
    return parts or [text[:limit]]


async def reply_chunks(message: Message, text: str) -> None:
    """Отправляет ответ, разбивая на несколько сообщений при необходимости."""
    for chunk in split_message(text):
        await message.answer(chunk)


async def run_sync(func: Callable[..., T], *args: Any, **kwargs: Any) -> T:
    """Выполняет синхронный вызов OpenWeatherAPI без блокировки event loop."""
    return await asyncio.to_thread(func, *args, **kwargs)
