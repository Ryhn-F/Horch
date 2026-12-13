"""Aplikasi utama dealer Horch (user input & loop).

    python main.py        -> aplikasi tkinter

Semua logika diambil dari algoritma.py dan oop.py. File ini hanya mengurus input dan tampilan.
"""

import sys
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

import algoritma as algo
import oop
import sorting
from data import cabang, penjualan, rp, supplier

# Pilihan pertama tiap filter berarti "tanpa filter"
SEMUA_CABANG, SEMUA_BARANG, SEMUA_JENIS = "Seluruh cabang", "Semua barang", "Semua jenis"
JAM_KERJA = {  # label -> (min_jam, max_jam)
    "Semua jam kerja": (0, None),
    "50 jam ke atas (lembur)": (50, None),
    "40–49 jam": (40, 49),
    "Di bawah 40 jam": (0, 39),
}


NAIK, TURUN = "Ascending (kecil → besar)", "Descending (besar → kecil)"


def atau_none(nilai, semua):
    return None if nilai == semua else nilai


def data_karyawan(rentang, menurun=True):
    """Karyawan dalam rentang jam kerja, diurutkan dengan bubble sort (sorting.py)."""
    min_jam, max_jam = JAM_KERJA[rentang]
    rows = sorting.karyawan_jam_kerja(min_jam, max_jam, menurun)
    return [oop.karyawan[r["id"]].to_dict() for r in rows]


KOLOM_UANG = ("harga", "harga_beli", "total", "gaji")
KOLOM_LEBAR = ("nama", "produk", "alamat", "barang")


def fmt(kolom, nilai):
    return rp(nilai) if kolom in KOLOM_UANG else str(nilai)


def ambil_id(pilihan):
    """'M01 – Horch Sedan S1' -> 'M01'"""
    return pilihan.split(" – ")[0]


# ---------- data untuk ditampilkan (dipakai GUI dan CLI) ----------
def baris_produk():
    """Loop list: setiap produk beserta stok per cabang."""
    rows = []
    for p in oop.produk.values():
        rows.append(
            {
                "id": p.id,
                "nama": p.nama,
                "jenis": type(p).__name__,
                "harga": p.harga,
                **p.stok,
            }
        )
    return rows


def baris_cabang():
    """Loop dictionary: semua cabang."""
    rows = []
    for nama, info in cabang.items():
        rows.append({"cabang": nama, "alamat": info["alamat"], "telp": info["telp"]})
    return rows


def cek_supplier():
    """Loop list: status pembayaran tiap supplier."""
    rows = []
    for s in supplier:
        rows.append(
            {
                "nama": s["nama"],
                "barang": s["barang"],
                "harga_beli": s["harga_beli"],
                "status_bayar": s["status_bayar"],
            }
        )
    return rows


def karyawan_belum_dibayar():
    """Loop dictionary: karyawan yang gajinya belum dibayar."""
    hasil = []
    for kid, k in oop.karyawan.items():
        if k.status_gaji == "belum dibayar":
            hasil.append(k.to_dict())
    return hasil

# ---------- versi terminal ----------
def cetak(rows):
    if not rows:
        print("(tidak ada data)")
        return
    kolom = list(rows[0])
    teks = [[fmt(k, r[k]) for k in kolom] for r in rows]
    lebar = [max(len(k), *(len(t[i]) for t in teks)) for i, k in enumerate(kolom)]
    print("\n" + "  ".join(k.upper().ljust(w) for k, w in zip(kolom, lebar)))
    for t in teks:
        print("  ".join(v.ljust(w) for v, w in zip(t, lebar)))


def cli_beli():
    nama = input("\nNama pembeli: ").strip()
    while not nama:
        nama = input("Nama tidak boleh kosong: ").strip()

    no_telp = input("No. telp: ").strip()
    while not (no_telp.isdigit() and 10 <= len(no_telp) <= 13):
        no_telp = input("No. telp harus 10-13 digit angka: ").strip()

    cetak(baris_cabang())
    nama_cabang = input("Cabang: ").strip().title()
    if nama_cabang not in cabang:
        print("Cabang tidak ditemukan.")
        return

    cetak(baris_produk())
    p = oop.produk.get(input("ID produk: ").strip().upper())
    if p is None:
        print("Produk tidak ditemukan.")
        return
    if not p.check_availability(nama_cabang):
        print(f"Stok {p.nama} di {nama_cabang} tidak tersedia.")
        return

    cetak([k.to_dict() for k in oop.karyawan.values() if k.cabang == nama_cabang])
    karyawan_id = input("ID karyawan yang melayani: ").strip().upper()
    try:
        trx = oop.beli(nama, no_telp, p.id, karyawan_id, nama_cabang)
    except ValueError as e:
        print("Transaksi gagal:", e)
        return
    print(
        f"\nTransaksi {trx.get_id()} berhasil: {nama} membeli {p.nama} seharga {rp(trx.get_total())}."
    )


# ---------- versi tkinter ----------
NAVY, NAVY_2, ORANGE, ORANGE_2 = "#14213d", "#22335c", "#fca311", "#e08e00"
BG, GARIS, MERAH, MERAH_BG = "#f4f4f2", "#e5e5e5", "#b3261e", "#fdecea"
FONT = "Segoe UI"


def isi_tabel(tree, rows, tandai=lambda r: False):
    """Isi Treeview dari list of dict. Baris yang memenuhi `tandai` diberi warna merah."""
    tree.delete(*tree.get_children())
    kolom = list(rows[0]) if rows else []
    tree["columns"] = kolom
    for k in kolom:
        angka = isinstance(rows[0][k], (int, float))
        judul = k.upper() if len(k) <= 2 else k.replace("_", " ").title()
        tree.heading(k, text=judul, anchor="e" if angka else "w")
        lebar = (
            60
            if len(k) <= 2
            else 170
            if k in KOLOM_LEBAR
            else 140
            if k in KOLOM_UANG
            else 90
        )
        tree.column(k, anchor="e" if angka else "w", width=lebar, minwidth=60)
    for i, r in enumerate(rows):
        tag = "tandai" if tandai(r) else ("ganjil" if i % 2 else "")
        tree.insert(
            "", "end", values=[fmt(k, r[k]) for k in kolom], tags=(tag,) if tag else ()
        )

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Horch – Dealer Mobil & Spare Part")
        self.geometry("1180x760")
        self.minsize(980, 600)
        self.configure(bg=BG)
        self._gaya()
        self._header()

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=16, pady=(12, 16))
        self._tab_beli(self._tab(tabs, "Beli"))
        self._tab_laporan(self._tab(tabs, "Laporan"))
        self._tab_inventory(self._tab(tabs, "Inventory"))
        self._tab_karyawan(self._tab(tabs, "Karyawan"))
        self._tab_supplier(self._tab(tabs, "Supplier"))
        self._tab_cabang(self._tab(tabs, "Cabang"))
        self._tab_riwayat(self._tab(tabs, "Riwayat Transaksi"))
        self.segarkan()

    # ----- tampilan umum -----
    def _gaya(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=(FONT, 10), background=BG, foreground="#1d1d1f")
        s.configure("Tab.TFrame", background=BG)
        s.configure("Kartu.TFrame", background="white")
        s.configure("Kartu.TLabel", background="white")
        s.configure("Pelan.TLabel", background="white", foreground="#666")
        s.configure(
            "Judul.TLabel", background="white", foreground=NAVY, font=(FONT, 13, "bold")
        )
        s.configure(
            "Total.TLabel", background="white", foreground=NAVY, font=(FONT, 14, "bold")
        )
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure(
            "TNotebook.Tab",
            background="#e4e4e0",
            foreground=NAVY,
            padding=(16, 8),
            font=(FONT, 10, "bold"),
        )
        s.map(
            "TNotebook.Tab",
            background=[("selected", "white")],
            foreground=[("selected", NAVY)],
        )
        s.configure(
            "Treeview",
            rowheight=30,
            background="white",
            fieldbackground="white",
            bordercolor=GARIS,
        )
        s.configure(
            "Treeview.Heading",
            background=NAVY,
            foreground="white",
            font=(FONT, 10, "bold"),
            relief="flat",
            padding=(8, 6),
        )
        s.map("Treeview.Heading", background=[("active", NAVY_2)])
        s.map(
            "Treeview",
            background=[("selected", ORANGE)],
            foreground=[("selected", NAVY)],
        )
        s.configure(
            "Aksen.TButton",
            background=ORANGE,
            foreground=NAVY,
            font=(FONT, 10, "bold"),
            padding=(16, 9),
            borderwidth=0,
        )
        s.map("Aksen.TButton", background=[("active", ORANGE_2), ("pressed", ORANGE_2)])
        s.configure(
            "Pilih.TButton",
            background="#e4e4e0",
            foreground=NAVY,
            font=(FONT, 10, "bold"),
            padding=(14, 7),
            borderwidth=0,
        )
        s.map("Pilih.TButton", background=[("active", "#d6d6d0")])
        s.configure("TEntry", padding=6)
        s.configure("TSpinbox", padding=6)
        s.configure("TCombobox", padding=5)
        s.map(
            "TCombobox",
            fieldbackground=[("readonly", "white")],
            selectbackground=[("readonly", "white")],
            selectforeground=[("readonly", "#1d1d1f")],
        )

    def _header(self):
        bar = tk.Frame(self, bg=NAVY, padx=24, pady=14)
        bar.pack(fill="x")
        tk.Label(
            bar, text="H O R C H", bg=NAVY, fg="white", font=(FONT, 20, "bold")
        ).pack(side="left")
        tk.Label(
            bar,
            text="   Dealer Mobil & Spare Part",
            bg=NAVY,
            fg=ORANGE,
            font=(FONT, 11),
        ).pack(side="left", pady=(8, 0))
        self.lbl_ringkas = tk.Label(
            bar, bg=NAVY, fg="white", font=(FONT, 10), justify="right"
        )
        self.lbl_ringkas.pack(side="right")

        def _tab(self, tabs, judul):
        f = ttk.Frame(tabs, style="Tab.TFrame", padding=12)
        tabs.add(f, text=judul)
        return f

    def _kartu(self, parent, judul, **pack):
        f = ttk.Frame(parent, style="Kartu.TFrame", padding=18)
        f.pack(**pack)
        ttk.Label(f, text=judul, style="Judul.TLabel").pack(anchor="w", pady=(0, 10))
        return f

    def _tabel(self, parent):
        wadah = ttk.Frame(parent, style="Kartu.TFrame")
        wadah.pack(fill="both", expand=True)
        tree = ttk.Treeview(wadah, show="headings", selectmode="browse")
        sb = ttk.Scrollbar(wadah, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        tree.tag_configure("ganjil", background="#f7f7f5")
        tree.tag_configure("tandai", background=MERAH_BG, foreground=MERAH)
        return tree

    # ----- tab Beli -----
    def _tab_beli(self, tab):
        form = self._kartu(tab, "Form Pembelian", side="left", fill="y", padx=(0, 12))
        self.v = {
            k: tk.StringVar()
            for k in ("nama", "no_telp", "cabang", "produk", "karyawan")
        }
        self.v["jumlah"] = tk.StringVar(value="1")

        # tombol & total di-pack duluan dari bawah, supaya tidak terpotong di layar kecil
        ttk.Button(
            form, text="Beli Sekarang", style="Aksen.TButton", command=self.beli
        ).pack(side="bottom", fill="x")
        self.lbl_total = ttk.Label(form, text="Total  -", style="Total.TLabel")
        self.lbl_total.pack(side="bottom", anchor="w", pady=(4, 10))

        def field(label, widget):
            ttk.Label(form, text=label, style="Kartu.TLabel").pack(anchor="w")
            widget.pack(fill="x", pady=(2, 6))
            return widget

        e_nama = field(
            "Nama pembeli", ttk.Entry(form, textvariable=self.v["nama"], width=34)
        )
        e_telp = field(
            "No. telp (10–13 digit)", ttk.Entry(form, textvariable=self.v["no_telp"])
        )
        cb_cabang = field(
            "Cabang",
            ttk.Combobox(
                form,
                textvariable=self.v["cabang"],
                values=list(cabang),
                state="readonly",
            ),
        )
        field(
            "Produk",
            ttk.Combobox(
                form,
                textvariable=self.v["produk"],
                state="readonly",
                values=[f"{p.id} – {p.nama}" for p in oop.produk.values()],
            ),
        )
        self.cb_karyawan = field(
            "Karyawan yang melayani",
            ttk.Combobox(form, textvariable=self.v["karyawan"], state="readonly"),
        )
        field(
            "Jumlah", ttk.Spinbox(form, from_=1, to=99, textvariable=self.v["jumlah"])
        )

        cb_cabang.bind("<<ComboboxSelected>>", lambda e: self._pilih_cabang())
        self.v["produk"].trace_add("write", lambda *a: self._hitung_total())
        self.v["jumlah"].trace_add("write", lambda *a: self._hitung_total())
        for e in (e_nama, e_telp):
            e.bind("<Return>", lambda ev: self.beli())
        e_nama.focus_set()

        kanan = self._kartu(
            tab, "Produk & Stok per Cabang", side="left", fill="both", expand=True
        )
        ttk.Label(
            kanan,
            text="Baris merah = stok habis di salah satu cabang",
            style="Pelan.TLabel",
        ).pack(anchor="w", pady=(0, 8))
        self.tbl_produk = self._tabel(kanan)

    def _pilih_cabang(self):
        nama = self.v["cabang"].get()
        self.cb_karyawan["values"] = [
            f"{k.id} – {k.nama} ({k.jabatan()})"
            for k in oop.karyawan.values()
            if k.cabang == nama
        ]
        self.v["karyawan"].set("")

    def _jumlah(self):
        try:
            return int(self.v["jumlah"].get())
        except ValueError:
            return 0  # ditolak oop.beli() dengan pesan "Jumlah minimal 1"

    def _hitung_total(self):
        p = oop.produk.get(ambil_id(self.v["produk"].get()))
        jumlah = self._jumlah()
        self.lbl_total.config(
            text=f"Total  {rp(p.harga * jumlah)}" if p and jumlah > 0 else "Total  -"
        )

    def beli(self):
        try:
            trx = oop.beli(
                self.v["nama"].get(),
                self.v["no_telp"].get().strip(),
                ambil_id(self.v["produk"].get()),
                ambil_id(self.v["karyawan"].get()),
                self.v["cabang"].get(),
                self._jumlah(),
            )
        except ValueError as e:
            messagebox.showerror("Transaksi gagal", str(e), parent=self)
            return
        messagebox.showinfo(
            "Transaksi berhasil",
            f"{trx.get_id()} atas nama {trx.get_nama()}\nTotal: {rp(trx.get_total())}",
            parent=self,
        )
        for k in ("nama", "no_telp"):
            self.v[k].set("")
        self.v["jumlah"].set("1")
        self.segarkan()

    # ----- tab lain -----
    def _tombol_pilihan(self, parent, pilihan, perintah):
        """Deretan tombol; yang sedang aktif diberi warna lewat _aktifkan()."""
        bar = ttk.Frame(parent, style="Kartu.TFrame")
        bar.pack(anchor="w", pady=(0, 12))
        tombol = {}
        for kode, teks in pilihan:
            b = ttk.Button(
                bar,
                text=teks,
                style="Pilih.TButton",
                command=lambda kd=kode: perintah(kd),
            )
            b.pack(side="left", padx=(0, 8))
            tombol[kode] = b
        return tombol

    @staticmethod
    def _aktifkan(tombol, kode):
        for kd, b in tombol.items():
            b.configure(style="Aksen.TButton" if kd == kode else "Pilih.TButton")

    def _baris_filter(self, parent, keterangan):
        """Baris berisi filter-filter (lihat _filter) dan keterangan algoritma sorting di kanan."""
        bar = ttk.Frame(parent, style="Kartu.TFrame")
        bar.pack(fill="x", pady=(0, 10))
        ttk.Label(bar, text=keterangan, style="Pelan.TLabel").pack(side="right")
        return bar

    def _filter(self, bar, label, pilihan, perintah):
        ttk.Label(bar, text=label, style="Kartu.TLabel").pack(side="left", padx=(0, 6))
        var = tk.StringVar(value=pilihan[0])
        cb = ttk.Combobox(
            bar, textvariable=var, values=pilihan, state="readonly",
            width=max(len(p) for p in pilihan) + 2,
        )
        cb.pack(side="left", padx=(0, 18))
        cb.bind("<<ComboboxSelected>>", lambda e: perintah())
        return var

    def _urutan(self, bar, menurun, perintah):
        """Filter Ascending/Descending; mengembalikan fungsi yang menjawab 'apakah descending?'."""
        var = self._filter(bar, "Urutan", [TURUN, NAIK] if menurun else [NAIK, TURUN], perintah)
        return lambda: var.get() == TURUN

    def _tab_laporan(self, tab):
        k = self._kartu(tab, "Laporan", fill="both", expand=True)
        self.tombol_laporan = self._tombol_pilihan(
            k,
            (("finance", "Finance"), ("hrm", "HRM"), ("production", "Production")),
            self.tampil_laporan,
        )
        bar = self._baris_filter(k, "Finance: seluruh cabang = merge sort, satu cabang = insertion sort")
        self.f_lap_cabang = self._filter(
            bar, "Cabang", [SEMUA_CABANG, *cabang], lambda: self.tampil_laporan(self.laporan_aktif)
        )
        self.lap_menurun = self._urutan(bar, True, lambda: self.tampil_laporan(self.laporan_aktif))
        self.lbl_laporan = ttk.Label(k, style="Judul.TLabel")
        self.lbl_laporan.pack(anchor="w")
        self.lbl_ringkasan = ttk.Label(k, style="Kartu.TLabel", justify="left")
        self.lbl_ringkasan.pack(anchor="w", pady=(4, 10))
        self.tbl_laporan = self._tabel(k)
        self.laporan_aktif = "finance"

    def tampil_laporan(self, kode):
        """Polymorphism: generate_report() yang sama dipanggil, isinya beda per departemen."""
        self.laporan_aktif = kode
        self._aktifkan(self.tombol_laporan, kode)
        cabang_dipilih = atau_none(self.f_lap_cabang.get(), SEMUA_CABANG)
        lap = oop.laporan[kode].generate_report(cabang_dipilih, self.lap_menurun())
        self.lbl_laporan.config(text=lap["judul"])
        self.lbl_ringkasan.config(text="\n".join("•  " + r for r in lap["ringkasan"]))
        isi_tabel(self.tbl_laporan, lap["baris"])

    def _tab_inventory(self, tab):
        k = self._kartu(tab, "Inventory Semua Cabang", fill="both", expand=True)
        bar = self._baris_filter(k, "Merge sort berdasarkan stok")
        self.f_inv_cabang = self._filter(bar, "Cabang", [SEMUA_CABANG, *cabang], self.tampil_inventory)
        self.f_inv_jenis = self._filter(bar, "Jenis", [SEMUA_JENIS, "mobil", "sparepart"], self.tampil_inventory)
        self.inv_menurun = self._urutan(bar, False, self.tampil_inventory)
        self.tbl_inventory = self._tabel(k)

    def tampil_inventory(self):
        rows = sorting.inventory_semua_cabang(
            atau_none(self.f_inv_cabang.get(), SEMUA_CABANG),
            atau_none(self.f_inv_jenis.get(), SEMUA_JENIS),
            self.inv_menurun(),
        )
        isi_tabel(self.tbl_inventory, rows, tandai=lambda r: r["stok"] == 0)

    def _tab_karyawan(self, tab):
        k = self._kartu(tab, "Karyawan & Gaji", fill="both", expand=True)
        bar = self._baris_filter(k, "Bubble sort berdasarkan jam kerja")
        self.f_jam = self._filter(bar, "Jam kerja", list(JAM_KERJA), self.tampil_karyawan)
        self.kar_menurun = self._urutan(bar, True, self.tampil_karyawan)
        self.lbl_gaji = ttk.Label(k, style="Kartu.TLabel")
        self.lbl_gaji.pack(anchor="w", pady=(0, 8))
        self.tbl_karyawan = self._tabel(k)

    def tampil_karyawan(self):
        isi_tabel(
            self.tbl_karyawan,
            data_karyawan(self.f_jam.get(), self.kar_menurun()),
            tandai=lambda r: r["status_gaji"] == "belum dibayar",
        )
        belum = karyawan_belum_dibayar()
        self.lbl_gaji.config(
            text=f"Gaji belum dibayar: {', '.join(k['nama'] for k in belum) or '-'}"
        )

    def _tab_supplier(self, tab):
        k = self._kartu(tab, "Status Pembayaran Supplier", fill="both", expand=True)
        barang = list(dict.fromkeys(s["barang"] for s in supplier))  # unik, urutan tetap
        bar = self._baris_filter(k, "Selection sort berdasarkan harga beli")
        self.f_barang = self._filter(bar, "Barang", [SEMUA_BARANG, *barang], self.tampil_supplier)
        self.sup_menurun = self._urutan(bar, False, self.tampil_supplier)
        self.lbl_supplier = ttk.Label(k, style="Kartu.TLabel")
        self.lbl_supplier.pack(anchor="w", pady=(0, 8))
        self.tbl_supplier = self._tabel(k)

    def tampil_supplier(self):
        rows = sorting.supplier_termurah(atau_none(self.f_barang.get(), SEMUA_BARANG), self.sup_menurun())
        isi_tabel(self.tbl_supplier, rows, tandai=lambda r: r["status_bayar"] != "lunas")
        belum_lunas = [r["nama"] for r in cek_supplier() if r["status_bayar"] != "lunas"]
        self.lbl_supplier.config(text=f"Belum lunas: {', '.join(belum_lunas) or '-'}")

    def _tab_cabang(self, tab):
        k = self._kartu(tab, "Cabang", fill="both", expand=True)
        isi_tabel(self._tabel(k), baris_cabang())

    def _tab_riwayat(self, tab):
        k = self._kartu(
            tab, "Riwayat Transaksi (terbaru di atas)", fill="both", expand=True
        )
        self.tbl_riwayat = self._tabel(k)

    def segarkan(self):
        """Muat ulang semua tabel setelah ada transaksi."""
        isi_tabel(
            self.tbl_produk,
            baris_produk(),
            tandai=lambda r: any(r[c] == 0 for c in cabang),
        )
        self.tampil_karyawan()
        self.tampil_supplier()
        self.tampil_inventory()
        isi_tabel(self.tbl_riwayat, penjualan[::-1])
        self.tampil_laporan(self.laporan_aktif)
        hari_ini = algo.total_penjualan_harian(date.today().isoformat())
        self.lbl_ringkas.config(
            text=f"Penjualan hari ini  {rp(hari_ini)}\n"
            f"Perlu restock  {len(algo.stok_minimum())} item"
        )


def cek():
    assert len(baris_produk()) == len(oop.produk)
    assert len(baris_cabang()) == len(cabang)
    jam = [k["jam_kerja"] for k in data_karyawan("Semua jam kerja", menurun=False)]
    assert jam == sorted(jam)
    jam = [k["jam_kerja"] for k in data_karyawan("40–49 jam")]
    assert jam == sorted(jam, reverse=True) and all(40 <= j <= 49 for j in jam)
    rows = sorting.supplier_termurah("Kampas Rem Horch")
    assert [r["harga_beli"] for r in rows] == sorted(r["harga_beli"] for r in rows)
    assert {r["barang"] for r in rows} == {"Kampas Rem Horch"}
    rows = sorting.inventory_semua_cabang("Bandung", "mobil")
    assert [r["stok"] for r in rows] == sorted(r["stok"] for r in rows)
    assert {(r["cabang"], r["jenis"]) for r in rows} == {("Bandung", "mobil")}
    harga = [r["harga_beli"] for r in sorting.supplier_termurah(menurun=True)]
    assert harga == sorted(harga, reverse=True)
    stok = [r["stok"] for r in sorting.inventory_semua_cabang(menurun=True)]
    assert stok == sorted(stok, reverse=True)
    naik = oop.laporan["finance"].generate_report("Jakarta", menurun=False)["baris"]
    assert [r["total"] for r in naik] == sorted(r["total"] for r in naik)
    semua = oop.laporan["finance"].generate_report()["baris"]
    assert [t["total"] for t in semua] == sorted((t["total"] for t in semua), reverse=True)
    assert all(k["cabang"] == "Jakarta" for k in oop.laporan["hrm"].generate_report("Jakarta")["baris"])
    assert all(k["status_gaji"] == "belum dibayar" for k in karyawan_belum_dibayar())
    assert [r["nama"] for r in cek_supplier()] == [s["nama"] for s in supplier]
    assert ambil_id("M01 – Horch Sedan S1") == "M01" and ambil_id("") == ""
    print("Self-check main.py: OK")


if __name__ == "__main__":
    App().mainloop()
