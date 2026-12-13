"""algoritma sederhana untuk dealer Horch."""

from data import karyawan, penjualan, produk, rp


def total_penjualan_harian(tanggal, data=penjualan):
    """jumlahkan total semua transaksi pada satu tanggal .

    Dipakai di header aplikasi ("Penjualan hari ini") dan laporan Finance.
    """
    total = 0
    for t in data:
        if t["tanggal"] == tanggal:
            total += t["total"]
    return total


def stok_minimum(batas_mobil=1, batas_sparepart=10, data=produk):
    """cari produk per cabang yang stoknya <= batas -> perlu restock.

    Dipakai di header aplikasi ("Perlu restock") dan laporan Production.
    """
    perlu_restock = []
    for p in data:
        batas = batas_mobil if p["jenis"] == "mobil" else batas_sparepart
        for nama_cabang, jumlah in p["stok"].items():
            if jumlah <= batas:
                perlu_restock.append(
                    {
                        "produk": p["nama"],
                        "cabang": nama_cabang,
                        "stok": jumlah,
                        "batas": batas,
                    }
                )
    return perlu_restock


def hitung_komisi(karyawan_id, persen=0.01, data=penjualan):
    """komisi sales = persen x total penjualan yang dia layani.

    Dipakai di Sales.hitung_gaji() (oop.py): gaji = gaji pokok + komisi.
    """
    total = 0
    for t in data:
        if t["karyawan_id"] == karyawan_id:
            total += t["total"]
    return total * persen


if __name__ == "__main__":
    print("Total penjualan 2026-12-05:", rp(total_penjualan_harian("2026-12-05")))

    print("\nProduk perlu restock:")
    for r in stok_minimum():
        print(
            f"- {r['produk']} di {r['cabang']}: stok {r['stok']} (batas {r['batas']})"
        )

    print("\nKomisi sales (1%):")
    for kid, k in karyawan.items():
        if k["jabatan"] == "Sales":
            print(f"- {k['nama']}: {rp(hitung_komisi(kid))}")

    # self-check pakai data contoh tetap, karena data.json berubah setiap ada transaksi
    contoh = [
        {"tanggal": "2026-12-05", "karyawan_id": "K07", "total": 100},
        {"tanggal": "2026-12-05", "karyawan_id": "K02", "total": 50},
        {"tanggal": "2026-12-04", "karyawan_id": "K07", "total": 10},
    ]
    assert total_penjualan_harian("2026-12-05", contoh) == 150
    assert total_penjualan_harian("1999-01-01", contoh) == 0
    assert hitung_komisi("K07", 0.5, contoh) == 55
    stok = [
        {"nama": "A", "jenis": "mobil", "stok": {"Jakarta": 1, "Bandung": 2}},
        {"nama": "B", "jenis": "sparepart", "stok": {"Jakarta": 10, "Bandung": 11}},
    ]
    assert [(r["produk"], r["cabang"]) for r in stok_minimum(data=stok)] == [
        ("A", "Jakarta"),
        ("B", "Jakarta"),
    ]
    print("\nSelf-check algoritma.py: OK")
