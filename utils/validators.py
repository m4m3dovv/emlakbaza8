import re
from typing import Optional

def validate_phone(phone: str) -> bool:
    """Azərbaycan telefon nömrəsini yoxla"""
    phone = phone.strip().replace(" ", "").replace("-", "")
    if phone.startswith("+994"):
        phone = phone[4:]
    elif phone.startswith("994"):
        phone = phone[3:]
    if phone.startswith("0"):
        phone = phone[1:]
    return bool(re.match(r"^(\d{9})$", phone))

def format_phone(phone: str) -> str:
    """Telefonu standartlaşdır"""
    phone = phone.strip().replace(" ", "").replace("-", "")
    if phone.startswith("+994"):
        phone = phone[4:]
    elif phone.startswith("994"):
        phone = phone[3:]
    if phone.startswith("0"):
        phone = phone[1:]
    return f"+994{phone}" if len(phone) == 9 else phone

def validate_pin(pin: str) -> bool:
    """4 və ya 6 rəqəmli PIN"""
    pin = pin.strip()
    return len(pin) in (4, 6) and pin.isdigit()

def format_price(price: float) -> str:
    """Qiyməti gözəl formatda"""
    return f"{int(price):,}".replace(",", " ") + " AZN"

def format_area(area: float, unit: str = "m²") -> str:
    if area:
        return f"{area:.0f} {unit}"
    return ""
