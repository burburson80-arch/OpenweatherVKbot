"""Модели данных для ответов OpenWeatherMap API."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class Location:
    """Географическая точка, полученная через Geocoding API."""

    name: str
    lat: float
    lon: float
    country: str
    state: str | None = None
    local_names: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> Location:
        """Создаёт объект Location из элемента ответа Geocoding API."""
        return cls(
            name=data.get("name", ""),
            lat=float(data["lat"]),
            lon=float(data["lon"]),
            country=data.get("country", ""),
            state=data.get("state"),
            local_names=dict(data.get("local_names") or {}),
        )


@dataclass(frozen=True)
class ForecastEntry:
    """Одна точка прогноза погоды (интервал 3 часа)."""

    dt: datetime
    temp: float
    feels_like: float
    temp_min: float
    temp_max: float
    pressure: int
    humidity: int
    description: str
    icon: str
    wind_speed: float
    clouds: int

    @classmethod
    def from_api(cls, item: dict[str, Any]) -> ForecastEntry:
        """Создаёт объект ForecastEntry из элемента списка forecast."""
        main = item["main"]
        weather = item["weather"][0]
        return cls(
            dt=datetime.fromtimestamp(item["dt"]),
            temp=float(main["temp"]),
            feels_like=float(main["feels_like"]),
            temp_min=float(main["temp_min"]),
            temp_max=float(main["temp_max"]),
            pressure=int(main["pressure"]),
            humidity=int(main["humidity"]),
            description=weather["description"],
            icon=weather["icon"],
            wind_speed=float(item.get("wind", {}).get("speed", 0)),
            clouds=int(item.get("clouds", {}).get("all", 0)),
        )


@dataclass(frozen=True)
class WeatherForecast:
    """Прогноз погоды на 5 дней (шаг 3 часа)."""

    city_name: str
    country: str
    entries: list[ForecastEntry]

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> WeatherForecast:
        """Создаёт объект WeatherForecast из ответа /data/2.5/forecast."""
        city = data.get("city", {})
        entries = [ForecastEntry.from_api(item) for item in data.get("list", [])]
        return cls(
            city_name=city.get("name", ""),
            country=city.get("country", ""),
            entries=entries,
        )


@dataclass(frozen=True)
class AirPollutionComponents:
    """Концентрации загрязняющих веществ (мкг/м³)."""

    co: float
    no: float
    no2: float
    o3: float
    so2: float
    pm2_5: float
    pm10: float
    nh3: float

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> AirPollutionComponents:
        """Создаёт объект из блока components ответа Air Pollution API."""
        return cls(
            co=float(data.get("co", 0)),
            no=float(data.get("no", 0)),
            no2=float(data.get("no2", 0)),
            o3=float(data.get("o3", 0)),
            so2=float(data.get("so2", 0)),
            pm2_5=float(data.get("pm2_5", 0)),
            pm10=float(data.get("pm10", 0)),
            nh3=float(data.get("nh3", 0)),
        )


@dataclass(frozen=True)
class AirPollutionEntry:
    """Одна точка прогноза качества воздуха."""

    dt: datetime
    aqi: int
    components: AirPollutionComponents

    @classmethod
    def from_api(cls, item: dict[str, Any]) -> AirPollutionEntry:
        """Создаёт объект из элемента списка air_pollution/forecast."""
        return cls(
            dt=datetime.fromtimestamp(item["dt"]),
            aqi=int(item["main"]["aqi"]),
            components=AirPollutionComponents.from_api(item["components"]),
        )


@dataclass(frozen=True)
class AirPollutionForecast:
    """Прогноз загрязнения воздуха по координатам."""

    lat: float
    lon: float
    entries: list[AirPollutionEntry]

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> AirPollutionForecast:
        """Создаёт объект из ответа /data/2.5/air_pollution/forecast."""
        coord = data.get("coord", {})
        if isinstance(coord, dict):
            lat = float(coord.get("lat", 0.0))
            lon = float(coord.get("lon", 0.0))
        else:
            lat = float(coord[0])
            lon = float(coord[1])

        entries = [AirPollutionEntry.from_api(item) for item in data.get("list", [])]
        return cls(lat=lat, lon=lon, entries=entries)


@dataclass(frozen=True)
class AirQualityAnalysis:
    """Результат аналитики качества воздуха."""

    average_aqi: float
    max_aqi: int
    min_aqi: int
    dominant_pollutant: str
    risk_level: str
    recommendation: str
    trend: str
    details: dict[str, float]
