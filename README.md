# Horch – Dealer Mobil

| File                 | Isi                                                                                                                         |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `data.json`          | Database: cabang, produk, karyawan, supplier, penjualan                                                                     |
| `data.py`            | Membaca `data.json` dan menyimpannya lagi lewat `simpan()`                                                                  |
| `main.py`            | tampilan tkinter, atau versi terminal dengan input() + while sampai `exit`. Memakai logika dari `algoritma.py` dan `oop.py` |
| `algoritma.py`       | total penjualan harian, stok minimum, komisi sales                                                                          |
| `sorting.py`         | sorted, insertion, selection, bubble, merge sort                                                                            |
| `oop.py`             | encapsulation, class & object, method, inheritance, polymorphism                                                            |
| `app.py` + `static/` | API Flask + halaman HTML/CSS/JS                                                                                             |

## Menjalankan

```
python main.py          # aplikasi tkinter
python main.py --cli    # versi terminal (input + while loop)
python main.py --cek    # self-check
python algoritma.py
python sorting.py
python oop.py
```

Web (butuh Flask):

```
pip install -r requirements.txt
python app.py
```

Lalu buka http://127.0.0.1:5000. Jangan buka `static/index.html` langsung, datanya diambil dari API.

## API

| Method | URL                  | Keterangan                                                                         |
| ------ | -------------------- | ---------------------------------------------------------------------------------- |
| GET    | `/api/produk`        | Produk + stok per cabang                                                           |
| GET    | `/api/cabang`        | Daftar cabang                                                                      |
| GET    | `/api/karyawan`      | Karyawan + gaji                                                                    |
| GET    | `/api/sort/<jenis>`  | `cabang`, `harian`, `supplier`, `karyawan`, `inventory`                            |
| GET    | `/api/report/<dept>` | `finance`, `hrm`, `production`                                                     |
| GET    | `/api/transaksi`     | Riwayat transaksi                                                                  |
| POST   | `/api/transaksi`     | Beli. Body JSON: `nama`, `no_telp`, `produk_id`, `karyawan_id`, `cabang`, `jumlah` |

Data disimpan di `data.json` (dipakai sebagai database): transaksi baru dan perubahan stok langsung ditulis ke file itu. Untuk reset, kembalikan `data.json` ke versi awal.
