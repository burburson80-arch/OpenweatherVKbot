"""Пакет OpenWeatherMap API — ядро погодного сервиса."""

from openweather.air_pollution import AirPollutionService
from openweather.client import API_HOST, GEO_BASE_URL, DATA_BASE_URL, OpenWeatherClient
from openweather.exceptions import (
    APIKeyError,
    AirPollutionError,
    ForecastError,
    GeocodingError,
    HTTPRequestError,
    OpenWeatherError,
    ValidationError,
)
from openweather.forecast import ForecastService
from openweather.formatters import WeatherFormatter
from openweather.geocoding import GeocodingService
from openweather.models import (
    AirPollutionForecast,
    AirQualityAnalysis,
    Location,
    WeatherForecast,
)

__all__ = [
    "API_HOST",
    "APIKeyError",
    "AirPollutionError",
    "AirPollutionForecast",
    "AirPollutionService",
    "AirQualityAnalysis",
    "DATA_BASE_URL",
    "ForecastError",
    "ForecastService",
    "GEO_BASE_URL",
    "GeocodingError",
    "GeocodingService",
    "HTTPRequestError",
    "Location",
    "OpenWeatherClient",
    "OpenWeatherError",
    "ValidationError",
    "WeatherForecast",
    "WeatherFormatter",
]
