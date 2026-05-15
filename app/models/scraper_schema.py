"""
scraper_schema.py
-----------------
Pydantic models defining the schema contract for all SkySigint scrapers.

Every scraper returns a ScraperResult containing typed records.
Schema locked at Gate 1 before any scraper code is written.
"""

from datetime import datetime, UTC
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class SourceType(str, Enum):
    """Data source identifier."""
    SKYSIGINT = "skysigint"
    OPENSKY = "opensky"
    ADSBEXCHANGE = "adsbexchange"
    MANUAL = "manual"


class NotamType(str, Enum):
    """NOTAM classification types."""
    NOTAM = "NOTAM"
    TFR = "TFR"
    FDC = "FDC"
    INTERNATIONAL = "INTERNATIONAL"


class WeatherType(str, Enum):
    """Aviation weather product types."""
    SIGMET = "SIGMET"
    AIRMET = "AIRMET"
    TAF = "TAF"
    METAR = "METAR"


class BaseRecord(BaseModel):
    """Base class for all scraped records."""
    model_config = ConfigDict(
        json_encoders={datetime: lambda v: v.isoformat()}
    )

    source: SourceType = SourceType.SKYSIGINT
    fetched_at: datetime
    raw_data: Optional[dict] = Field(
        default=None,
        description="Raw scraped data for debugging (optional)"
    )


class NotamRecord(BaseRecord):
    """
    NOTAM (Notice to Airmen) or TFR (Temporary Flight Restriction) record.

    Scraped from FAA NOTAM Search (notams.aim.faa.gov).
    """
    notam_number: str = Field(
        description="FAA NOTAM number (e.g., 'FDC 1/2345', '!DCA 05/123')"
    )
    facility: Optional[str] = Field(
        default=None,
        description="Facility code (e.g., 'KORD', 'DCA')"
    )
    notam_type: NotamType = Field(
        default=NotamType.NOTAM,
        description="Type of notice"
    )
    effective_start: datetime = Field(
        description="When NOTAM becomes effective (UTC)"
    )
    effective_end: Optional[datetime] = Field(
        default=None,
        description="When NOTAM expires (None if indefinite)"
    )
    text: str = Field(
        description="Full NOTAM text"
    )

    @field_validator('text')
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('NOTAM text cannot be empty')
        return v.strip()


class AircraftRecord(BaseRecord):
    """
    FAA Aircraft Registration (N-Number) record.

    Scraped from FAA Aircraft Registry (registry.faa.gov/aircraftinquiry).
    """
    n_number: str = Field(
        description="FAA N-Number (e.g., 'N12345')"
    )
    serial_number: Optional[str] = Field(
        default=None,
        description="Aircraft serial number"
    )
    manufacturer: Optional[str] = Field(
        default=None,
        description="Manufacturer name (e.g., 'CESSNA', 'BOEING')"
    )
    model: Optional[str] = Field(
        default=None,
        description="Aircraft model (e.g., '172', '737-800')"
    )
    aircraft_type: Optional[str] = Field(
        default=None,
        description="Type classification (e.g., 'Fixed Wing Single-Engine')"
    )
    owner_name: Optional[str] = Field(
        default=None,
        description="Registered owner name"
    )
    owner_street: Optional[str] = None
    owner_city: Optional[str] = None
    owner_state: Optional[str] = Field(
        default=None,
        max_length=2,
        description="Owner state code (e.g., 'CA', 'IL')"
    )
    owner_zip: Optional[str] = None
    registration_date: Optional[datetime] = Field(
        default=None,
        description="Date aircraft was registered"
    )
    expiration_date: Optional[datetime] = Field(
        default=None,
        description="Registration expiration date"
    )
    status: Optional[str] = Field(
        default=None,
        description="Registration status (e.g., 'Valid', 'Expired')"
    )

    @field_validator('n_number')
    @classmethod
    def n_number_format(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('N-Number cannot be empty')
        # Normalize to uppercase, strip whitespace
        normalized = v.strip().upper()
        if not normalized.startswith('N'):
            raise ValueError('N-Number must start with "N"')
        return normalized


class WeatherRecord(BaseRecord):
    """
    Aviation weather record (SIGMET, AIRMET, TAF, METAR).

    Scraped from NWS Aviation Weather (aviationweather.gov).
    """
    weather_type: WeatherType = Field(
        description="Type of weather product"
    )
    facility: Optional[str] = Field(
        default=None,
        description="Airport/facility code (e.g., 'KORD', 'KSFO')"
    )
    valid_time_start: datetime = Field(
        description="Validity period start (UTC)"
    )
    valid_time_end: Optional[datetime] = Field(
        default=None,
        description="Validity period end (None if indefinite)"
    )
    text: str = Field(
        description="Full weather text"
    )

    @field_validator('text')
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('Weather text cannot be empty')
        return v.strip()

    @field_validator('valid_time_end')
    @classmethod
    def end_after_start(cls, v: Optional[datetime], info) -> Optional[datetime]:
        if v is not None and 'valid_time_start' in info.data:
            start = info.data['valid_time_start']
            if v < start:
                raise ValueError('valid_time_end must be after valid_time_start')
        return v


class ScraperResult(BaseModel):
    """
    Envelope returned by all scrapers.

    Contains typed records, error messages, and bot detection metadata.
    """
    model_config = ConfigDict(
        json_encoders={datetime: lambda v: v.isoformat()}
    )

    source: SourceType = SourceType.SKYSIGINT
    scraper_name: str = Field(
        description="Scraper identifier (e.g., 'faa_notam', 'nws_aviation')"
    )
    fetched_at: datetime = Field(
        description="When this scrape run started (UTC)"
    )
    records: list[NotamRecord | AircraftRecord | WeatherRecord] = Field(
        default_factory=list,
        description="Scraped records (typed by source)"
    )
    errors: list[str] = Field(
        default_factory=list,
        description="Error messages encountered during scrape"
    )
    detection_events: int = Field(
        default=0,
        ge=0,
        description="Number of bot detection events (CAPTCHA, blocks, rate limits)"
    )

    @property
    def success(self) -> bool:
        """Scrape succeeded if we got at least one record and no detection events."""
        return len(self.records) > 0 and self.detection_events == 0

    @property
    def record_count(self) -> int:
        """Total number of records scraped."""
        return len(self.records)
