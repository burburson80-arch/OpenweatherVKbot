"""HTTP-клиент для взаимодействия с OpenWeatherMap API."""

from __future__ import annotations

import logging
from typing import Any
from urllib.parse import urlparse

import requests

from openweather.dns import resolve_ips
from openweather.exceptions import APIKeyError, HTTPRequestError

logger = logging.getLogger(__name__)

API_HOST = "api.openweathermap.org"
GEO_BASE_URL = f"http://{API_HOST}/geo/1.0"
DATA_BASE_URL = f"http://{API_HOST}/data/2.5"


class OpenWeatherClient:
    """Инкапсулирует HTTP-запросы к OpenWeatherMap API."""

    def __init__(
        self,
        api_key: str,
        timeout: float | tuple[float, float] = (5.0, 15.0),
        session: requests.Session | None = None,
    ) -> None:
        """
        Инициализирует HTTP-клиент.

        Args:
            api_key: Ключ OpenWeatherMap API.
            timeout: Таймаут запроса в секундах или (connect, read).
            session: Опциональная сессия requests.
        """
        if not api_key or not api_key.strip():
            raise APIKeyError("API-ключ OpenWeatherMap не задан.")
        self._api_key = api_key.strip()
        self._timeout = timeout
        self._session = session or requests.Session()
        self._working_ip: str | None = None

    def get(self, url: str, params: dict[str, Any] | None = None) -> Any:
        """
        Выполняет GET-запрос к API.

        Args:
            url: Полный URL эндпоинта.
            params: Дополнительные query-параметры (без appid).

        Returns:
            Распарсенный JSON-ответ.

        Raises:
            HTTPRequestError: При сетевой ошибке или неуспешном статусе HTTP.
            APIKeyError: При ошибке авторизации (401).
        """
        query = dict(params or {})
        query["appid"] = self._api_key

        try:
            response = self._request(url, query)
        except requests.ConnectTimeout:
            raise HTTPRequestError("Таймаут подключения к OpenWeatherMap. Проверьте интернет.") from None
        except requests.ReadTimeout:
            raise HTTPRequestError(
                "OpenWeatherMap не ответил вовремя. Попробуйте команду ещё раз через минуту."
            ) from None
        except requests.Timeout:
            raise HTTPRequestError("Таймаут запроса к OpenWeatherMap. Попробуйте позже.") from None
        except requests.RequestException as exc:
            logger.error("Сетевая ошибка при запросе к %s", url)
            raise HTTPRequestError(f"Сетевая ошибка: {type(exc).__name__}") from exc

        if response.status_code == 401:
            raise APIKeyError("Недействительный API-ключ OpenWeatherMap.")

        if not response.ok:
            message = self._extract_error_message(response)
            raise HTTPRequestError(message, status_code=response.status_code)

        try:
            return response.json()
        except ValueError as exc:
            raise HTTPRequestError("Ответ API не является валидным JSON.") from exc

    def _request(self, url: str, params: dict[str, Any]) -> requests.Response:
        """Выполняет HTTP GET, перебирая рабочие IP из публичного DNS."""
        parsed = urlparse(url)
        host = parsed.hostname or API_HOST
        targets: list[tuple[str, dict[str, str], str | None]] = []

        if host == API_HOST:
            candidate_ips: list[str] = []
            if self._working_ip:
                candidate_ips.append(self._working_ip)
            for ip in resolve_ips(host):
                if ip not in candidate_ips:
                    candidate_ips.append(ip)
            for ip in candidate_ips:
                targets.append((f"http://{ip}{parsed.path}", {"Host": host}, ip))

        targets.append((url, {}, None))

        retryable = (requests.ConnectTimeout, requests.ReadTimeout, requests.Timeout)
        last_error: requests.RequestException | None = None
        for request_url, headers, ip in targets:
            try:
                response = self._session.get(
                    request_url,
                    params=params,
                    headers=headers,
                    timeout=self._timeout,
                )
                if ip:
                    self._working_ip = ip
                return response
            except retryable as exc:
                last_error = exc
                if ip and self._working_ip == ip:
                    self._working_ip = None
                logger.warning(
                    "Повтор запроса к %s: %s (ip=%s)",
                    parsed.path,
                    type(exc).__name__,
                    ip or "direct",
                )
                continue

        if last_error:
            raise last_error
        raise requests.ConnectTimeout("connect", "Не удалось подключиться к OpenWeatherMap.")

    @staticmethod
    def _extract_error_message(response: requests.Response) -> str:
        """Извлекает текст ошибки из тела ответа API."""
        try:
            payload = response.json()
            if isinstance(payload, dict):
                return str(payload.get("message", response.text))
        except ValueError:
            pass
        return response.text or f"HTTP {response.status_code}"
