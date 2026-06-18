from typing import Optional

def calculate_per_m2(qiymet: float, umumi_sahe: Optional[float]) -> Optional[float]:
    """1 m² qiyməti hesablayır"""
    if qiymet and umumi_sahe and umumi_sahe > 0:
        return round(qiymet / umumi_sahe, 2)
    return None

def calculate_per_sot(qiymet: float, sot_sahe: Optional[float]) -> Optional[float]:
    """1 sot qiyməti hesablayır"""
    if qiymet and sot_sahe and sot_sahe > 0:
        return round(qiymet / sot_sahe, 2)
    return None

def calculate_hektar_to_sot(hektar: Optional[float]) -> Optional[float]:
    if hektar:
        return round(hektar * 100, 2)
    return None
