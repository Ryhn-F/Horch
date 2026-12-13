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