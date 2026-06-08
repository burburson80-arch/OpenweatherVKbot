"""Декораторы для регистрации хендлеров в ЛС и в чате сообщества."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeVar

from bot.config import labeler

F = TypeVar("F", bound=Callable[..., Any])


def on_all_messages(
    *rules: Any,
    blocking: bool = True,
    **custom_rules: Any,
) -> Callable[[F], F]:
    """
    Регистрирует хендлер и для ЛС сообщества, и для чата сообщества.

    В VK сообщения могут приходить в разные peer_id — без этого бот «молчит».
    """

    def decorator(func: F) -> F:
        labeler.message(*rules, blocking=blocking, **custom_rules)(func)
        labeler.chat_message(*rules, blocking=blocking, **custom_rules)(func)
        return func

    return decorator
