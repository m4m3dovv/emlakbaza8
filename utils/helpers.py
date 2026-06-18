import uuid
from datetime import datetime
import pytz

BAKU_TZ = pytz.timezone("Asia/Baku")


def generate_uuid() -> str:
    """Unikal UUID4 string qaytarır."""
    return str(uuid.uuid4())


def get_current_time() -> datetime:
    """Bakı vaxtında cari zamanı qaytarır (timezone-aware)."""
    return datetime.now(BAKU_TZ)


def get_utc_now() -> datetime:
    """UTC-də cari zamanı qaytarır."""
    return datetime.utcnow()


def format_datetime(dt: datetime, fmt: str = "%d.%m.%Y %H:%M") -> str:
    """Datetime-i oxunaqlı formata çevirir."""
    if dt is None:
        return "—"
    if dt.tzinfo is None:
        dt = pytz.utc.localize(dt).astimezone(BAKU_TZ)
    return dt.strftime(fmt)


def truncate(text: str, max_len: int = 100) -> str:
    """Uzun mətni kəsir."""
    if not text:
        return ""
    return text if len(text) <= max_len else text[:max_len - 1] + "…"
