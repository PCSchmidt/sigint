"""
Models package for SkySigint.

Pydantic schemas for scraper results and data records.
"""

from .scraper_schema import (
    ScraperResult,
    NotamRecord,
    AircraftRecord,
    WeatherRecord,
    SourceType,
    NotamType,
    WeatherType,
)

__all__ = [
    "ScraperResult",
    "NotamRecord",
    "AircraftRecord",
    "WeatherRecord",
    "SourceType",
    "NotamType",
    "WeatherType",
]
