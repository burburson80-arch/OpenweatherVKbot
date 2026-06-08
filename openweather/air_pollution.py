"""Сервис прогноза загрязнения воздуха OpenWeatherMap."""

from __future__ import annotations

from statistics import mean

from openweather.client import DATA_BASE_URL, OpenWeatherClient
from openweather.exceptions import AirPollutionError, ValidationError
from openweather.models import AirPollutionForecast, AirQualityAnalysis
from openweather.geocoding import GeocodingService


class AirPollutionService:
    """Прогноз и аналитика качества воздуха."""

    AQI_LABELS: dict[int, str] = {
        1: "Хорошее",
        2: "Удовлетворительное",
        3: "Умеренное",
        4: "Плохое",
        5: "Очень плохое",
    }

    AQI_RECOMMENDATIONS: dict[int, str] = {
        1: "Качество воздуха отличное. Можно проводить время на улице без ограничений.",
        2: "Воздух приемлемый. Чувствительным людям стоит сократить длительные нагрузки на улице.",
        3: "Умеренное загрязнение. Детям и людям с заболеваниями дыхательных путей рекомендуется ограничить активность.",
        4: "Плохое качество воздуха. Избегайте продолжительных прогулок и физических нагрузок на улице.",
        5: "Очень плохое качество воздуха. По возможности оставайтесь в помещении с закрытыми окнами.",
    }

    POLLUTANT_KEYS = ("pm2_5", "pm10", "no2", "o3", "so2", "co")

    def __init__(self, client: OpenWeatherClient) -> None:
        """
        Args:
            client: HTTP-клиент OpenWeatherMap.
        """
        self._client = client

    def get_forecast(self, lat: float, lon: float) -> AirPollutionForecast:
        """
        Прогноз загрязнения воздуха по координатам.

        Эндпоинт: /data/2.5/air_pollution/forecast

        Args:
            lat: Широта (-90 … 90).
            lon: Долгота (-180 … 180).

        Returns:
            Прогноз качества воздуха.

        Raises:
            ValidationError: Некорректные координаты.
            AirPollutionError: Ошибка API или пустой ответ.
        """
        GeocodingService._validate_coordinates(lat, lon)

        url = f"{DATA_BASE_URL}/air_pollution/forecast"
        params = {"lat": lat, "lon": lon}

        data = self._client.get(url, params)
        if not isinstance(data, dict) or "list" not in data:
            raise AirPollutionError("Неожиданный формат ответа Air Pollution API.")

        forecast = AirPollutionForecast.from_api(data)
        if not forecast.entries:
            raise AirPollutionError("Прогноз загрязнения воздуха пуст.")

        return forecast

    def _analyze_air_quality(self, forecast: AirPollutionForecast) -> AirQualityAnalysis:
        """
        Аналитический метод: оценка качества воздуха по прогнозу.

        Вычисляет средний/мин/макс AQI, доминирующий загрязнитель,
        уровень риска, рекомендации и тренд изменения.

        Args:
            forecast: Прогноз загрязнения воздуха.

        Returns:
            Структурированный результат анализа.
        """
        entries = forecast.entries
        aqi_values = [entry.aqi for entry in entries]
        average_aqi = mean(aqi_values)
        max_aqi = max(aqi_values)
        min_aqi = min(aqi_values)

        pollutant_totals = {key: 0.0 for key in self.POLLUTANT_KEYS}
        for entry in entries:
            components = entry.components
            pollutant_totals["pm2_5"] += components.pm2_5
            pollutant_totals["pm10"] += components.pm10
            pollutant_totals["no2"] += components.no2
            pollutant_totals["o3"] += components.o3
            pollutant_totals["so2"] += components.so2
            pollutant_totals["co"] += components.co

        count = len(entries)
        pollutant_averages = {key: value / count for key, value in pollutant_totals.items()}
        dominant_pollutant = max(pollutant_averages, key=pollutant_averages.get)

        rounded_avg = round(average_aqi)
        risk_level = self.AQI_LABELS.get(rounded_avg, self.AQI_LABELS[5])
        recommendation = self.AQI_RECOMMENDATIONS.get(rounded_avg, self.AQI_RECOMMENDATIONS[5])

        if len(aqi_values) >= 2:
            first_half = mean(aqi_values[: len(aqi_values) // 2])
            second_half = mean(aqi_values[len(aqi_values) // 2 :])
            if second_half > first_half + 0.3:
                trend = "Ухудшение"
            elif second_half < first_half - 0.3:
                trend = "Улучшение"
            else:
                trend = "Стабильное"
        else:
            trend = "Недостаточно данных"

        return AirQualityAnalysis(
            average_aqi=round(average_aqi, 2),
            max_aqi=max_aqi,
            min_aqi=min_aqi,
            dominant_pollutant=dominant_pollutant.upper(),
            risk_level=risk_level,
            recommendation=recommendation,
            trend=trend,
            details={key: round(value, 3) for key, value in pollutant_averages.items()},
        )
