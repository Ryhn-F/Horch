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
