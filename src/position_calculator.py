"""
Position Calculator — Otel fiyat pozisyonu hesaplama modulu.

Otel fiyatini rakip fiyatlariyla karsilastirarak pozisyon yuzdesi hesaplar.
"""

from datetime import datetime


def parse_date(date_str):
    """Tarih string'ini parse eder.

    Desteklenen formatlar:
    - YYYY-MM-DD (ISO 8601)
    - DD/MM/YYYY (Avrupa formati — Opera PMS)
    - MM/DD/YYYY (US formati)
    """
    # Try ISO format first, then DD/MM/YYYY (Opera PMS), then US format
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {date_str}")


def calculate_position(hotel_rate, competitor_rates):
    """Otelin rakipler arasindaki fiyat pozisyonunu hesaplar.

    Args:
        hotel_rate: Otelin fiyati (float)
        competitor_rates: Rakip fiyatlari listesi (list[float])

    Returns:
        float: Pozisyon yuzdesi (0-100). 100 = en pahali, 0 = en ucuz
    """
    if not competitor_rates:
        return 50.0  # No competitors, assume middle

    if hotel_rate is None:
        return None

    all_rates = sorted(competitor_rates + [hotel_rate])
    position = all_rates.index(hotel_rate)
    return round((position / (len(all_rates) - 1)) * 100, 2) if len(all_rates) > 1 else 50.0


def calculate_recommended_rate(hotel_rate, competitor_avg, target_position=85.0):
    """Hedef pozisyona gore onerilecek fiyati hesaplar.

    Args:
        hotel_rate: Mevcut otel fiyati
        competitor_avg: Rakip ortalama fiyati
        target_position: Hedef pozisyon yuzdesi (default: 85%)

    Returns:
        float: Onerilen fiyat
    """
    if hotel_rate is None or competitor_avg is None:
        return None

    # Target position 85% means we want to be at 85th percentile
    ratio = target_position / 100.0
    recommended = competitor_avg * ratio
    return round(recommended, 2)


def process_daily_rates(rates_data):
    """Gunluk fiyat verilerini isler ve pozisyon hesaplar.

    Args:
        rates_data: Liste of dict, her biri:
            - date: Tarih string'i
            - hotel_rate: Otel fiyati
            - competitor_rates: Rakip fiyatlari listesi

    Returns:
        Liste of dict with eklenen pozisyon ve oneri alanlari
    """
    results = []
    for entry in rates_data:
        date = parse_date(entry["date"])
        hotel_rate = entry["hotel_rate"]
        competitors = entry.get("competitor_rates", [])

        position = calculate_position(hotel_rate, competitors)
        comp_avg = sum(competitors) / len(competitors) if competitors else None
        recommended = calculate_recommended_rate(hotel_rate, comp_avg)

        results.append({
            "date": date.strftime("%Y-%m-%d"),
            "hotel_rate": hotel_rate,
            "position_pct": position,
            "competitor_avg": comp_avg,
            "recommended_rate": recommended,
        })

    return results
