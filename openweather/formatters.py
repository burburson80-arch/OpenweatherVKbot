"""Форматирование данных OpenWeatherMap для вывода в бот, CLI и GUI."""

from __future__ import annotations

from openweather.models import (
    AirPollutionForecast,
    AirQualityAnalysis,
    Location,
    WeatherForecast,
)


class WeatherFormatter:
    """Статические методы форматирования ответов API."""

    @staticmethod
    def format_locations(locations: list[Location]) -> str:
        """
        Форматирует список локаций из Geocoding API.

        Args:
            locations: Список объектов Location.

        Returns:
            Текстовое представление для вывода пользователю.
        """
        if not locations:
            return "Локации не найдены."

        lines: list[str] = [f"Найдено локаций: {len(locations)}", ""]
        for index, location in enumerate(locations, start=1):
            state_part = f", {location.state}" if location.state else ""
            lines.append(
                f"{index}. {location.name}{state_part}, {location.country} "
                f"({location.lat:.4f}, {location.lon:.4f})"
            )
        return "\n".join(lines)

    @staticmethod
    def format_forecast(forecast: WeatherForecast, *, max_entries: int | None = 8) -> str:
        """
        Форматирует прогноз погоды на 5 дней.

        Args:
            forecast: Объект WeatherForecast.
            max_entries: Максимальное число интервалов для вывода (None — все).

        Returns:
            Текстовое представление прогноза.
        """
        entries = forecast.entries
        if max_entries is not None:
            entries = entries[:max_entries]

        lines = [
            f"Прогноз: {forecast.city_name}, {forecast.country}",
            f"Интервалов: {len(forecast.entries)} (шаг 3 часа)",
            "",
        ]

        for entry in entries:
            lines.append(
                f"{entry.dt:%d.%m.%Y %H:%M} | "
                f"{entry.temp:.1f}°C (ощущ. {entry.feels_like:.1f}°C) | "
                f"{entry.description.capitalize()} | "
                f"ветер {entry.wind_speed:.1f} м/с | "
                f"влажность {entry.humidity}%"
            )

        return "\n".join(lines)

    @staticmethod
    def format_air_pollution(forecast: AirPollutionForecast, *, max_entries: int | None = 8) -> str:
        """
        Форматирует прогноз загрязнения воздуха.

        Args:
            forecast: Объект AirPollutionForecast.
            max_entries: Максимальное число точек для вывода (None — все).

        Returns:
            Текстовое представление прогноза AQI.
        """
        entries = forecast.entries
        if max_entries is not None:
            entries = entries[:max_entries]

        lines = [
            f"Загрязнение воздуха: ({forecast.lat:.4f}, {forecast.lon:.4f})",
            f"Точек прогноза: {len(forecast.entries)}",
            "",
        ]

        for entry in entries:
            components = entry.components
            lines.append(
                f"{entry.dt:%d.%m.%Y %H:%M} | AQI {entry.aqi} | "
                f"PM2.5 {components.pm2_5:.2f} | PM10 {components.pm10:.2f} | "
                f"NO₂ {components.no2:.3f} | O₃ {components.o3:.2f}"
            )

        return "\n".join(lines)

    @staticmethod
    def format_air_quality_analysis(analysis: AirQualityAnalysis) -> str:
        """
        Форматирует результат аналитики качества воздуха.

        Args:
            analysis: Объект AirQualityAnalysis.

        Returns:
            Текстовый отчёт с рекомендациями.
        """
        details_lines = [
            f"  {pollutant}: {value:.3f}" for pollutant, value in analysis.details.items()
        ]

        return "\n".join(
            [
                "Анализ качества воздуха",
                f"Средний AQI: {analysis.average_aqi}",
                f"Диапазон AQI: {analysis.min_aqi} – {analysis.max_aqi}",
                f"Уровень риска: {analysis.risk_level}",
                f"Доминирующий загрязнитель: {analysis.dominant_pollutant}",
                f"Тренд: {analysis.trend}",
                "",
                "Средние концентрации:",
                *details_lines,
                "",
                f"Рекомендация: {analysis.recommendation}",
            ]
        )
