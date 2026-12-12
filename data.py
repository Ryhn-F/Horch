"""Data dealer Horch, dibaca dari data.json (file JSON dipakai sebagai database).

Semua bagian dan app.py mengimpor list/dict di bawah. Setelah mengubah data, panggil simpan().
shortcut: tidak aman untuk banyak user yang membeli bersamaan, ganti ke SQLite kalau dipakai sungguhan.
"""
import json
from pathlib import Path

DB = Path(__file__).with_name("data.json")

with DB.open(encoding="utf-8") as f:
    _db = json.load(f)

cabang = _db["cabang"]          # dict: nama cabang -> info
produk = _db["produk"]          # list: stok disimpan per cabang
karyawan = _db["karyawan"]      # dict: id karyawan -> data
supplier = _db["supplier"]      # list supplier / pemasok
penjualan = _db["penjualan"]    # list transaksi


def simpan():
    """Tulis semua data kembali ke data.json."""
    tmp = DB.with_suffix(".tmp")
    tmp.write_text(json.dumps(_db, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(DB)  # tulis ke file sementara dulu, supaya data.json tidak rusak kalau program mati di tengah jalan


def rp(angka):
    """Format angka jadi Rupiah, contoh 1500000 -> Rp1.500.000"""
    return f"Rp{angka:,.0f}".replace(",", ".")
