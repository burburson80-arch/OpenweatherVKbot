"""Сервис геокодирования OpenWeatherMap."""

from __future__ import annotations

from openweather.client import GEO_BASE_URL, OpenWeatherClient
from openweather.exceptions import GeocodingError, ValidationError
from openweather.models import Location


class GeocodingService:
    """Прямое и обратное геокодирование через Geocoding API 1.0."""

    MAX_LIMIT = 5

    def __init__(self, client: OpenWeatherClient) -> None:
        """
        Args:
            client: HTTP-клиент OpenWeatherMap.
        """
        self._client = client

    def direct(
        self,
        query: str,
        *,
        limit: int = 5,
    ) -> list[Location]:
        """
        Прямое геокодирование: название места → координаты.

        Эндпоинт: /geo/1.0/direct

        Args:
            query: Название города, опционально штат (США) и код страны ISO 3166.
                   Пример: "London", "London,GB", "Portland,OR,US".
            limit: Количество результатов (1–5).

        Returns:
            Список найденных локаций.

        Raises:
            ValidationError: Некорректные параметры.
            GeocodingError: Локация не найдена или ошибка API.
        """
        normalized_query = query.strip()
        if not normalized_query:
            raise ValidationError("Параметр query не может быть пустым.")

        validated_limit = self._validate_limit(limit)
        url = f"{GEO_BASE_URL}/direct"
        params = {"q": normalized_query, "limit": validated_limit}

        data = self._client.get(url, params)
        if not isinstance(data, list):
            raise GeocodingError("Неожиданный формат ответа Geocoding API.")

        if not data:
            raise GeocodingError(f"Локация не найдена: {normalized_query}")

        return [Location.from_api(item) for item in data]

    def reverse(
        self,
        lat: float,
        lon: float,
        *,
        limit: int = 5,
    ) -> list[Location]:
        """
        Обратное геокодирование: координаты → название места.

        Эндпоинт: /geo/1.0/reverse

        Args:
            lat: Широта (-90 … 90).
            lon: Долгота (-180 … 180).
            limit: Количество результатов (1–5).

        Returns:
            Список найденных локаций.

        Raises:
            ValidationError: Некорректные координаты.
            GeocodingError: Локация не найдена или ошибка API.
        """
        self._validate_coordinates(lat, lon)
        validated_limit = self._validate_limit(limit)

        url = f"{GEO_BASE_URL}/reverse"
        params = {"lat": lat, "lon": lon, "limit": validated_limit}

        data = self._client.get(url, params)
        if not isinstance(data, list):
            raise GeocodingError("Неожиданный формат ответа Geocoding API.")

        if not data:
            raise GeocodingError(f"Локация не найдена для координат: {lat}, {lon}")

        return [Location.from_api(item) for item in data]

    @classmethod
    def _validate_limit(cls, limit: int) -> int:
        """Проверяет и нормализует параметр limit."""
        if not isinstance(limit, int) or limit < 1 or limit > cls.MAX_LIMIT:
            raise ValidationError(f"Параметр limit должен быть целым числом от 1 до {cls.MAX_LIMIT}.")
        return limit

    @staticmethod
    def _validate_coordinates(lat: float, lon: float) -> None:
        """Проверяет диапазон географических координат."""
        if not (-90 <= lat <= 90):
            raise ValidationError("Широта (lat) должна быть в диапазоне от -90 до 90.")
        if not (-180 <= lon <= 180):
            raise ValidationError("Долгота (lon) должна быть в диапазоне от -180 до 180.")
