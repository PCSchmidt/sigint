"""
test_scraper_schema.py
----------------------
Comprehensive tests for scraper_schema.py Pydantic models.

Gate 1 (v0.1.0) - Schema Lock test coverage.
"""

import pytest
from datetime import datetime, timedelta, UTC
from app.models.scraper_schema import (
    SourceType,
    NotamType,
    WeatherType,
    BaseRecord,
    NotamRecord,
    AircraftRecord,
    WeatherRecord,
    ScraperResult,
)


class TestEnums:
    """Test enum value constraints."""

    def test_source_type_values(self):
        assert SourceType.SKYSIGINT == "skysigint"
        assert SourceType.OPENSKY == "opensky"
        assert SourceType.ADSBEXCHANGE == "adsbexchange"
        assert SourceType.MANUAL == "manual"

    def test_notam_type_values(self):
        assert NotamType.NOTAM == "NOTAM"
        assert NotamType.TFR == "TFR"
        assert NotamType.FDC == "FDC"
        assert NotamType.INTERNATIONAL == "INTERNATIONAL"

    def test_weather_type_values(self):
        assert WeatherType.SIGMET == "SIGMET"
        assert WeatherType.AIRMET == "AIRMET"
        assert WeatherType.TAF == "TAF"
        assert WeatherType.METAR == "METAR"


class TestBaseRecord:
    """Test BaseRecord base class."""

    def test_base_record_minimal(self):
        """Test BaseRecord with required fields only."""
        now = datetime.now(UTC)
        record = BaseRecord(fetched_at=now)
        assert record.source == SourceType.SKYSIGINT  # default
        assert record.fetched_at == now
        assert record.raw_data is None

    def test_base_record_with_raw_data(self):
        """Test BaseRecord with optional raw_data."""
        now = datetime.now(UTC)
        raw = {"test": "data", "nested": {"key": "value"}}
        record = BaseRecord(fetched_at=now, raw_data=raw)
        assert record.raw_data == raw

    def test_base_record_json_encoding(self):
        """Test datetime serialization."""
        now = datetime.now(UTC)
        record = BaseRecord(fetched_at=now)
        data = record.model_dump(mode='json')
        assert isinstance(data['fetched_at'], str)  # ISO format


class TestNotamRecord:
    """Test NotamRecord validation."""

    def test_notam_record_valid(self):
        """Test valid NOTAM record."""
        now = datetime.now(UTC)
        notam = NotamRecord(
            notam_number="FDC 1/2345",
            facility="KORD",
            notam_type=NotamType.NOTAM,
            effective_start=now,
            effective_end=now + timedelta(hours=24),
            text="RUNWAY 10L/28R CLOSED",
            fetched_at=now,
        )
        assert notam.notam_number == "FDC 1/2345"
        assert notam.facility == "KORD"
        assert notam.notam_type == NotamType.NOTAM
        assert notam.text == "RUNWAY 10L/28R CLOSED"

    def test_notam_text_not_empty_validator(self):
        """Test text validator rejects empty strings."""
        now = datetime.now(UTC)
        with pytest.raises(ValueError, match="NOTAM text cannot be empty"):
            NotamRecord(
                notam_number="FDC 1/2345",
                effective_start=now,
                text="",  # Empty text
                fetched_at=now,
            )

    def test_notam_text_whitespace_only(self):
        """Test text validator rejects whitespace-only strings."""
        now = datetime.now(UTC)
        with pytest.raises(ValueError, match="NOTAM text cannot be empty"):
            NotamRecord(
                notam_number="FDC 1/2345",
                effective_start=now,
                text="   ",  # Whitespace only
                fetched_at=now,
            )

    def test_notam_text_strips_whitespace(self):
        """Test text validator strips leading/trailing whitespace."""
        now = datetime.now(UTC)
        notam = NotamRecord(
            notam_number="FDC 1/2345",
            effective_start=now,
            text="  RUNWAY CLOSED  ",
            fetched_at=now,
        )
        assert notam.text == "RUNWAY CLOSED"

    def test_notam_indefinite_end(self):
        """Test NOTAM with no expiration (effective_end=None)."""
        now = datetime.now(UTC)
        notam = NotamRecord(
            notam_number="FDC 1/2345",
            effective_start=now,
            effective_end=None,  # Indefinite
            text="NAVAID OUT OF SERVICE",
            fetched_at=now,
        )
        assert notam.effective_end is None

    def test_notam_tfr_type(self):
        """Test NOTAM with TFR type."""
        now = datetime.now(UTC)
        notam = NotamRecord(
            notam_number="!DCA 05/123",
            facility="DCA",
            notam_type=NotamType.TFR,
            effective_start=now,
            effective_end=now + timedelta(hours=6),
            text="TEMPORARY FLIGHT RESTRICTION",
            fetched_at=now,
        )
        assert notam.notam_type == NotamType.TFR


class TestAircraftRecord:
    """Test AircraftRecord validation."""

    def test_aircraft_record_valid(self):
        """Test valid aircraft registration."""
        now = datetime.now(UTC)
        aircraft = AircraftRecord(
            n_number="N12345",
            serial_number="12345",
            manufacturer="CESSNA",
            model="172",
            aircraft_type="Fixed Wing Single-Engine",
            owner_name="JOHN DOE",
            owner_city="CHICAGO",
            owner_state="IL",
            owner_zip="60601",
            registration_date=datetime(2020, 1, 15),
            expiration_date=datetime(2023, 1, 15),
            status="Valid",
            fetched_at=now,
        )
        assert aircraft.n_number == "N12345"
        assert aircraft.manufacturer == "CESSNA"
        assert aircraft.status == "Valid"

    def test_n_number_format_validator_uppercase(self):
        """Test N-Number validator normalizes to uppercase."""
        now = datetime.now(UTC)
        aircraft = AircraftRecord(
            n_number="n12345",  # lowercase
            fetched_at=now,
        )
        assert aircraft.n_number == "N12345"  # normalized to uppercase

    def test_n_number_format_validator_strips_whitespace(self):
        """Test N-Number validator strips whitespace."""
        now = datetime.now(UTC)
        aircraft = AircraftRecord(
            n_number="  N12345  ",
            fetched_at=now,
        )
        assert aircraft.n_number == "N12345"

    def test_n_number_format_validator_requires_n_prefix(self):
        """Test N-Number validator rejects numbers without N prefix."""
        now = datetime.now(UTC)
        with pytest.raises(ValueError, match='N-Number must start with "N"'):
            AircraftRecord(
                n_number="12345",  # Missing N prefix
                fetched_at=now,
            )

    def test_n_number_empty_string(self):
        """Test N-Number validator rejects empty strings."""
        now = datetime.now(UTC)
        with pytest.raises(ValueError, match="N-Number cannot be empty"):
            AircraftRecord(
                n_number="",
                fetched_at=now,
            )

    def test_aircraft_minimal_fields(self):
        """Test aircraft record with only required fields."""
        now = datetime.now(UTC)
        aircraft = AircraftRecord(
            n_number="N12345",
            fetched_at=now,
        )
        assert aircraft.n_number == "N12345"
        assert aircraft.serial_number is None
        assert aircraft.manufacturer is None
        assert aircraft.owner_name is None

    def test_owner_state_max_length(self):
        """Test owner_state has 2-character constraint."""
        now = datetime.now(UTC)
        aircraft = AircraftRecord(
            n_number="N12345",
            owner_state="IL",
            fetched_at=now,
        )
        assert aircraft.owner_state == "IL"


class TestWeatherRecord:
    """Test WeatherRecord validation."""

    def test_weather_record_valid(self):
        """Test valid weather record."""
        now = datetime.now(UTC)
        weather = WeatherRecord(
            weather_type=WeatherType.TAF,
            facility="KORD",
            valid_time_start=now,
            valid_time_end=now + timedelta(hours=24),
            text="TAF KORD 151730Z 1518/1624 ...",
            fetched_at=now,
        )
        assert weather.weather_type == WeatherType.TAF
        assert weather.facility == "KORD"
        assert weather.text == "TAF KORD 151730Z 1518/1624 ..."

    def test_weather_text_not_empty_validator(self):
        """Test text validator rejects empty strings."""
        now = datetime.now(UTC)
        with pytest.raises(ValueError, match="Weather text cannot be empty"):
            WeatherRecord(
                weather_type=WeatherType.METAR,
                valid_time_start=now,
                text="",
                fetched_at=now,
            )

    def test_weather_text_strips_whitespace(self):
        """Test text validator strips whitespace."""
        now = datetime.now(UTC)
        weather = WeatherRecord(
            weather_type=WeatherType.METAR,
            valid_time_start=now,
            text="  METAR KORD 151753Z ...  ",
            fetched_at=now,
        )
        assert weather.text == "METAR KORD 151753Z ..."

    def test_weather_end_after_start_validator_valid(self):
        """Test valid_time_end must be after valid_time_start."""
        now = datetime.now(UTC)
        with pytest.raises(ValueError, match="valid_time_end must be after valid_time_start"):
            WeatherRecord(
                weather_type=WeatherType.TAF,
                valid_time_start=now,
                valid_time_end=now - timedelta(hours=1),  # End before start
                text="TAF text",
                fetched_at=now,
            )

    def test_weather_indefinite_end(self):
        """Test weather record with no expiration."""
        now = datetime.now(UTC)
        weather = WeatherRecord(
            weather_type=WeatherType.SIGMET,
            valid_time_start=now,
            valid_time_end=None,
            text="SIGMET text",
            fetched_at=now,
        )
        assert weather.valid_time_end is None

    def test_weather_sigmet_type(self):
        """Test SIGMET weather type."""
        now = datetime.now(UTC)
        weather = WeatherRecord(
            weather_type=WeatherType.SIGMET,
            facility="KORD",
            valid_time_start=now,
            text="SIGMET NOVEMBER 1 VALID...",
            fetched_at=now,
        )
        assert weather.weather_type == WeatherType.SIGMET


class TestScraperResult:
    """Test ScraperResult envelope."""

    def test_scraper_result_empty(self):
        """Test ScraperResult with no records."""
        now = datetime.now(UTC)
        result = ScraperResult(
            scraper_name="faa_notam",
            fetched_at=now,
        )
        assert result.source == SourceType.SKYSIGINT  # default
        assert result.scraper_name == "faa_notam"
        assert result.records == []
        assert result.errors == []
        assert result.detection_events == 0

    def test_scraper_result_success_property(self):
        """Test success property logic."""
        now = datetime.now(UTC)
        notam = NotamRecord(
            notam_number="FDC 1/2345",
            effective_start=now,
            text="NOTAM text",
            fetched_at=now,
        )
        result = ScraperResult(
            scraper_name="faa_notam",
            fetched_at=now,
            records=[notam],
        )
        assert result.success is True  # Has records, no detection events

    def test_scraper_result_success_false_no_records(self):
        """Test success=False when no records."""
        now = datetime.now(UTC)
        result = ScraperResult(
            scraper_name="faa_notam",
            fetched_at=now,
            records=[],
        )
        assert result.success is False

    def test_scraper_result_success_false_detection_events(self):
        """Test success=False when detection events occurred."""
        now = datetime.now(UTC)
        notam = NotamRecord(
            notam_number="FDC 1/2345",
            effective_start=now,
            text="NOTAM text",
            fetched_at=now,
        )
        result = ScraperResult(
            scraper_name="faa_notam",
            fetched_at=now,
            records=[notam],
            detection_events=1,  # Bot detected
        )
        assert result.success is False

    def test_scraper_result_record_count_property(self):
        """Test record_count property."""
        now = datetime.now(UTC)
        notam1 = NotamRecord(
            notam_number="FDC 1/2345",
            effective_start=now,
            text="NOTAM 1",
            fetched_at=now,
        )
        notam2 = NotamRecord(
            notam_number="FDC 2/2345",
            effective_start=now,
            text="NOTAM 2",
            fetched_at=now,
        )
        result = ScraperResult(
            scraper_name="faa_notam",
            fetched_at=now,
            records=[notam1, notam2],
        )
        assert result.record_count == 2

    def test_scraper_result_with_errors(self):
        """Test ScraperResult with error messages."""
        now = datetime.now(UTC)
        result = ScraperResult(
            scraper_name="faa_notam",
            fetched_at=now,
            errors=["Connection timeout", "Retry failed"],
        )
        assert len(result.errors) == 2
        assert "Connection timeout" in result.errors

    def test_scraper_result_mixed_record_types(self):
        """Test ScraperResult with multiple record types."""
        now = datetime.now(UTC)
        notam = NotamRecord(
            notam_number="FDC 1/2345",
            effective_start=now,
            text="NOTAM text",
            fetched_at=now,
        )
        aircraft = AircraftRecord(
            n_number="N12345",
            fetched_at=now,
        )
        weather = WeatherRecord(
            weather_type=WeatherType.METAR,
            valid_time_start=now,
            text="METAR text",
            fetched_at=now,
        )
        result = ScraperResult(
            scraper_name="test_scraper",
            fetched_at=now,
            records=[notam, aircraft, weather],
        )
        assert result.record_count == 3
        assert isinstance(result.records[0], NotamRecord)
        assert isinstance(result.records[1], AircraftRecord)
        assert isinstance(result.records[2], WeatherRecord)

    def test_scraper_result_detection_events_ge_zero(self):
        """Test detection_events must be >= 0."""
        now = datetime.now(UTC)
        with pytest.raises(ValueError):
            ScraperResult(
                scraper_name="faa_notam",
                fetched_at=now,
                detection_events=-1,  # Invalid: negative
            )
