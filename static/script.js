const rupiah = new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 });
const KOLOM_UANG = /harga|total|gaji/;

async function ambil(url, options) {
  const res = await fetch(url, options);
  const json = await res.json();
  if (!res.ok) throw new Error(json.error || res.statusText);
  return json;
}

// Tabel generik dari list of object. Pakai textContent supaya input user tidak dieksekusi sebagai HTML.
function tabel(elId, rows) {
  const el = document.getElementById(elId);
  el.replaceChildren();
  if (!rows.length) { el.textContent = "Tidak ada data."; return; }
  const t = document.createElement("table");
  const kolom = Object.keys(rows[0]);
  const head = t.createTHead().insertRow();
  kolom.forEach(k => { const th = document.createElement("th"); th.textContent = k.replace(/_/g, " "); head.appendChild(th); });
  const body = t.createTBody();
  rows.forEach(r => {
    const tr = body.insertRow();
    kolom.forEach(k => {
      const td = tr.insertCell();
      const v = r[k];
      if (typeof v === "number") {
        td.className = "angka";
        td.textContent = KOLOM_UANG.test(k) ? rupiah.format(v) : v;
      } else {
        td.textContent = v;
      }
    });
  });
  el.appendChild(t);
}

function isiSelect(id, items) {
  const s = document.getElementById(id);
  s.replaceChildren(...items.map(([value, label]) => new Option(label, value)));
}

let semuaKaryawan = [];

async function muatProduk() {
  const produk = await ambil("/api/produk");
  tabel("produk", produk.map(p => ({ id: p.id, nama: p.nama, jenis: p.jenis, harga: p.harga, ...p.stok })));
  isiSelect("pilih-produk", produk.map(p => [p.id, `${p.nama} (${rupiah.format(p.harga)})`]));
}

async function muatCabang() {
  const cabang = await ambil("/api/cabang");
  const wadah = document.getElementById("cabang");
  wadah.replaceChildren(...Object.entries(cabang).map(([nama, info]) => {
    const div = document.createElement("div");
    div.className = "card";
    const h = document.createElement("h3"); h.textContent = nama;
    const p = document.createElement("p"); p.textContent = `${info.alamat} · ${info.telp}`;
    div.append(h, p);
    return div;
  }));
  isiSelect("pilih-cabang", Object.keys(cabang).map(c => [c, c]));
}

function filterKaryawan() {
  const cabang = document.getElementById("pilih-cabang").value;
  isiSelect("pilih-karyawan", semuaKaryawan.filter(k => k.cabang === cabang).map(k => [k.id, `${k.nama} (${k.jabatan})`]));
}

async function muatSort() {
  tabel("hasil-sort", await ambil(`/api/sort/${document.getElementById("pilih-sort").value}`));
}

async function muatLaporan(dept) {
  const lap = await ambil(`/api/report/${dept}`);
  document.getElementById("judul-laporan").textContent = lap.judul;
  document.getElementById("ringkasan-laporan").replaceChildren(...lap.ringkasan.map(r => {
    const li = document.createElement("li"); li.textContent = r; return li;
  }));
  tabel("hasil-laporan", lap.baris);
}

async function muatTransaksi() {
  tabel("transaksi", (await ambil("/api/transaksi")).slice().reverse());
}

document.getElementById("pilih-cabang").addEventListener("change", filterKaryawan);
document.getElementById("pilih-sort").addEventListener("change", muatSort);
document.querySelectorAll("[data-dept]").forEach(b => b.addEventListener("click", () => muatLaporan(b.dataset.dept)));

document.getElementById("form-beli").addEventListener("submit", async e => {
  e.preventDefault();
  const pesan = document.getElementById("pesan");
  const form = e.target;
  try {
    const trx = await ambil("/api/transaksi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    pesan.className = "ok";
    pesan.textContent = `Transaksi ${trx.id} berhasil, total ${rupiah.format(trx.total)}.`;
    form.reset();
    filterKaryawan();
    await Promise.all([muatProduk(), muatTransaksi(), muatSort()]);
  } catch (err) {
    pesan.className = "error";
    pesan.textContent = `Gagal: ${err.message}`;
  }
});

(async () => {
  semuaKaryawan = await ambil("/api/karyawan");
  await Promise.all([muatProduk(), muatCabang(), muatTransaksi(), muatSort(), muatLaporan("finance")]);
  filterKaryawan();
})();
