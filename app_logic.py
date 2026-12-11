"""
Logika dashboard UC-03 GASPOLL (DATA DUMMY), terpisah dari tampilan (render.py) agar bisa diuji.

Dashboard TIDAK melatih ulang: model dimuat dari models/model.joblib hasil src/train.py.
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
NOM = "nominal_tunggakan_SWDKLLJ"
TINDAKAN = ["SMS/WA", "Telepon", "Kunjungan Petugas"]

# Label ramah-pengguna untuk penjelasan faktor
NAMA_FITUR = {
    "umur_tunggakan_hari": "Umur tunggakan",
    "log_nominal": "Nominal tunggakan",
    "rasio_bayar_historis": "Rasio bayar tepat waktu",
    "jumlah_tunggakan_sebelumnya": "Jumlah tunggakan sebelumnya",
    "pernah_lunas_setelah_ditagih": "Pernah lunas setelah ditagih",
    "punya_akun_digital": "Punya akun digital",
    "usia_kendaraan_tahun": "Usia kendaraan",
    "belum_balik_nama": "Belum balik nama",
    "samsat_keliling_tersedia": "Samsat keliling tersedia",
    "kontak_valid": "Nomor HP valid",
    "alamat_valid": "Alamat valid",
    "kontak_sebelumnya": "Jumlah kontak sebelumnya",
    "kontak_le_30_hari": "Dihubungi ≤ 30 hari lalu",
    "program_pemutihan": "Program pemutihan denda",
    "jumlah_kendaraan_dimiliki": "Jumlah kendaraan dimiliki",
    "kantor_wilayah": "Kantor Wilayah",
    "riwayat_bayar": "Riwayat bayar",
    "jenis_kendaraan": "Golongan",
    "tipe_daerah": "Tipe daerah",
    "status_kepemilikan": "Kepemilikan",
    "jenis_tindakan": "Tindakan",
    "kanal_bayar_terakhir": "Kanal bayar terakhir",
}


def muat(base: Path = BASE):
    """Muat model, model penjelas, metrik, dan target aktif."""
    model = joblib.load(base / "models" / "model.joblib")
    penjelas = joblib.load(base / "models" / "model_penjelas.joblib")
    with open(base / "models" / "metrics.json", encoding="utf-8") as f:
        metrics = json.load(f)
    f = base / "data" / "target_aktif.csv.gz"
    target = pd.read_csv(f if f.exists() else base / "data" / "target_aktif.csv")
    return model, penjelas, metrics, target


def fitur(metrics):
    return metrics["fitur_num"] + metrics["fitur_kat"]


def skor(df: pd.DataFrame, model, metrics, skenario: str | None = None) -> pd.DataFrame:
    """P(bayar) dan skor prioritas. skenario = None (sesuai rencana) atau salah satu TINDAKAN."""
    out = df.copy()
    if skenario in TINDAKAN:
        out["jenis_tindakan"] = skenario
    out["p_bayar"] = model.predict_proba(out[fitur(metrics)])[:, 1]
    out["skor_prioritas"] = out["p_bayar"] * out[NOM]
    out = out.sort_values("skor_prioritas", ascending=False).reset_index(drop=True)
    out.insert(0, "peringkat", np.arange(1, len(out) + 1))
    return out


def filter_data(df, kanwil=None, golongan=None, kepemilikan=None):
    out = df
    if kanwil:
        out = out[out["kantor_wilayah"].isin(kanwil)]
    if golongan:
        out = out[out["jenis_kendaraan"].isin(golongan)]
    if kepemilikan:
        out = out[out["status_kepemilikan"].isin(kepemilikan)]
    out = out.reset_index(drop=True).copy()
    out["peringkat"] = np.arange(1, len(out) + 1)
    return out


def kpi(df: pd.DataFrame, k: int) -> dict:
    """Angka kartu KPI beserta pembanding agar mudah ditafsirkan."""
    n = len(df)
    k = int(min(k, n))
    top = df.head(k)
    total_est = float(df["skor_prioritas"].sum())
    total_tung = float(df[NOM].sum())
    est_topk = float(top["skor_prioritas"].sum())
    porsi_topk = est_topk / total_est if total_est else 0.0
    pct_k = k / n if n else 0.0
    # pembanding: K target dengan nominal terbesar (tanpa model) dan K target acak (nilai harapan)
    est_nominal = float(df.nlargest(k, NOM)["skor_prioritas"].sum())
    p50 = df["p_bayar"] >= 0.5
    lama = df["umur_tunggakan_hari"] > 365
    return {
        "n": n, "k": k, "pct_k": pct_k,
        "total_tunggakan": total_tung,
        "rata_tunggakan": total_tung / n if n else 0.0,
        "porsi_tunggakan_lama": float(df.loc[lama, NOM].sum() / total_tung) if total_tung else 0.0,
        "est_total": total_est, "est_topk": est_topk, "porsi_topk": porsi_topk,
        "est_per_target_topk": est_topk / k if k else 0.0,
        "pct_est_vs_tunggakan": est_topk / total_tung if total_tung else 0.0,
        "est_nominal_topk": est_nominal,
        "lift_acak": porsi_topk / pct_k if pct_k else 0.0,
        "lift_nominal": est_topk / est_nominal if est_nominal else 0.0,
        "n_p50": int(p50.sum()), "pct_p50": float(p50.mean()) if n else 0.0,
        "p50_di_topk": int(p50.head(k).sum()),
        "mean_p": float(df["p_bayar"].mean()) if n else 0.0,
        "mean_p_topk": float(top["p_bayar"].mean()) if k else 0.0,
    }


def persen(x: float, desimal: int = 1) -> str:
    return f"{x * 100:.{desimal}f}%".replace(".", ",")


def angka(x: float, desimal: int = 0) -> str:
    return f"{x:,.{desimal}f}".replace(",", "#").replace(".", ",").replace("#", ".")


BULAN = {"Jan": "Jan", "Feb": "Feb", "Mar": "Mar", "Apr": "Apr", "May": "Mei", "Jun": "Jun", "Jul": "Jul",
         "Aug": "Agu", "Sep": "Sep", "Oct": "Okt", "Nov": "Nov", "Dec": "Des"}


def tanggal_id(s: str) -> str:
    for en, id_ in BULAN.items():
        s = s.replace(f" {en} ", f" {id_} ")
    return s


def per_kanwil(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    g = (df.groupby("kantor_wilayah")
           .agg(estimasi=("skor_prioritas", "sum"), tunggakan=(NOM, "sum"), target=("p_bayar", "size"))
           .sort_values("estimasi", ascending=False))
    g.index = g.index.str.replace("Kantor Wilayah ", "", regex=False)
    return g.head(n)


def kurva_recovery(df: pd.DataFrame, ks=None, seed: int = 42) -> pd.DataFrame | None:
    """Porsi pelunasan aktual yang tertangkap pada K teratas (butuh label; hanya untuk evaluasi)."""
    if "nominal_dibayar" not in df or df["nominal_dibayar"].sum() == 0:
        return None
    n = len(df)
    ks = ks or sorted({0, *[k for k in [25, 50, 100, 150, 200, 300, 400, 600, 800] if k < n], n})
    total = df["nominal_dibayar"].sum()
    rng = np.random.default_rng(seed)
    urut = {"Skor model (peluang × nominal)": df,
            "Nominal terbesar dulu": df.sort_values(NOM, ascending=False),
            "Acak": df.iloc[rng.permutation(n)]}
    return pd.DataFrame({nama: [u.head(k)["nominal_dibayar"].sum() / total * 100 for k in ks]
                         for nama, u in urut.items()}, index=pd.Index(ks, name="K"))


def kontribusi(df: pd.DataFrame, penjelas, metrics) -> pd.DataFrame:
    """Kontribusi log-odds tiap fitur asli relatif terhadap rata-rata data latih (model linear)."""
    pipe, mu = penjelas["pipeline"], penjelas["mean_transformed"]
    X = np.asarray(pipe[0].transform(df[fitur(metrics)]))
    c = (X - mu) * pipe[-1].coef_[0]
    nama = pipe[0].get_feature_names_out()
    asal = []
    for n in nama:
        base = n.split("__", 1)[1]
        asal.append(next(f for f in fitur(metrics) if base == f or base.startswith(f + "_")))
    return pd.DataFrame(c, columns=nama, index=df.index).T.groupby(asal).sum().T


def _label(fitur_asal, nilai) -> str:
    nama = NAMA_FITUR.get(fitur_asal, fitur_asal)
    if fitur_asal == "umur_tunggakan_hari":
        return f"{nama} {nilai:,.0f} hari".replace(",", ".")
    if fitur_asal == "log_nominal":
        return f"{nama} Rp{np.exp(nilai):,.0f}".replace(",", ".")
    if fitur_asal == "rasio_bayar_historis":
        return f"{nama} {nilai:.0%}" if pd.notna(nilai) else f"{nama}: tanpa histori"
    if isinstance(nilai, str):
        return f"{nama}: {nilai.replace('Kantor Wilayah ', '')}"
    if fitur_asal in {"pernah_lunas_setelah_ditagih", "punya_akun_digital", "belum_balik_nama",
                      "samsat_keliling_tersedia", "kontak_valid", "alamat_valid",
                      "kontak_le_30_hari", "program_pemutihan"}:
        return f"{nama}: {'ya' if nilai == 1 else 'tidak'}"
    return f"{nama}: {nilai:g}" if pd.notna(nilai) else f"{nama}: -"


def jelaskan(baris: pd.Series, kontrib: pd.Series, n: int = 8) -> pd.DataFrame:
    """Faktor terbesar (positif & negatif) untuk satu target."""
    s = kontrib.reindex(kontrib.abs().sort_values(ascending=False).index).head(n)
    return pd.DataFrame({"faktor": [_label(f, baris[f]) for f in s.index], "kontribusi": s.values})


def alasan_singkat(df: pd.DataFrame, kontrib: pd.DataFrame, n: int = 2) -> list[str]:
    """Dua faktor pendorong positif terbesar per baris, untuk kolom 'Alasan' di tabel."""
    out = []
    for i in df.index:
        s = kontrib.loc[i]
        s = s[s > 0].sort_values(ascending=False).head(n)
        out.append(" · ".join(_label(f, df.at[i, f]) for f in s.index) or "-")
    return out


def rupiah(x: float, singkat: bool = False) -> str:
    if singkat:
        if abs(x) >= 1e9:
            return f"Rp{x / 1e9:,.1f} M".replace(",", "#").replace(".", ",").replace("#", ".")
        if abs(x) >= 1e6:
            return f"Rp{x / 1e6:,.1f} jt".replace(",", "#").replace(".", ",").replace("#", ".")
    return f"Rp{x:,.0f}".replace(",", ".")


# ------------------------------------------------------------------ narasi -----
KELOMPOK_UMUR = [(0, 90, "1–90 hari\n(denda 25%)"), (90, 180, "91–180 hari\n(denda 50%)"),
                 (180, 270, "181–270 hari\n(denda 75%)"), (270, 365, "271–365 hari\n(denda 100%)"),
                 (365, 730, "1–2 tahun"), (730, 10_000, "> 2 tahun")]


def per_umur(df: pd.DataFrame) -> pd.DataFrame | None:
    """Tingkat pelunasan aktual & rata-rata nominal per kelompok umur tunggakan (kelompok denda PMK)."""
    if "bayar_30hari" not in df:
        return None
    batas = [k[0] for k in KELOMPOK_UMUR] + [KELOMPOK_UMUR[-1][1]]
    label = [k[2] for k in KELOMPOK_UMUR]
    g = (df.assign(kel=pd.cut(df["umur_tunggakan_hari"], batas, labels=label, include_lowest=True))
           .groupby("kel", observed=False)
           .agg(tingkat_bayar=("bayar_30hari", "mean"), nominal_rata=(NOM, "mean"),
                target=("bayar_30hari", "size"), porsi_tunggakan=(NOM, "sum")))
    g["porsi_tunggakan"] = g["porsi_tunggakan"] / df[NOM].sum()
    return g


def ringkasan(df: pd.DataFrame, k: int, metrics: dict) -> dict:
    """Angka untuk judul-insight dan ringkasan eksekutif."""
    v = kpi(df, k)
    kw = per_kanwil(df, 29)
    n_top = min(3, len(kw))
    top = kw.head(n_top)
    tabel = {r["model"]: r for r in metrics["tabel"]}
    m = tabel[metrics["model_terpilih"]]
    base = metrics["tabel"][0]
    return {
        **v,
        "kanwil_top": list(top.index), "porsi_kanwil_top": float(top["estimasi"].sum() / df["skor_prioritas"].sum()),
        "n_kanwil": int(len(kw)),
        "pr_auc": m["pr_auc"], "pr_auc_base": base["pr_auc"], "lift_model": m["pr_auc"] / base["pr_auc"],
        "precision": m["precision"], "recall": m["recall"], "kalibrasi": metrics["kalibrasi_rupiah"],
    }


def rp_bulat(x: float) -> str:
    """Angka granular untuk judul: dibulatkan, satuan jelas (Rp22 jt, Rp450 rb, Rp1,2 M)."""
    if abs(x) >= 1e9:
        return f"Rp{x / 1e9:.1f} M".replace(".", ",")
    if abs(x) >= 1e6:
        return f"Rp{x / 1e6:.0f} jt" if abs(x) >= 1e7 else f"Rp{x / 1e6:.1f} jt".replace(".", ",")
    if abs(x) >= 1e3:
        return f"Rp{x / 1e3:.0f} rb"
    return f"Rp{x:.0f}"


# ------------------------------------------------- dashboard portrait (v3) -----
# Koordinat ibu kota provinsi tiap Kantor Wilayah (lon, lat), untuk peta gelembung.
KOORD_KANWIL = {
    "Aceh": (95.32, 5.55), "Sumatera Utara": (98.67, 3.59), "Sumatera Barat": (100.36, -0.95),
    "Riau": (101.45, 0.51), "Kepulauan Riau": (104.45, 0.92), "Jambi": (103.61, -1.61),
    "Bengkulu": (102.26, -3.79), "Sumatera Selatan": (104.75, -2.99), "Bangka Belitung": (106.11, -2.13),
    "Lampung": (105.26, -5.43), "Banten": (106.15, -6.12), "DKI Jakarta": (106.85, -6.20),
    "Jawa Barat": (107.61, -6.91), "Jawa Tengah": (110.42, -6.99), "DI Yogyakarta": (110.37, -7.80),
    "Jawa Timur": (112.75, -7.25), "Bali": (115.22, -8.65), "Nusa Tenggara Barat": (116.12, -8.58),
    "Nusa Tenggara Timur": (123.60, -10.17), "Kalimantan Barat": (109.34, -0.03),
    "Kalimantan Tengah": (113.92, -2.21), "Kalimantan Selatan": (114.59, -3.32),
    "Kalimantan Timur": (117.15, -0.50), "Sulawesi Utara": (124.84, 1.47), "Sulawesi Tengah": (119.87, -0.90),
    "Sulawesi Selatan": (119.43, -5.14), "Sulawesi Tenggara": (122.51, -3.97), "Maluku": (128.18, -3.70),
    "Papua": (140.72, -2.53),
}
UMUR_BATAS = [0, 90, 180, 270, 365, 730, 100_000]
UMUR_LABEL = ["1–90 hr", "91–180", "181–270", "271–365", "1–2 th", "> 2 th"]


def ringkasan_prioritas(df: pd.DataFrame, k: int) -> dict:
    """Semua angka halaman Prioritas Target untuk data yang sudah difilter & diurutkan skor.

    Hanya memakai output model (peluang, skor) dan data target aktif; tidak memakai label.
    """
    n = len(df)
    k = int(min(k, n))
    top = df.head(k)
    tung = float(df[NOM].sum())
    pot = float(df["skor_prioritas"].sum())
    r = {
        "n": n, "k": k, "tung": tung, "potensi": pot,
        "porsi_k": k / n if n else 0.0,
        "porsi_lama": float(df.loc[df["umur_tunggakan_hari"] > 365, NOM].sum() / tung) if tung else 0.0,
        "potensi_pct": pot / tung if tung else 0.0,
        "est_top": float(top["skor_prioritas"].sum()),
        "p_top": float(top["p_bayar"].mean()) if k else 0.0,
        "n50_top": int((top["p_bayar"] >= 0.5).sum()),
        "tung_top": float(top[NOM].sum()),
        "umur_top": float(top["umur_tunggakan_hari"].median()) if k else 0.0,
    }
    r["est_top_pct"] = r["est_top"] / pot if pot else 0.0
    # umur: porsi tunggakan vs porsi estimasi pemulihan + peluang rata-rata model
    kel = pd.cut(df["umur_tunggakan_hari"], UMUR_BATAS, labels=UMUR_LABEL, include_lowest=True)
    u = (df.assign(kel=kel).groupby("kel", observed=False)
           .agg(nom=(NOM, "sum"), est=("skor_prioritas", "sum"), p=("p_bayar", "mean"), n=("p_bayar", "size")))
    u["pn"] = u["nom"] / tung if tung else 0.0
    u["pe"] = u["est"] / pot if pot else 0.0
    r["umur"] = [{"kel": str(i), "pn": float(x.pn), "pe": float(x.pe),
                  "p": float(x.p) if pd.notna(x.p) else None, "n": int(x.n)} for i, x in u.iterrows()]
    # kanwil
    kw = (df.assign(nama=df["kantor_wilayah"].str.replace("Kantor Wilayah ", "", regex=False),
                    top=df.index < k)
            .groupby("nama").agg(est=("skor_prioritas", "sum"), top=("top", "sum"))
            .sort_values("est", ascending=False))
    r["kanwil"] = [{"nama": i, "est": float(x.est), "top": int(x.top)} for i, x in kw.iterrows()]
    r["kanwil_top3"] = float(kw["est"].head(3).sum() / pot) if pot else 0.0
    # golongan
    g = (df.assign(top=df.index < k).groupby("jenis_kendaraan")
           .agg(est=("skor_prioritas", "sum"), p=("p_bayar", "mean"), top=("top", "sum"))
           .sort_values("est", ascending=False))
    r["golongan"] = [{"gol": i, "est": float(x.est), "p": float(x.p), "top": int(x.top)} for i, x in g.iterrows()]
    # kepemilikan
    kp = (df.dropna(subset=["status_kepemilikan"]).groupby("status_kepemilikan")
            .agg(n=("p_bayar", "size"), nom=(NOM, "sum"), est=("skor_prioritas", "sum"), p=("p_bayar", "mean")))
    r["kepemilikan"] = {i: {"n": int(x.n), "nom": float(x.nom), "est": float(x.est), "p": float(x.p)}
                        for i, x in kp.iterrows()}
    r["tindakan_top"] = top["jenis_tindakan"].value_counts().to_dict()
    return r


def tabel_prioritas(df: pd.DataFrame, penjelas, metrics, n: int = 7) -> list[dict]:
    """Baris teratas untuk tabel peringkat + satu faktor pendorong (dari model penjelas linear)."""
    top = df.head(n)
    if top.empty:
        return []
    kon = kontribusi(top, penjelas, metrics)
    out = []
    for i in top.index:
        s = kon.loc[i]
        s = s[(s > 0) & (s.index != "jenis_tindakan")].sort_values(ascending=False)
        f = s.index[0] if len(s) else None
        out.append({
            "id": top.at[i, "id_target"],
            "nopol": top.at[i, "nopol_dummy"] if "nopol_dummy" in top.columns else "",
            "kanwil": str(top.at[i, "kantor_wilayah"]).replace("Kantor Wilayah ", ""),
            "gol": top.at[i, "jenis_kendaraan"],
            "umur": top.at[i, "umur_tunggakan_hari"],
            "tindakan": top.at[i, "jenis_tindakan"],
            "p": float(top.at[i, "p_bayar"]),
            "nominal": float(top.at[i, NOM]),
            "skor": float(top.at[i, "skor_prioritas"]),
            "pendorong": PENDORONG.get(f, NAMA_FITUR.get(f, "-")) if f else "-",
        })
    return out


# Label singkat faktor pendorong untuk tabel
PENDORONG = {
    "rasio_bayar_historis": "Rasio bayar tinggi", "program_pemutihan": "Pemutihan",
    "pernah_lunas_setelah_ditagih": "Pernah lunas", "umur_tunggakan_hari": "Tunggakan baru",
    "kontak_valid": "Kontak valid", "alamat_valid": "Alamat valid", "punya_akun_digital": "Akun digital",
    "samsat_keliling_tersedia": "Samsat keliling", "status_kepemilikan": "Badan Usaha",
    "kontak_le_30_hari": "Baru dihubungi", "riwayat_bayar": "Riwayat baik", "log_nominal": "Nominal kecil",
    "belum_balik_nama": "Sudah balik nama", "kontak_sebelumnya": "Jarang dikontak",
    "jumlah_tunggakan_sebelumnya": "Jarang menunggak", "tipe_daerah": "Perkotaan",
    "kantor_wilayah": "Efek Kanwil", "jenis_kendaraan": "Golongan", "usia_kendaraan_tahun": "Kendaraan baru",
}


def ringkasan_kinerja(df_uji: pd.DataFrame, metrics: dict) -> dict:
    """Angka halaman Kinerja Model. df_uji = data uji berlabel yang sudah diskor (tanpa filter)."""
    y = df_uji["bayar_30hari"]
    b = np.linspace(0, 1, 11)
    n1, n0 = int((y == 1).sum()), int((y == 0).sum())
    h1 = np.histogram(df_uji.loc[y == 1, "p_bayar"], b)[0] / max(n1, 1) * 100
    h0 = np.histogram(df_uji.loc[y == 0, "p_bayar"], b)[0] / max(n0, 1) * 100
    return {
        "hist1": h1.round(1).tolist(), "hist0": h0.round(1).tolist(), "npos": n1, "nneg": n0,
        "est_total": float(df_uji["skor_prioritas"].sum()),
        "aktual": float(df_uji.loc[y == 1, NOM].sum()),
    }
