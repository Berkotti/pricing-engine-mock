"""Tests for position_calculator module."""

import pytest
from src.position_calculator import (
    parse_date,
    calculate_position,
    calculate_recommended_rate,
    process_daily_rates,
)


class TestParseDate:
    def test_iso_format(self):
        result = parse_date("2026-02-08")
        assert result.year == 2026
        assert result.month == 2
        assert result.day == 8

    def test_european_format(self):
        result = parse_date("08/02/2026")
        assert result.year == 2026
        assert result.month == 2
        assert result.day == 8

    def test_us_format(self):
        result = parse_date("02/08/2026")
        assert result.year == 2026
        assert result.month == 8  # US format: month first
        assert result.day == 2

    def test_invalid_format(self):
        with pytest.raises(ValueError):
            parse_date("2026.02.08")


class TestCalculatePosition:
    def test_middle_position(self):
        result = calculate_position(3000, [2000, 4000])
        assert result == 50.0

    def test_lowest_position(self):
        result = calculate_position(1000, [2000, 3000, 4000])
        assert result == 0.0

    def test_highest_position(self):
        result = calculate_position(5000, [2000, 3000, 4000])
        assert result == 100.0

    def test_no_competitors(self):
        result = calculate_position(3000, [])
        assert result == 50.0

    def test_none_rate(self):
        result = calculate_position(None, [2000, 3000])
        assert result is None

    def test_below_all_competitors(self):
        """Hotel rate below all competitors should give position near 0."""
        result = calculate_position(1500, [2000, 2500, 3000, 3500])
        assert result == 0.0


class TestCalculateRecommendedRate:
    def test_standard_recommendation(self):
        result = calculate_recommended_rate(2500, 3000, target_position=85.0)
        assert result == 2550.0  # 3000 * 0.85

    def test_none_hotel_rate(self):
        result = calculate_recommended_rate(None, 3000)
        assert result is None

    def test_none_competitor_avg(self):
        result = calculate_recommended_rate(2500, None)
        assert result is None


class TestProcessDailyRates:
    def test_basic_processing(self):
        data = [
            {
                "date": "2026-02-08",
                "hotel_rate": 2500,
                "competitor_rates": [2000, 3000, 3500],
            }
        ]
        results = process_daily_rates(data)
        assert len(results) == 1
        assert results[0]["date"] == "2026-02-08"
        assert results[0]["position_pct"] is not None
        assert results[0]["recommended_rate"] is not None

    def test_european_date_format(self):
        """PMS systems often send dates in DD/MM/YYYY format."""
        data = [
            {
                "date": "08/02/2026",
                "hotel_rate": 2500,
                "competitor_rates": [2000, 3000],
            }
        ]
        results = process_daily_rates(data)
        assert results[0]["date"] == "2026-02-08"
