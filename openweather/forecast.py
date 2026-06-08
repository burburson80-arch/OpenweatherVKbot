"""Сервис прогноза погоды OpenWeatherMap."""

from __future__ import annotations

from openweather.client import DATA_BASE_URL, OpenWeatherClient
from openweather.exceptions import ForecastError, ValidationError
from openweather.models import WeatherForecast


class ForecastService:
    """Получение 5-дневного прогноза погоды (шаг 3 часа)."""

    def __init__(self, client: OpenWeatherClient) -> None:
        """
        Args:
            client: HTTP-клиент OpenWeatherMap.
        """
        self._client = client

    def get_by_city(
        self,
        query: str,
        *,
        units: str = "metric",
        lang: str = "ru",
    ) -> WeatherForecast:
        """
        Прогноз погоды по названию города.

        Эндпоинт: /data/2.5/forecast

        Args:
            query: Название города, опционально код страны ISO 3166.
                   Пример: "Moscow", "Moscow,RU".
            units: Единицы измерения (metric, imperial, standard).
            lang: Язык описания погоды.

        Returns:
            Структурированный прогноз на 5 дней.

        Raises:
            ValidationError: Некорректные параметры.
            ForecastError: Город не найден или ошибка API.
        """
        normalized_query = query.strip()
        if not normalized_query:
            raise ValidationError("Параметр query не может быть пустым.")

        url = f"{DATA_BASE_URL}/forecast"
        params = {"q": normalized_query, "units": units, "lang": lang}

        data = self._client.get(url, params)
        if not isinstance(data, dict) or "list" not in data:
            raise ForecastError("Неожиданный формат ответа Forecast API.")

        if data.get("cod") not in (None, "200", 200) and not data.get("list"):
            message = data.get("message", "Не удалось получить прогноз.")
            raise ForecastError(message)

        return WeatherForecast.from_api(data)
