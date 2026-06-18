import hashlib
from typing import Optional

def generate_duplicate_hash(phone: str, address: str, area: Optional[float] = None) -> str:
    """Duplikat aşkarlama üçün hash yaradır"""
    data = f"{phone.lower().strip()}|{address.lower().strip()}"
    if area:
        data += f"|{area}"
    return hashlib.sha256(data.encode()).hexdigest()[:64]

def check_duplicate(existing_hashes: list[str], new_hash: str) -> bool:
    return new_hash in existing_hashes
