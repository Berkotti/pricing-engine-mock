"""
Feed Processor — PMS'ten gelen veri akislarini isler.

PMS verilerini parse eder, donusturur ve veritabanina yazar.
"""

from datetime import datetime
from src.position_calculator import parse_date


def process_pms_feed(feed_data):
    """PMS'ten gelen rezervasyon verilerini isler.

    Args:
        feed_data: Liste of dict, her biri bir PMS kaydi:
            - date: Tarih string'i
            - room_type: Oda tipi
            - rate: Fiyat
            - guest_count: Misafir sayisi

    Returns:
        dict: Islenen kayit sayisi ve hata bilgisi
    """
    processed = 0
    errors = []

    for i, record in enumerate(feed_data, 1):
        try:
            # Parse the date from PMS feed
            date = parse_date(record["date"])

            # Validate rate
            rate = float(record.get("rate", 0))
            if rate <= 0:
                errors.append(f"Line {i}: Invalid rate {rate}")
                continue

            # Validate room type
            if not record.get("room_type"):
                errors.append(f"Line {i}: Missing room_type")
                continue

            processed += 1

        except ValueError as e:
            errors.append(f"Line {i}: {str(e)}")
        except Exception as e:
            errors.append(f"Line {i}: Unexpected error: {str(e)}")

    return {
        "status": "SUCCESS" if not errors else "FAILED",
        "records_processed": processed,
        "errors": errors,
        "total_records": len(feed_data),
    }


def validate_date_range(start_date_str, end_date_str):
    """Tarih araligini dogrular.

    Args:
        start_date_str: Baslangic tarihi string'i
        end_date_str: Bitis tarihi string'i

    Returns:
        tuple: (start_date, end_date) datetime nesneleri

    Raises:
        ValueError: Gecersiz tarih veya aralik
    """
    start = parse_date(start_date_str)
    end = parse_date(end_date_str)

    if end < start:
        raise ValueError(f"End date {end} is before start date {start}")

    if (end - start).days > 365:
        raise ValueError("Date range exceeds 365 days")

    return start, end
