# GN_PY_SCRIPT

Kumpulan *command-line interface* (CLI) tools berbasis Python untuk mempercepat pekerjaan harian langsung dari terminal.

## Struktur Proyek

```text
GN_PY_SCRIPT/
├── pyproject.toml        # Konfigurasi package & daftar perintah CLI
├── README.md             # Dokumentasi proyek
└── tools/
    ├── __init__.py
    └── img_tool.py       # CLI untuk batch resize & convert gambar
```

## Prasyarat

* **Python 3.10+** (Diuji pada Python 3.14.7)
* **pipx** (Direkomendasikan agar perintah CLI otomatis tersedia secara global)

Jika belum memiliki `pipx`, instal melalui terminal:
```bash
py -m pip install pipx
py -m pipx ensurepath
```

## Instalasi

1. Clone atau masuk ke direktori proyek ini:
   ```bash
   cd GN_PY_SCRIPT
   ```
2. Instal secara global menggunakan *editable mode* (`-e`):
   ```bash
   py -m pipx install -e .
   ```

## Daftar Perintah & Cara Pakai

### 1. `resizeimg` (Batch Image Resizer & Converter)

Memproses seluruh gambar (`.jpg`, `.jpeg`, `.png`, `.webp`) di dalam folder tempat terminal sedang terbuka, dengan tetap mempertahankan rasio aspek aslinya (*aspect ratio*).

**Opsi Argumen:**
* `-w`, `--width` : Lebar maksimal gambar dalam piksel (opsional).
* `-H`, `--height` : Tinggi maksimal gambar dalam piksel (opsional).
* `-f`, `--format` : Format output target (`jpg`, `jpeg`, `png`, `webp`).
* `-q`, `--quality` : Kualitas kompresi gambar `1-100` (default: `85`).
* `-o`, `--output` : Nama folder hasil penyimpanan (default: `output_img`).
* `-h`, `--help` : Menampilkan bantuan perintah.

**Contoh Penggunaan:**

* **Resize default** (maksimal 800x800 px, format tetap):
  ```bash
  resizeimg
  ```

* **Convert format saja** ke WebP tanpa mengubah resolusi:
  ```bash
  resizeimg -f webp
  ```

* **Resize sekaligus convert format** ke JPG maksimal 1080x1080 px:
  ```bash
  resizeimg -w 1080 -H 1080 -f jpg
  ```

* **Atur lebar maksimal saja** (tinggi otomatis menyesuaikan) dengan kualitas 90:
  ```bash
  resizeimg -w 1280 -f webp -q 90
  ```

* **Simpan ke folder khusus**:
  ```bash
  resizeimg -w 800 -o hasil_kompres
  ```

## Pengembangan (Menambah Tool Baru)

* **Mengubah kode yang sudah ada:** Cukup edit file di dalam folder `tools/` dan simpan (`Ctrl+S`). Perubahan langsung aktif tanpa perlu instalasi ulang karena menggunakan *editable mode*.
* **Menambah perintah CLI baru:**
  1. Buat file script baru di dalam folder `tools/` (misalnya `tools/pdf_tool.py`) dengan fungsi `main()`.
  2. Daftarkan perintahnya di bagian `[project.scripts]` pada `pyproject.toml`.
  3. Perbarui instalasi dengan perintah:
     ```bash
     py -m pipx install -e . --force
     ```
