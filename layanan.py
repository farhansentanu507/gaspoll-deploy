"""
Lapisan layanan dashboard GASPOLL (DATA DUMMY): menghubungkan model (app_logic) dengan tampilan (render).

Model dimuat SEKALI saat server menyala (joblib), lalu dipakai untuk menskor; tidak ada pelatihan ulang.
Fungsi di sini tidak bergantung pada FastAPI sehingga mudah diuji.
"""
import io
from functools import lru_cache

import pandas as pd

import app_logic as L
import render as V

MAKS_TABEL = 300          # baris yang ditampilkan di tabel halaman; CSV berisi seluruh K
PORSI_K_AWAL = 0.125      # kapasitas awal: 12,5% nopol aktif


class Layanan:
    def __init__(self, base=L.BASE):
        self.model, self.penjelas, self.metrics, self.target = L.muat(base)
        self._skor = {}

    # ------------------------------------------------------------ data dasar --
    def skor(self, skenario=None):
        if skenario not in self._skor:
            self._skor[skenario] = L.skor(self.target, self.model, self.metrics, skenario)
        return self._skor[skenario]

    def opsi(self):
        d = self.target
        n = len(d)
        return {
            "kanwil": sorted(d["kantor_wilayah"].dropna().unique().tolist()),
            "golongan": sorted(d["jenis_kendaraan"].dropna().unique().tolist()),
            "kepemilikan": sorted(d["status_kepemilikan"].dropna().unique().tolist()),
            "tindakan": ["Sesuai rencana"] + L.TINDAKAN,
            "n": n,
            "k_awal": max(1, round(n * PORSI_K_AWAL)),
        }

    def _data(self, kanwil, golongan, kepemilikan, tindakan):
        skenario = tindakan if tindakan in L.TINDAKAN else None
        return L.filter_data(self.skor(skenario), kanwil or None, golongan or None, kepemilikan or None)

    # ------------------------------------------------------------ halaman 1 --
    def prioritas(self, kanwil=(), golongan=(), kepemilikan=(), tindakan=None, k=None):
        df = self._data(kanwil, golongan, kepemilikan, tindakan)
        n = len(df)
        if n == 0:
            return {"n": 0, "k": 0,
                    "hero": V.hero("Dashboard Prioritas Penagihan", "GASPOLL", "Tidak ada nopol untuk kombinasi filter ini."),
                    "isi": '<div class="g-card">Tidak ada nopol yang cocok dengan filter. Kurangi pilihan filter.</div>'}
        k = int(k) if k else max(1, round(n * PORSI_K_AWAL))
        k = max(1, min(k, n))
        R = L.ringkasan_prioritas(df, k)
        rows = L.tabel_prioritas(df, self.penjelas, self.metrics, min(k, MAKS_TABEL))
        return {"n": n, "k": k, "hero": V.hero_prioritas(R),
                "isi": V.isi_prioritas(R, rows, L.KOORD_KANWIL, MAKS_TABEL)}

    def unduh(self, kanwil=(), golongan=(), kepemilikan=(), tindakan=None, k=None) -> bytes:
        df = self._data(kanwil, golongan, kepemilikan, tindakan)
        k = max(0, min(int(k) if k else round(len(df) * PORSI_K_AWAL), len(df)))
        kolom = ["peringkat", "id_target", "nopol_dummy", "kantor_wilayah", "jenis_kendaraan", "umur_tunggakan_hari",
                 "jenis_tindakan", L.NOM, "p_bayar", "skor_prioritas"]
        out = df.head(k)[[c for c in kolom if c in df.columns]].copy()
        if k:
            out["pendorong_utama"] = [r["pendorong"] for r in L.tabel_prioritas(df, self.penjelas, self.metrics, k)]
        out["p_bayar"] = out["p_bayar"].round(4)
        out["skor_prioritas"] = out["skor_prioritas"].round(0)
        buf = io.StringIO()
        buf.write("# DATA DUMMY - seluruh nopol & angka fiktif\n")
        out.to_csv(buf, index=False)
        return buf.getvalue().encode("utf-8")

    # ------------------------------------------------------------ halaman 2 --
    @lru_cache(maxsize=1)
    def kinerja(self):
        K2 = L.ringkasan_kinerja(self.skor(None), self.metrics)
        return V.halaman_kinerja(self.metrics, K2, self.koefisien())

    def koefisien(self):
        koef = self.metrics.get("koefisien_lr")
        if koef:
            return koef
        pipe = self.penjelas["pipeline"]
        nama = [x.split("__", 1)[1] for x in pipe[0].get_feature_names_out()]
        return dict(sorted(zip(nama, map(float, pipe[-1].coef_[0])), key=lambda t: -abs(t[1])))

    def info(self):
        m = self.metrics
        return {"data": "DATA DUMMY", "model": m.get("model_terpilih"), "dilatih_di": m.get("lingkungan"),
                "dibuat": m.get("dibuat"), "versi": m.get("versi"), "n_target_aktif": len(self.target)}
