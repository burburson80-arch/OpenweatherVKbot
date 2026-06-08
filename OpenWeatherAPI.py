"""
OpenWeatherAPI — фасад погодного сервиса OpenWeatherMap.

Объединяет геокодирование, прогноз погоды и аналитику загрязнения воздуха.
Готов к подключению к боту (Telegram/VK/Discord) или GUI.

Эндпоинты (как в документации):
    http://api.openweathermap.org/geo/1.0/direct
    http://api.openweathermap.org/geo/1.0/reverse
    http://api.openweathermap.org/data/2.5/forecast
    http://api.openweathermap.org/data/2.5/air_pollution/forecast

Запуск:
    python OpenWeatherAPI.py geocode "Minsk,BY"
    python OpenWeatherAPI.py forecast "Minsk,BY"
    python OpenWeatherAPI.py report "Minsk,BY"
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from openweather.air_pollution import AirPollutionService
from openweather.client import OpenWeatherClient
from openweather.exceptions import OpenWeatherError
from openweather.forecast import ForecastService
from openweather.formatters import WeatherFormatter
from openweather.geocoding import GeocodingService
from openweather.models import AirPollutionForecast, AirQualityAnalysis, Location, WeatherForecast

_ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(_ENV_PATH)

logger = logging.getLogger(__name__)


class OpenWeatherAPI:
    """
    Главный класс погодного сервиса.

    Инкапсулирует API-ключ и делегирует запросы специализированным сервисам.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        timeout: float | tuple[float, float] = (5.0, 15.0),
    ) -> None:
        """
        Args:
            api_key: Ключ OpenWeatherMap. Если не передан — из OPENWEATHER_API_KEY в .env.
            timeout: Таймаут HTTP-запросов в секундах.
        """
        resolved_key = api_key or os.getenv("OPENWEATHER_API_KEY")
        self._client = OpenWeatherClient(resolved_key or "", timeout=timeout)
        self._geocoding = GeocodingService(self._client)
        self._forecast = ForecastService(self._client)
        self._air_pollution = AirPollutionService(self._client)
        self._formatter = WeatherFormatter()

    # --- Геокодирование ---

    def geocode_direct(self, query: str, *, limit: int = 5) -> list[Location]:
        """Прямое геокодирование: название → координаты."""
        return self._geocoding.direct(query, limit=limit)

    def geocode_reverse(self, lat: float, lon: float, *, limit: int = 5) -> list[Location]:
        """Обратное геокодирование: координаты → название."""
        return self._geocoding.reverse(lat, lon, limit=limit)

    # --- Прогноз погоды ---

    def get_forecast(
        self,
        query: str,
        *,
        units: str = "metric",
        lang: str = "ru",
    ) -> WeatherForecast:
        """5-дневный прогноз погоды по названию города."""
        return self._forecast.get_by_city(query, units=units, lang=lang)

    # --- Загрязнение воздуха ---

    def get_air_pollution_forecast(self, lat: float, lon: float) -> AirPollutionForecast:
        """Прогноз загрязнения воздуха по координатам."""
        return self._air_pollution.get_forecast(lat, lon)

    def analyze_air_quality(self, lat: float, lon: float) -> AirQualityAnalysis:
        """Получает прогноз загрязнения и выполняет аналитику."""
        forecast = self.get_air_pollution_forecast(lat, lon)
        return self._air_pollution._analyze_air_quality(forecast)

    # --- Форматирование ---

    def format_locations(self, locations: list[Location]) -> str:
        """Форматирует список локаций для вывода."""
        return self._formatter.format_locations(locations)

    def format_forecast(self, forecast: WeatherForecast, *, max_entries: int | None = 8) -> str:
        """Форматирует прогноз погоды для вывода."""
        return self._formatter.format_forecast(forecast, max_entries=max_entries)

    def format_air_pollution(
        self,
        forecast: AirPollutionForecast,
        *,
        max_entries: int | None = 8,
    ) -> str:
        """Форматирует прогноз загрязнения для вывода."""
        return self._formatter.format_air_pollution(forecast, max_entries=max_entries)

    def format_air_quality_analysis(self, analysis: AirQualityAnalysis) -> str:
        """Форматирует результат аналитики для вывода."""
        return self._formatter.format_air_quality_analysis(analysis)

    # --- Комплексные сценарии ---

    def weather_report(self, city: str) -> str:
        """Полный отчёт: геокодирование + прогноз + анализ воздуха."""
        locations = self.geocode_direct(city, limit=1)
        location = locations[0]
        forecast = self.get_forecast(city)
        air_forecast = self.get_air_pollution_forecast(location.lat, location.lon)
        analysis = self._air_pollution._analyze_air_quality(air_forecast)

        return "\n".join([
            self.format_locations([location]),
            "",
            self.format_forecast(forecast),
            "",
            self.format_air_pollution(air_forecast),
            "",
            self.format_air_quality_analysis(analysis),
        ])


def _build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(description="OpenWeatherMap — модуль погодного сервиса")
    parser.add_argument("--api-key", help="API-ключ (или OPENWEATHER_API_KEY из .env)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод логов")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("geocode", help="Прямое геокодирование")
    p.add_argument("query", help='Например: "Minsk,BY"')
    p.add_argument("--limit", type=int, default=5)

    p = sub.add_parser("reverse", help="Обратное геокодирование")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)
    p.add_argument("--limit", type=int, default=5)

    p = sub.add_parser("forecast", help="Прогноз на 5 дней")
    p.add_argument("city", help='Например: "Minsk,BY"')
    p.add_argument("--units", default="metric", choices=["metric", "imperial", "standard"])
    p.add_argument("--lang", default="ru")
    p.add_argument("--max", type=int, default=8)

    p = sub.add_parser("air", help="Загрязнение воздуха")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)
    p.add_argument("--max", type=int, default=8)

    p = sub.add_parser("analyze", help="Аналитика качества воздуха")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)

    p = sub.add_parser("report", help="Полный отчёт по городу")
    p.add_argument("city", help='Например: "Minsk"')

    sub.add_parser("check", help="Проверить доступ к OpenWeatherMap")

    return parser


def _run_command(api: OpenWeatherAPI, args: argparse.Namespace) -> str:
    """Выполняет выбранную CLI-команду."""
    if args.cmd == "geocode":
        return api.format_locations(api.geocode_direct(args.query, limit=args.limit))
    if args.cmd == "reverse":
        return api.format_locations(api.geocode_reverse(args.lat, args.lon, limit=args.limit))
    if args.cmd == "forecast":
        return api.format_forecast(api.get_forecast(args.city, units=args.units, lang=args.lang), max_entries=args.max)
    if args.cmd == "air":
        return api.format_air_pollution(api.get_air_pollution_forecast(args.lat, args.lon), max_entries=args.max)
    if args.cmd == "analyze":
        return api.format_air_quality_analysis(api.analyze_air_quality(args.lat, args.lon))
    if args.cmd == "report":
        return api.weather_report(args.city)
    if args.cmd == "check":
        api.geocode_direct("London", limit=1)
        return "OK: связь с OpenWeatherMap работает."
    raise ValueError(f"Неизвестная команда: {args.cmd}")


def main(argv: list[str] | None = None) -> int:
    """Точка входа для запуска из командной строки."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    try:
        api = OpenWeatherAPI(api_key=args.api_key)
        print(_run_command(api, args))
        return 0
    except OpenWeatherError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
