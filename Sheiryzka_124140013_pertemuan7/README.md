# Praktikum Pengembangan Aplikasi Web — Pertemuan 7

## Identitas
- Nama: Sheiryzka Revania Maharani
- NIM: 124140013
- Kelas praktikum: RA

## Deskripsi
ProductsAPI adalah REST API Pyramid untuk mengelola kategori dan produk. Model `Product` memiliki foreign key ke `Category` dan relationship SQLAlchemy dua arah. Marshmallow memvalidasi request dan membentuk response; service layer memisahkan aturan bisnis dari views; Alembic mengelola migrasi. Penghapusan produk dan kategori menggunakan soft delete (`is_active = false`). Kategori yang masih memiliki produk aktif tidak dapat dihapus.

## Persiapan
Gunakan Python 3.10–3.14, PostgreSQL, dan Git. Perintah berikut dijalankan dari folder `Sheiryzka_124140013_pertemuan7`.

### 1. Virtual environment dan dependensi

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[testing]"
```

Jika PowerShell menolak aktivasi script, jalankan `venv\Scripts\python.exe -m pip install -e ".[testing]"` tanpa aktivasi.

### 2. Konfigurasi PostgreSQL

Salin `.env.example` menjadi `.env`, lalu atur `DB_USER`, `DB_PASSWORD`, host, port, dan nama database sesuai PostgreSQL lokal. `.env` diabaikan Git dan tidak boleh dikumpulkan.

Untuk penggunaan terisolasi, buat database sebagai PostgreSQL administrator:

```sql
CREATE DATABASE products_api_db OWNER pyramid_user;
GRANT ALL PRIVILEGES ON DATABASE products_api_db TO pyramid_user;
```

Lalu hubungkan ke database tersebut dan pastikan role dapat membuat tabel di schema `public`:

```sql
GRANT ALL ON SCHEMA public TO pyramid_user;
```

Jika role aplikasi tidak memiliki `CREATEDB`, aplikasi juga dapat memakai database yang sudah ada dengan schema tersendiri. Atur `DB_NAME` dan `DB_SCHEMA` di `.env`; `DB_SCHEMA` hanya menerima nama schema lowercase sederhana. Pada mesin praktikum ini, konfigurasi lokal memakai database `pyramid_mahasiswa` dan schema terpisah `products_api`, sehingga tabel pertemuan 6 tidak tersentuh.

### 3. Migrasi dan seeding

```powershell
alembic -c development.ini upgrade head
python -m products_api.scripts.initialize_db
```

Migrasi membuat tabel `categories` dan `products`, termasuk unique SKU, index pencarian, serta foreign key `products.category_id -> categories.id`. Migrasi berikutnya mengganti `price` menjadi integer `harga_idr`; nilai contoh USD lama dikonversi memakai faktor demo tetap Rp16.000/USD. Seed menambahkan dua kategori dan dua produk contoh secara idempoten dengan nominal IDR.

### 4. Menjalankan server

```powershell
pserve development.ini --reload
```

API tersedia di `http://localhost:6545` (port ini berbeda dari server Pertemuan 6).

## API

| Method | Endpoint | Keterangan |
| --- | --- | --- |
| GET | `/api/v1/categories` | Daftar kategori aktif |
| POST | `/api/v1/categories` | Membuat kategori |
| GET | `/api/v1/categories/{id}` | Detail kategori |
| PUT | `/api/v1/categories/{id}` | Mengubah kategori |
| DELETE | `/api/v1/categories/{id}` | Soft delete kategori (ditolak bila masih ada produk aktif) |
| GET | `/api/v1/products` | Daftar produk aktif |
| POST | `/api/v1/products` | Membuat produk |
| GET | `/api/v1/products/{id}` | Detail produk aktif |
| PUT | `/api/v1/products/{id}` | Mengubah nama, deskripsi, harga IDR, atau kategori |
| DELETE | `/api/v1/products/{id}` | Soft delete produk |

Harga dikirim dan dikembalikan sebagai integer rupiah (`harga_idr`), bukan USD atau nilai desimal. Contoh `20799840` berarti Rp20.799.840.

Contoh buat kategori dan produk:

```bash
curl -i -X POST http://localhost:6545/api/v1/categories -H "Content-Type: application/json" -d '{"name":"Electronics","description":"Electronic devices"}'
curl -i -X POST http://localhost:6545/api/v1/products -H "Content-Type: application/json" -d '{"name":"Laptop Premium","description":"High performance laptop","harga_idr":20799840,"sku":"LP1001","category_id":1}'
curl -i http://localhost:6545/api/v1/products
curl -i -X PUT http://localhost:6545/api/v1/products/1 -H "Content-Type: application/json" -d '{"harga_idr":19999000}'
curl -i -X DELETE http://localhost:6545/api/v1/products/1
```

Endpoint `POST` mengembalikan `201 Created`, validasi gagal `400 Bad Request`, data tidak ditemukan `404 Not Found`, dan soft delete berhasil `204 No Content`. Header CORS disediakan untuk klien browser.

## Pengujian

Pengujian endpoint memakai SQLite in-memory sehingga tidak menyentuh database PostgreSQL development:

```powershell
pytest
```

Tes mencakup relasi produk-kategori, validasi Marshmallow, operasi CRUD, soft delete, SKU duplikat, dan perlindungan kategori yang masih memiliki produk aktif.

## Bukti Screenshot dari VS Code

- GET kategori: [screenshots/vscode-categories.png](screenshots/vscode-categories.png)
- GET produk dan harga IDR: [screenshots/vscode-products.png](screenshots/vscode-products.png)
- Hasil pytest: [screenshots/vscode-pytest.png](screenshots/vscode-pytest.png)

## Struktur

- `products_api/models/`: model dan konfigurasi session SQLAlchemy
- `products_api/schemas/`: validasi request/response Marshmallow
- `products_api/services/`: aturan bisnis dan operasi ORM
- `products_api/views/`: endpoint Pyramid
- `products_api/alembic/`: environment dan migrasi Alembic
- `tests/`: tes endpoint menggunakan WebTest

## Troubleshooting PostgreSQL

Akun aplikasi `pyramid_user` pada mesin pengembangan tidak memiliki hak `CREATEDB`, dan kredensial role administrator `postgres` yang dicoba tidak diterima. Agar tetap dapat menguji PostgreSQL tanpa mengubah tabel Pertemuan 6, konfigurasi lokal menggunakan schema `products_api` di database `pyramid_mahasiswa`. Untuk membuat database `products_api_db` terpisah, jalankan SQL di atas menggunakan akun administrator yang benar. Jangan menaruh password admin di repositori.
