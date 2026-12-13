"""Bonus - API Flask untuk menampilkan data Horch di web. Jalankan: python app.py lalu buka http://127.0.0.1:5000"""

from flask import Flask, jsonify, request

import data
import oop as oop
import sorting as sorting

app = Flask(__name__, static_folder="static", static_url_path="")
app.json.sort_keys = False  # urutan kolom tabel di web mengikuti urutan di data.py

SORT = {
    "cabang": sorting.penjualan_per_cabang,
    "harian": sorting.penjualan_harian,
    "supplier": sorting.supplier_termurah,
    "karyawan": sorting.karyawan_jam_kerja,
    "inventory": sorting.inventory_semua_cabang,
}


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/produk")
def api_produk():
    return jsonify(data.produk)


@app.get("/api/cabang")
def api_cabang():
    return jsonify(data.cabang)


@app.get("/api/karyawan")
def api_karyawan():
    return jsonify([k.to_dict() for k in oop.karyawan.values()])


@app.get("/api/sort/<jenis>")
def api_sort(jenis):
    if jenis not in SORT:
        return jsonify(error=f"Jenis sort '{jenis}' tidak dikenal"), 404
    return jsonify(SORT[jenis]())


@app.get("/api/report/<dept>")
def api_report(dept):
    if dept not in oop.laporan:
        return jsonify(error=f"Laporan '{dept}' tidak dikenal"), 404
    return jsonify(oop.laporan[dept].generate_report())


@app.get("/api/transaksi")
def api_transaksi():
    return jsonify(data.penjualan)


@app.post("/api/transaksi")
def api_beli():
    body = request.get_json(silent=True) or {}
    try:
        jumlah = int(body.get("jumlah", 1))
    except (ValueError, TypeError):
        return jsonify(error="Jumlah harus angka"), 400
    try:
        trx = oop.beli(
            str(body.get("nama", "")),
            str(body.get("no_telp", "")),
            str(body.get("produk_id", "")),
            str(body.get("karyawan_id", "")),
            str(body.get("cabang", "")),
            jumlah,
        )
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(trx.to_dict()), 201


if __name__ == "__main__":
    app.run(debug=True)
