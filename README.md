# Dashboard GASPOLL · UC-03 (DATA DUMMY)

> ⚠️ **DATA DUMMY.** Seluruh data fiktif, termasuk nomor polisi (format TNKB, nilai acak).
> Hasil model hanya menunjukkan pipeline berfungsi, bukan kinerja pada data nyata Jasa Raharja.

Dashboard prediktif prioritisasi target penagihan tunggakan SWDKLLJ.
Skor prioritas = P(bayar dalam 30 hari) × nominal tunggakan SWDKLLJ (PMK 16/PMK.010/2017).

- **Dashboard live (Render):** [ISI LINK RENDER]
- **Proses ML (Google Colab):** [ISI LINK COLAB]
- **Kode lengkap & data (Google Drive):** [ISI LINK DRIVE]

Repositori ini **hanya berisi paket deploy**. Seluruh proses ML (pembangkitan data dummy, cleansing, training,
evaluasi) dijalankan di Google Colab; hasilnya (`models/`, `data/target_aktif.csv.gz`) diekspor ke sini.
Model di `models/` dilatih di **Google Colab** pada 11 Des 2026 18:27 WIB (Python 3.13.18, model terpilih: XGBoost,
59.689 nopol data uji).

## Arsitektur

| File | Isi |
|---|---|
| `main.py` | FastAPI: `/`, `/api/prioritas`, `/api/kinerja`, `/api/unduh`, `/api/opsi`, `/api/info`, dokumentasi `/api/docs` |
| `layanan.py` | Memuat model sekali (joblib), menskor, menyusun angka per filter — **tidak melatih ulang** |
| `app_logic.py` | Skor prioritas, filter, ringkasan per Kanwil/golongan/umur, alasan (pendorong) |
| `render.py`, `static/` | HTML + CSS + SVG di server; filter, tab, peta (Plotly.js), tabel urut di browser |
| `models/`, `data/` | Model & data uji hasil Google Colab |

## Menjalankan dari nol (lokal)

Butuh **Python 3.13** (sama dengan saat model dilatih).

```bash
pip install -r requirements.txt
uvicorn main:app --reload          # buka http://127.0.0.1:8000
```

`requirements.txt` dipatok (`==`) ke versi paket saat model dilatih; versi scikit-learn/xgboost yang berbeda
membuat `model.joblib` gagal dimuat.

## Deploy ke Render

1. render.com → **New → Web Service** → pilih repositori ini → Language **Docker**, branch `main`,
   region **Singapore**, instance **Free** → **Deploy Web Service**.
2. Render membangun image dari `Dockerfile` (Python 3.13) dan menjalankan `uvicorn` pada port `$PORT`.
3. Setiap model dilatih ulang di Colab: unggah isi `dashboard_deploy/` yang baru ke repositori ini; Render
   otomatis deploy ulang.

## Pustaka pihak ketiga

| Pustaka | Kegunaan | Sumber |
|---|---|---|
| NumPy, pandas | pengolahan data | numpy.org, pandas.pydata.org |
| scikit-learn | pipeline praproses, Regresi Logistik, metrik | scikit-learn.org |
| XGBoost | model pohon gradient boosting | xgboost.ai |
| joblib | memuat model | joblib.readthedocs.io |
| FastAPI, Uvicorn | server web & API dashboard | fastapi.tiangolo.com, uvicorn.org |
| Plotly.js (geo) | peta gelembung Kantor Wilayah di browser | plotly.com/javascript |
| Plus Jakarta Sans | huruf tampilan (Google Fonts, SIL Open Font License) | fonts.google.com |

Tarif & denda SWDKLLJ mengikuti PMK 16/PMK.010/2017. Koordinat peta = perkiraan ibu kota provinsi.
Nama Kantor Wilayah & kode wilayah nopol hanya label; seluruh angka per Kanwil fiktif.

## Anggota kelompok

| Nama | NIM | Peran |
|---|---|---|
| | | |

## Pernyataan penggunaan AI

(diisi kelompok: alat AI, untuk bagian apa, dan cara verifikasinya)
