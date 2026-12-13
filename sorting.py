"""Sorting.

a) penjualan per cabang   -> sorted() bawaan Python
b) penjualan harian       -> insertion sort
c) supplier termurah      -> selection sort
d) karyawan jam kerja     -> bubble sort
e) inventory semua cabang -> merge sort

Semua fungsi sort mengembalikan list baru (data asli tidak diubah).
`key` = fungsi yang mengambil nilai pembanding, urutan selalu kecil -> besar.
"""

from data import karyawan, penjualan, produk, rp, supplier


def insertion_sort(data, key):
    """O(n^2), tapi cepat untuk data kecil/hampir urut. Stabil."""
    arr = list(data)
    for i in range(1, len(arr)):
        item = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) > key(item):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = item
    return arr

def selection_sort(data, key):
    """O(n^2) selalu, tapi jumlah tukar paling sedikit (maks n-1). Tidak stabil."""
    arr = list(data)
    for i in range(len(arr)):
        idx_min = i
        for j in range(i + 1, len(arr)):
            if key(arr[j]) < key(arr[idx_min]):
                idx_min = j
        arr[i], arr[idx_min] = arr[idx_min], arr[i]
    return arr


def bubble_sort(data, key):
    """O(n^2), paling mudah dipahami. Berhenti lebih awal kalau sudah urut. Stabil."""
    arr = list(data)
    n = len(arr)
    for i in range(n - 1):
        ada_tukar = False
        for j in range(n - 1 - i):
            if key(arr[j]) > key(arr[j + 1]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                ada_tukar = True
        if not ada_tukar:
            break
    return arr


def merge_sort(data, key):
    """O(n log n) selalu, cocok untuk data besar. Butuh memori tambahan. Stabil."""
    if len(data) <= 1:
        return list(data)
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key)
    kanan = merge_sort(data[tengah:], key)
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        if key(kiri[i]) <= key(kanan[j]):
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    return hasil + kiri[i:] + kanan[j:]


def _total_per(field, data=penjualan):
    totals = {}
    for t in data:
        totals[t[field]] = totals.get(t[field], 0) + t["total"]
    return [{field: k, "total": v} for k, v in totals.items()]


def penjualan_per_cabang():
    """a) terbesar -> terkecil."""
    return sorted(_total_per("cabang"), key=lambda r: r["total"], reverse=True)


def _arah(key, menurun):
    """Algoritma di atas selalu ascending; descending = key dinegatifkan (semua key di sini angka)."""
    return (lambda r: -key(r)) if menurun else key


def penjualan_harian(cabang=None, menurun=True):
    """b) total per hari, default terbesar di atas. cabang=None = seluruh cabang."""
    data = [t for t in penjualan if cabang in (None, t["cabang"])]
    return insertion_sort(_total_per("tanggal", data), key=_arah(lambda r: r["total"], menurun))


def penjualan_seluruh_cabang(menurun=True):
    """Semua transaksi dari seluruh cabang, default total terbesar di atas (merge sort, cocok untuk data besar)."""
    return merge_sort(penjualan, key=_arah(lambda t: t["total"], menurun))


def supplier_termurah(barang=None, menurun=False):
    """c) default harga beli termurah di atas. barang=None = semua barang."""
    data = [s for s in supplier if barang in (None, s["barang"])]
    return selection_sort(data, key=_arah(lambda s: s["harga_beli"], menurun))


def karyawan_jam_kerja(min_jam=0, max_jam=None, menurun=True):
    """d) default jam kerja terbanyak di atas, hanya yang jam kerjanya di antara min_jam dan max_jam."""
    rows = [
        {"id": kid, **k}
        for kid, k in karyawan.items()
        if k["jam_kerja"] >= min_jam and (max_jam is None or k["jam_kerja"] <= max_jam)
    ]
    return bubble_sort(rows, key=_arah(lambda k: k["jam_kerja"], menurun))


def inventory_semua_cabang(cabang=None, jenis=None, menurun=False):
    """e) default stok paling sedikit di atas = prioritas restock. None = tanpa filter."""
    rows = [
        {"produk": p["nama"], "jenis": p["jenis"], "cabang": c, "stok": s}
        for p in produk
        for c, s in p["stok"].items()
        if cabang in (None, c) and jenis in (None, p["jenis"])
    ]
    return merge_sort(rows, key=_arah(lambda r: r["stok"], menurun))


if __name__ == "__main__":
    print("a) Penjualan per cabang (sorted):")
    for r in penjualan_per_cabang():
        print(f"   {r['cabang']:<10} {rp(r['total']):>18}")

    print("\nb) Penjualan harian (insertion sort):")
    for r in penjualan_harian():
        print(f"   {r['tanggal']}  {rp(r['total']):>18}")

    print("\nc) Supplier termurah (selection sort):")
    for s in supplier_termurah():
        print(f"   {s['nama']:<26} {s['barang']:<18} {rp(s['harga_beli']):>16}")

    print("\nd) Karyawan berdasarkan jam kerja (bubble sort):")
    for k in karyawan_jam_kerja():
        print(f"   {k['nama']:<8} {k['cabang']:<10} {k['jam_kerja']} jam")

    print("\ne) Inventory semua cabang (merge sort):")
    for r in inventory_semua_cabang():
        print(f"   {r['produk']:<18} {r['cabang']:<10} stok {r['stok']}")

    # self-check: hasil tiap algoritma harus sama dengan sorted() bawaan
    import random

    for _ in range(200):
        acak = [random.randint(-50, 50) for _ in range(random.randint(0, 30))]
        for fungsi in (insertion_sort, selection_sort, bubble_sort, merge_sort):
            assert fungsi(acak, key=lambda x: x) == sorted(acak), fungsi.__name__
    print("\nSelf-check sorting: OK")
