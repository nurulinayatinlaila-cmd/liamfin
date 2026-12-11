# LIAMFIN – Sistem Informasi Pencatatan Keuangan Toko Buket (Liam Florist)

Python · Django · PostgreSQL · Bootstrap 5 · Chart.js · GitHub · Render
Satu project Django, satu database, tiga role (Kasir, Admin, Owner).

## Struktur
```
liamfin/
├── config/          settings, urls, wsgi
├── accounts/        User + role, login, decorator hak akses (role_required), seed_awal
├── products/        POV Admin: kategori, produk, stok, riwayat stok
├── transactions/    POV Kasir: penjualan (services.py), riwayat, struk, pengeluaran, pemasukan lain
├── finance/         POV Owner: Income, Expense, laporan, ekspor CSV
├── dashboard/       dashboard 3 role + filter rupiah
├── templates/       base.html, accounts/, kasir/, admin/, owner/
├── static/css/      style.css (pink · cream · sage)
├── render.yaml  requirements.txt  .env.example  manage.py
```

## Kontrak data (jangan diubah tanpa kabar ke tim)
- **Penjualan** hanya dibaca dari tabel `Transaction` (status `berhasil`). Tabel `Income` khusus **pemasukan lain**, jadi penjualan tidak pernah terhitung dua kali.
- Total pemasukan = penjualan + pemasukan lain. Selisih = pemasukan − pengeluaran, dilabeli **surplus/defisit kas** (bukan laba bersih, karena HPP belum dicatat).
- Stok hanya berubah lewat `transactions.services.create_sale` dan `products.services.apply_stock` (keduanya `atomic`).
- Produk yang sudah terjual tidak bisa dihapus, hanya dinonaktifkan.

---
# A. Memindahkan ke VS Code dan menjalankan lokal (Windows)

1. Instal: **Python** (python.org, centang *Add to PATH*), **VS Code**, **Git**.
2. Ekstrak `liam_florist.zip`, ganti nama folder jadi `liamfin`.
3. VS Code → *File → Open Folder* → pilih `liamfin`. Buka *Terminal → New Terminal*.
4. Jalankan:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_awal
python manage.py runserver
```
(Mac/Linux: `source venv/bin/activate` dan `cp .env.example .env`.)
5. Buka http://127.0.0.1:8000. Akun awal: `kasir/kasir123`, `admin/admin123`, `owner/owner123`.
6. Di VS Code pilih interpreter: *Ctrl+Shift+P → Python: Select Interpreter → venv*.

**Memakai PostgreSQL lokal (opsional):** buat database `liamfin` di pgAdmin, lalu di `.env` isi
`DATABASE_URL=postgres://postgres:PASSWORD@localhost:5432/liamfin`, ulangi `migrate` dan `seed_awal`.
Tanpa `DATABASE_URL`, aplikasi memakai SQLite (cukup untuk uji cepat).

**Alur uji lokal:** admin tambah produk + stok → kasir jual (keranjang) → cetak struk → kasir catat pengeluaran → owner cek ringkasan/laporan → coba buka `/produk/` sebagai kasir (harus "Akses ditolak").

---
# B. Upload ke GitHub

1. github.com → *New repository* → nama `liamfin` (Private) → **jangan** centang README/.gitignore. Tambahkan 3 anggota lain di *Settings → Collaborators*.
2. Di terminal VS Code:
```bash
git init
git add .
git commit -m "Fondasi LIAMFIN"
git branch -M main
git remote add origin https://github.com/USERNAME/liamfin.git
git push -u origin main
```
3. Pastikan `.env` dan `venv/` **tidak** ikut ter-upload (sudah ada di `.gitignore`).
4. Kerja tim: tiap anggota `git clone`, lalu `git checkout -b feature/uiux` (atau `feature/kasir`, `feature/admin`, `feature/owner`), commit kecil, `git push -u origin feature/...`, buat Pull Request ke `main`, minta 1 anggota mereview. Setelah `git pull`, jalankan `python manage.py migrate`.

---
# C. Deploy ke Render

Biaya dan batasan: web service gratis akan "tidur" saat sepi (akses pertama lambat). **Database PostgreSQL gratis Render kedaluwarsa 30 hari setelah dibuat** (dihapus setelah masa tenggang 14 hari kecuali di-upgrade). Untuk demo/presentasi cukup; untuk dipakai sungguhan pilih paket berbayar. Cek kebijakan terbaru di render.com/free.

**Cara 1 – Blueprint (paling cepat, memakai `render.yaml`)**
1. render.com → daftar/login dengan GitHub.
2. *New + → Blueprint* → pilih repository `liamfin` → Render membaca `render.yaml` (membuat database `liamfin-db` + web service `liamfin`).
3. Isi 3 variabel yang diminta: `SEED_KASIR_PASSWORD`, `SEED_ADMIN_PASSWORD`, `SEED_OWNER_PASSWORD` (password akun awal, buat yang kuat).
4. Klik *Apply* dan tunggu build selesai (pantau tab **Logs**).

**Cara 2 – Manual**
1. *New + → PostgreSQL* → nama `liamfin-db` → buat → salin **Internal Database URL**.
2. *New + → Web Service* → pilih repo → Runtime **Python 3**.
3. Build Command:
`pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py seed_awal`
4. Start Command: `gunicorn config.wsgi:application`
5. Environment Variables:

| Key | Isi |
|---|---|
| `DEBUG` | `0` |
| `SECRET_KEY` | string acak panjang |
| `DATABASE_URL` | Internal Database URL dari langkah 1 |
| `PYTHON_VERSION` | `3.12.8` |
| `SEED_KASIR_PASSWORD` / `SEED_ADMIN_PASSWORD` / `SEED_OWNER_PASSWORD` | password akun awal |

`ALLOWED_HOSTS` dan `CSRF_TRUSTED_ORIGINS` otomatis terisi dari `RENDER_EXTERNAL_HOSTNAME`. Jika memakai domain sendiri, tambahkan `ALLOWED_HOSTS=domain-anda.com` dan `CSRF_TRUSTED_ORIGINS=https://domain-anda.com`.

**Setelah online:** buka URL `https://liamfin-xxxx.onrender.com` dan uji di website online (bukan hanya localhost): login 3 role → admin tambah produk → kasir transaksi → owner cek laporan → buka dari HP.

**Update aplikasi:** `git add . && git commit -m "..." && git push` → Render otomatis deploy ulang.

## Masalah umum
| Gejala | Penyebab / solusi |
|---|---|
| `ImproperlyConfigured: Set environment variable SECRET_KEY` | `DEBUG=0` tetapi `SECRET_KEY` belum diisi di Render |
| `DisallowedHost` | domain belum masuk `ALLOWED_HOSTS` |
| `CSRF verification failed` saat login online | isi `CSRF_TRUSTED_ORIGINS=https://domain-anda` |
| Halaman tanpa CSS | `collectstatic` belum jalan di Build Command |
| `relation ... does not exist` | `migrate` belum jalan / `DATABASE_URL` salah |
| Tidak bisa login online | `seed_awal` belum jalan; cek Logs build |
| Akses pertama sangat lambat | web gratis sedang "bangun"; tunggu ~1 menit |
