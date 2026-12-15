from datetime import datetime, timedelta

TIPE_LAYANAN = ("regular", "express")
MINIMAL_KG = 2
BATAS_DISKON = 10
PERSEN_DISKON = 15

def jumlah_ditagih(jumlah, satuan):
    if satuan.lower() == "kg":
        return max(jumlah, MINIMAL_KG)
    return jumlah

def hitung_subtotal(details):
    return sum(item["subtotal"] for item in details)

def hitung_diskon(details):
    total_kg = sum(
        item["quantity"] for item in details if item["unit"].lower() == "kg"
    )
    if total_kg > BATAS_DISKON:
        return hitung_subtotal(details) * PERSEN_DISKON // 100
    return 0

def hitung_estimasi(details):
    jam = max((item["estimated_hours"] or 0 for item in details), default=0)
    if jam > 0:
        return datetime.now() + timedelta(hours=jam)
    return None