"""Исключения модуля OpenWeatherMap API."""


class OpenWeatherError(Exception):
    """Базовое исключение погодного сервиса."""


class APIKeyError(OpenWeatherError):
    """API-ключ отсутствует или недействителен."""


class ValidationError(OpenWeatherError):
    """Некорректные входные параметры запроса."""


class GeocodingError(OpenWeatherError):
    """Ошибка геокодирования (город не найден и т.п.)."""


class ForecastError(OpenWeatherError):
    """Ошибка получения прогноза погоды."""


class AirPollutionError(OpenWeatherError):
    """Ошибка получения данных о загрязнении воздуха."""


class HTTPRequestError(OpenWeatherError):
    """Ошибка HTTP-запроса к API OpenWeatherMap."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
