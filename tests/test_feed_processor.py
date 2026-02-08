"""Tests for feed_processor module."""

import pytest
from src.feed_processor import process_pms_feed, validate_date_range


class TestProcessPmsFeed:
    def test_valid_feed(self):
        feed = [
            {"date": "2026-02-08", "room_type": "Standard", "rate": 2500},
            {"date": "2026-02-09", "room_type": "Deluxe", "rate": 3500},
        ]
        result = process_pms_feed(feed)
        assert result["status"] == "SUCCESS"
        assert result["records_processed"] == 2

    def test_invalid_rate(self):
        feed = [
            {"date": "2026-02-08", "room_type": "Standard", "rate": -100},
        ]
        result = process_pms_feed(feed)
        assert result["status"] == "FAILED"
        assert result["records_processed"] == 0

    def test_missing_room_type(self):
        feed = [
            {"date": "2026-02-08", "rate": 2500},
        ]
        result = process_pms_feed(feed)
        assert result["status"] == "FAILED"

    def test_invalid_date_format(self):
        feed = [
            {"date": "2026.02.08", "room_type": "Standard", "rate": 2500},
        ]
        result = process_pms_feed(feed)
        assert result["status"] == "FAILED"
        assert "Unsupported date format" in result["errors"][0]

    def test_european_date_in_feed(self):
        """PMS Opera sends dates as DD/MM/YYYY."""
        feed = [
            {"date": "08/02/2026", "room_type": "Standard", "rate": 2500},
        ]
        result = process_pms_feed(feed)
        assert result["status"] == "SUCCESS"
        assert result["records_processed"] == 1


class TestValidateDateRange:
    def test_valid_range(self):
        start, end = validate_date_range("2026-02-01", "2026-02-28")
        assert start.month == 2
        assert end.day == 28

    def test_reversed_range(self):
        with pytest.raises(ValueError, match="before start"):
            validate_date_range("2026-03-01", "2026-02-01")

    def test_too_long_range(self):
        with pytest.raises(ValueError, match="exceeds 365"):
            validate_date_range("2025-01-01", "2027-01-01")
