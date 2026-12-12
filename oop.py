"""Bagian 4 - OOP.

a) Encapsulation  -> Transaksi (atribut private + getter/setter)
b) Class & Object -> Karyawan dan objek-objeknya
c) Method         -> Produk.update_stock() dan Produk.check_availability()
d) Inheritance    -> Karyawan -> Manager, Sales  |  Produk -> Mobil, SparePart
e) Polymorphism   -> generate_report() di Finance, HRM, Production
                     (+ check_availability() beda di Mobil dan SparePart)
"""

from datetime import date

import algoritma as algo
import data
import sorting as sorting
from data import cabang as data_cabang
from data import karyawan as data_karyawan
from data import penjualan as data_penjualan
from data import produk as data_produk
from data import rp, supplier


# ---------- a) Encapsulation ----------
class Transaksi:
    STATUS_VALID = ("pending", "lunas", "batal")

    def __init__(self, id_transaksi, nama, no_telp, produk, karyawan, cabang, jumlah=1):
        self.__id = id_transaksi
        self.__nama = nama
        self.set_no_telp(no_telp)
        self.__produk = produk
        self.__karyawan = karyawan
        self.__cabang = cabang
        self.__jumlah = jumlah
        self.__total = produk.harga * jumlah
        self.__tanggal = date.today().isoformat()
        self.__status = "pending"

    # getter
    def get_id(self):
        return self.__id

    def get_nama(self):
        return self.__nama

    def get_no_telp(self):
        return self.__no_telp

    def get_total(self):
        return self.__total

    def get_status(self):
        return self.__status

    # setter (dengan validasi)
    def set_no_telp(self, no_telp):
        if not (no_telp.isdigit() and 10 <= len(no_telp) <= 13):
            raise ValueError("No. telp harus 10-13 digit angka")
        self.__no_telp = no_telp

    def set_status(self, status):
        if status not in self.STATUS_VALID:
            raise ValueError(f"Status harus salah satu dari {self.STATUS_VALID}")
        self.__status = status

    def to_dict(self):
        return {
            "id": self.__id,
            "tanggal": self.__tanggal,
            "nama": self.__nama,
            "no_telp": self.__no_telp,
            "produk_id": self.__produk.id,
            "karyawan_id": self.__karyawan.id,
            "cabang": self.__cabang,
            "jumlah": self.__jumlah,
            "total": self.__total,
        }


# ---------- c) Method + d/e) Inheritance & Polymorphism produk ----------
class Produk:
    def __init__(self, id_produk, nama, harga, stok):
        self.id = id_produk
        self.nama = nama
        self.harga = harga
        self.stok = stok  # dict yang sama dengan data.py, supaya sorting & laporan ikut ter-update

    def check_availability(self, cabang, jumlah=1):
        return self.stok.get(cabang, 0) >= jumlah

    def update_stock(self, cabang, jumlah):
        """jumlah positif = restock dari supplier, negatif = terjual."""
        baru = self.stok.get(cabang, 0) + jumlah
        if baru < 0:
            raise ValueError(f"Stok {self.nama} di {cabang} tidak cukup")
        self.stok[cabang] = baru


class Mobil(Produk):
    def check_availability(self, cabang, jumlah=1):
        # mobil dijual 1 unit per transaksi (STNK atas nama satu pembeli)
        return jumlah == 1 and super().check_availability(cabang, jumlah)


class SparePart(Produk):
    STOK_CADANGAN = 5

    def check_availability(self, cabang, jumlah=1):
        # sisakan stok cadangan untuk kebutuhan servis bengkel
        return self.stok.get(cabang, 0) - jumlah >= self.STOK_CADANGAN


# ---------- b) Class & Object + d) Inheritance karyawan ----------
class Karyawan:
    GAJI_POKOK = 6_000_000

    def __init__(self, id_karyawan, nama, cabang, jam_kerja, status_gaji):
        self.id = id_karyawan
        self.nama = nama
        self.cabang = cabang
        self.jam_kerja = jam_kerja
        self.status_gaji = status_gaji

    def hitung_gaji(self):
        return self.GAJI_POKOK

    def jabatan(self):
        return type(self).__name__

    def to_dict(self):
        return {
            "id": self.id,
            "nama": self.nama,
            "jabatan": self.jabatan(),
            "cabang": self.cabang,
            "jam_kerja": self.jam_kerja,
            "gaji": self.hitung_gaji(),
            "status_gaji": self.status_gaji,
        }


class Manager(Karyawan):
    GAJI_POKOK = 15_000_000
    TUNJANGAN = 3_000_000

    def hitung_gaji(self):
        return self.GAJI_POKOK + self.TUNJANGAN


class Sales(Karyawan):
    def hitung_gaji(self):
        return self.GAJI_POKOK + algo.hitung_komisi(self.id)


# ---------- e) Polymorphism laporan ----------
# Setiap generate_report() mengembalikan bentuk yang sama: judul, ringkasan, baris (list of dict).
class Laporan:
    def generate_report(self, cabang=None, menurun=True):
        """cabang=None berarti seluruh cabang. menurun=False = ascending."""
        raise NotImplementedError


class Finance(Laporan):
    def generate_report(self, cabang=None, menurun=True):
        data = [t for t in data_penjualan if cabang in (None, t["cabang"])]
        total = sum(t["total"] for t in data)
        hari_ini = algo.total_penjualan_harian(date.today().isoformat(), data)
        ringkasan = [
            f"Total penjualan: {rp(total)}",
            f"Jumlah transaksi: {len(data)}",
            f"Penjualan hari ini: {rp(hari_ini)}",
        ]
        if cabang is None:
            peringkat = ", ".join(
                f"{r['cabang']} {rp(r['total'])}" for r in sorting.penjualan_per_cabang()
            )
            ringkasan.append(f"Peringkat cabang (sorted): {peringkat}")
            ringkasan.append("Tabel: transaksi seluruh cabang, merge sort berdasarkan total")
            baris = sorting.penjualan_seluruh_cabang(menurun)
        else:
            ringkasan.append("Tabel: penjualan harian, insertion sort berdasarkan total")
            baris = sorting.penjualan_harian(cabang, menurun)
        return {
            "judul": f"Laporan Keuangan – {cabang or 'Seluruh cabang'}",
            "ringkasan": ringkasan,
            "baris": baris,
        }


class HRM(Laporan):
    def generate_report(self, cabang=None, menurun=True):
        baris = [k.to_dict() for k in karyawan.values() if cabang in (None, k.cabang)]
        baris = sorting.bubble_sort(baris, key=sorting._arah(lambda k: k["gaji"], menurun))
        belum = [k["nama"] for k in baris if k["status_gaji"] == "belum dibayar"]
        return {
            "judul": f"Laporan SDM – {cabang or 'Seluruh cabang'}",
            "ringkasan": [
                f"Jumlah karyawan: {len(baris)}",
                f"Gaji belum dibayar: {', '.join(belum) or '-'}",
            ],
            "baris": baris,
        }


class Production(Laporan):
    """Untuk dealer, 'produksi' = gudang/inventory dan pasokan dari supplier."""

    def generate_report(self, cabang=None, menurun=True):
        belum_lunas = [s["nama"] for s in supplier if s["status_bayar"] != "lunas"]
        return {
            "judul": f"Laporan Inventory – {cabang or 'Seluruh cabang'}",
            "ringkasan": [f"Supplier belum lunas: {', '.join(belum_lunas) or '-'}"],
            "baris": sorting.merge_sort(
                [r for r in algo.stok_minimum() if cabang in (None, r["cabang"])],
                key=sorting._arah(lambda r: r["stok"], menurun),
            ),
        }


# ---------- Objek-objek ----------
produk = {
    p["id"]: (Mobil if p["jenis"] == "mobil" else SparePart)(
        p["id"], p["nama"], p["harga"], p["stok"]
    )
    for p in data_produk
}
karyawan = {
    kid: (Manager if k["jabatan"] == "Manager" else Sales)(
        kid, k["nama"], k["cabang"], k["jam_kerja"], k["status_gaji"]
    )
    for kid, k in data_karyawan.items()
}
laporan = {"finance": Finance(), "hrm": HRM(), "production": Production()}


def beli(nama, no_telp, produk_id, karyawan_id, cabang, jumlah=1):
    """Proses pembelian lengkap. Raise ValueError kalau input tidak valid."""
    if not nama.strip():
        raise ValueError("Nama wajib diisi")
    if jumlah < 1:
        raise ValueError("Jumlah minimal 1")
    if cabang not in data_cabang:
        raise ValueError("Cabang tidak ditemukan")
    p = produk.get(produk_id)
    if p is None:
        raise ValueError("Produk tidak ditemukan")
    k = karyawan.get(karyawan_id)
    if k is None or k.cabang != cabang:
        raise ValueError("Karyawan tidak ada di cabang ini")
    if not p.check_availability(cabang, jumlah):
        raise ValueError(f"{p.nama} tidak tersedia di {cabang} untuk jumlah {jumlah}")

    trx = Transaksi(
        f"T{len(data_penjualan) + 1:03d}", nama.strip(), no_telp, p, k, cabang, jumlah
    )
    p.update_stock(cabang, -jumlah)
    trx.set_status("lunas")
    data_penjualan.append(trx.to_dict())
    data.simpan()
    return trx


if __name__ == "__main__":
    data.simpan = lambda: (
        None
    )  # demo di bawah tidak boleh menambah transaksi palsu ke data.json

    print("b) Objek karyawan:")
    for k in karyawan.values():
        print(
            f"   {k.nama:<7} {k.jabatan():<8} {k.cabang:<9} gaji {rp(k.hitung_gaji())}"
        )

    print("\na) Encapsulation:")
    trx = beli("Nadia", "081211223344", "M03", "K02", "Jakarta")
    print(
        f"   {trx.get_id()} {trx.get_nama()} total {rp(trx.get_total())} status {trx.get_status()}"
    )
    try:
        print(trx.__total)
    except AttributeError:
        print("   trx.__total tidak bisa diakses langsung -> harus lewat get_total()")

    print("\nc) & polymorphism check_availability:")
    print(
        "   Mobil M03 Jakarta 1 unit :", produk["M03"].check_availability("Jakarta", 1)
    )
    print(
        "   Mobil M03 Jakarta 2 unit :", produk["M03"].check_availability("Jakarta", 2)
    )
    print(
        "   SparePart S02 Bandung 3  :",
        produk["S02"].check_availability("Bandung", 3),
        "(stok 8, cadangan 5)",
    )
    print(
        "   SparePart S02 Bandung 4  :", produk["S02"].check_availability("Bandung", 4)
    )

    print("\ne) Polymorphism generate_report():")
    for lap in laporan.values():
        hasil = lap.generate_report()
        print(f"   [{hasil['judul']}] " + " | ".join(hasil["ringkasan"]))

    # self-check
    stok_awal = produk["M03"].stok["Jakarta"]
    for salah in [("", "081211223344"), ("Ani", "12ab"), ("Ani", "0812")]:
        try:
            beli(salah[0], salah[1], "M03", "K02", "Jakarta")
            raise AssertionError("seharusnya gagal")
        except ValueError:
            pass
    assert produk["M03"].stok["Jakarta"] == stok_awal, (
        "stok tidak boleh berubah kalau transaksi gagal"
    )
    assert isinstance(karyawan["K01"], Manager) and isinstance(karyawan["K02"], Sales)
    print("\nSelf-check OOP: OK")
