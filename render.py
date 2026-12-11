"""
Penyusun HTML/SVG dashboard GASPOLL (DATA DUMMY).

Semua fungsi di sini murni: menerima angka hasil app_logic, mengembalikan potongan HTML.
Dipakai oleh main.py (FastAPI). Grafik digambar sebagai SVG di server; peta digambar di browser (Plotly.js).
"""
import html as _html
import json
import math

BIRU, BIRU_M, BIRU_T, ABU, ORANYE = "#1D4ED8", "#60A5FA", "#DBEAFE", "#CBD5E1", "#EA580C"
FONT = 'font-family="Plus Jakarta Sans, Segoe UI, Arial, sans-serif"'
TK = {"Kunjungan Petugas": ("Kunjungan", "#DBEAFE", "#1E3A8A"), "Telepon": ("Telepon", "#E0F2FE", "#075985"),
      "SMS/WA": ("SMS/WA", "#F1F5F9", "#334155")}


# ------------------------------------------------------------------ format -----
def koma(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, d=0):
    return f"{koma(x * 100, d)}%"


def rp(x, d=1):
    """Rupiah ringkas: miliar (M), juta (jt), ribu (rb)."""
    a = abs(x)
    if a >= 1e9:
        return f"Rp{koma(x / 1e9, d)} M"
    if a >= 1e6:
        return f"Rp{koma(x / 1e6, d)} jt"
    return f"Rp{koma(x / 1e3, 0)} rb"


def esc(s):
    return _html.escape(str(s))


def h2(judul, chip, oranye=False, gaya=""):
    g = f' style="{gaya}"' if gaya else ""
    return f'<h2 class="g-ct"{g}>{judul}<span class="g-kc{" o" if oranye else ""}">{chip}</span></h2>'


def kt(label, nilai, bar, warna, caption, warna_nilai="#FFFFFF"):
    return (f'<div class="g-kt"><span class="l">{label}</span><span class="v" style="color: {warna_nilai}">{nilai}</span>'
            f'<div class="g-mb"><div style="width: {max(bar, 1.5):.1f}%; background: {warna}"></div></div>'
            f'<span class="c">{caption}</span></div>')


def hero(judul, aksen, sub, isi=""):
    return (f'<div class="g-hero"><div style="display: flex; justify-content: flex-end">'
            f'<span class="g-pill" style="background: #F59E0B; color: #451A03">DATA DUMMY</span></div>'
            f'<div style="display: flex; flex-direction: column; gap: 6px"><h1>{judul} <span>{aksen}</span></h1>'
            f'<div class="g-sub">{sub}</div></div>{isi}</div>')


# =================================================================== HALAMAN 1 ==
def hero_prioritas(R):
    k = R["k"]
    tiles = ('<div class="g-grid4">'
             + kt("Nopol aktif", koma(R["n"], 0), R["porsi_k"] * 100, BIRU_M, f'<b>{koma(k, 0)}</b> ditindak ({pct(R["porsi_k"])})')
             + kt("Tunggakan", rp(R["tung"]), R["porsi_lama"] * 100, "#FB923C", f'<b>{pct(R["porsi_lama"])}</b> berumur &gt; 1 tahun')
             + kt("Potensi pulih", rp(R["potensi"]), R["potensi_pct"] * 100, BIRU_M, f'hanya <b>{pct(R["potensi_pct"])}</b> dari tunggakan')
             + kt(f"Hasil {koma(k, 0)} nopol", rp(R["est_top"]), R["est_top_pct"] * 100, BIRU_M, f'<b>{pct(R["est_top_pct"])}</b> dari potensi', "#93C5FD")
             + "</div>")
    return hero("Dashboard Prioritas Penagihan", "GASPOLL",
                "Tunggakan SWDKLLJ · skor prioritas = peluang bayar × nominal · 29 Kantor Wilayah", tiles)


def kartu_profil(R):
    k, p = R["k"], R["p_top"]
    C = 2 * math.pi * 30
    ring = (f'<svg width="54" height="54" viewBox="0 0 76 76" aria-hidden="true"><circle cx="38" cy="38" r="30" fill="none" '
            f'stroke="{BIRU_T}" stroke-width="10"/><circle cx="38" cy="38" r="30" fill="none" stroke="{BIRU}" stroke-width="10" '
            f'stroke-linecap="round" stroke-dasharray="{C * p:.1f} {C:.1f}" transform="rotate(-90 38 38)"/></svg>')

    def bar(w):
        return (f'<div style="height: 10px; border-radius: 999px; background: {BIRU_T}; overflow: hidden">'
                f'<div style="height: 100%; width: {w:.0f}%; background: {BIRU}; border-radius: 999px"></div></div>')
    um = R["umur_top"]
    pos = min(um / 730, 1) * 100
    t1 = (f'<div class="g-ubin" style="flex-direction: row; align-items: center; justify-content: space-between">'
          f'<div style="display: flex; flex-direction: column; gap: 8px"><span class="l">Rata-rata peluang</span>'
          f'<span class="v">{pct(p)}</span></div>{ring}</div>')
    t2 = (f'<div class="g-ubin"><span class="l">Nopol peluang ≥ 50%</span><span class="v">{koma(R["n50_top"], 0)}'
          f'<small> / {koma(k, 0)}</small></span>{bar(R["n50_top"] / k * 100)}</div>')
    t3 = (f'<div class="g-ubin"><span class="l">Tunggakan dipilih</span><span class="v">{rp(R["tung_top"])}'
          f'<small> / {rp(R["tung"], 0)}</small></span>{bar(R["tung_top"] / R["tung"] * 100)}</div>')
    t4 = (f'<div class="g-ubin"><span class="l">Median umur tunggakan</span><span class="v">{koma(um, 0)} hari</span>'
          f'<div style="position: relative; height: 26px"><div style="position: absolute; left: 0; right: 0; top: 6px; height: 6px; '
          f'border-radius: 999px; background: linear-gradient(90deg, #DBEAFE, #FED7AA)"></div>'
          f'<div style="position: absolute; left: calc({pos:.1f}% - 7px); top: 2px; width: 14px; height: 14px; border-radius: 50%; '
          f'background: {BIRU}; border: 3px solid #FFFFFF; box-sizing: border-box; box-shadow: 0 0 0 1px {BIRU}"></div>'
          f'<span style="position: absolute; left: 0; top: 16px; font-size: 10.5px; color: #475569">0</span>'
          f'<span style="position: absolute; left: 50%; top: 16px; transform: translateX(-50%); font-size: 10.5px; color: #475569">1 th</span>'
          f'<span style="position: absolute; right: 0; top: 16px; font-size: 10.5px; color: #475569">2 th</span></div></div>')
    judul = h2(f"Profil {koma(k, 0)} Nopol Prioritas", "dari " + koma(R["n"], 0) + " nopol")
    return f'<div class="g-card">{judul}<div class="g-grid2" style="flex: 1">{t1}{t2}{t3}{t4}</div></div>'


def kartu_umur(R):
    U = R["umur"]
    W, Hh = 440, 230
    base, top = Hh - 58, 26
    mx = max([u["pn"] for u in U] + [u["pe"] for u in U] + [0.5])
    skala = 50 if mx <= 0.5 else 100
    sc = (base - top) / skala
    o = [f'<svg viewBox="0 0 {W} {Hh}" class="g-svg" role="img" aria-label="Porsi tunggakan dan porsi estimasi pemulihan per umur tunggakan">']
    for v in (0, skala // 2, skala):
        y = base - v * sc
        o.append(f'<line x1="34" y1="{y:.1f}" x2="436" y2="{y:.1f}" stroke="{"#94A3B8" if v == 0 else "#EEF2F7"}"/>'
                 f'<text x="28" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#475569" {FONT}>{v}%</text>')
    for i, r in enumerate(U):
        cx = 70 + i * 66
        for j, (v, col, tc) in enumerate([(r["pn"], ABU, "#475569"), (r["pe"], BIRU, BIRU)]):
            x = cx - 25 + j * 26
            h = v * 100 * sc
            o.append(f'<rect x="{x}" y="{base - h:.1f}" width="24" height="{max(h, 1.5):.1f}" rx="3" fill="{col}"/>'
                     f'<text x="{x + 12}" y="{base - h - 5:.1f}" text-anchor="middle" font-size="10.5" font-weight="800" fill="{tc}" {FONT}>{koma(v * 100, 0)}</text>')
        o.append(f'<text x="{cx}" y="{base + 15}" text-anchor="middle" font-size="11" font-weight="700" fill="#0F172A" {FONT}>{r["kel"]}</text>')
        if r["p"] is not None:
            pc = r["p"]
            warna = BIRU if pc >= .15 else "#C2410C" if pc < .05 else "#475569"
            o.append(f'<text x="{cx}" y="{base + 30}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{warna}" {FONT}>p {pct(pc)}</text>')
    o.append(f'<g font-size="11" {FONT}><rect x="34" y="{Hh - 12}" width="10" height="10" rx="2" fill="{ABU}"/>'
             f'<text x="48" y="{Hh - 3}" fill="#334155">% tunggakan</text><rect x="140" y="{Hh - 12}" width="10" height="10" rx="2" fill="{BIRU}"/>'
             f'<text x="154" y="{Hh - 3}" fill="#334155">% estimasi pulih</text><text x="436" y="{Hh - 3}" text-anchor="end" fill="#475569">p = peluang bayar model</text></g></svg>')
    last = U[-1]
    if last["n"]:
        chip, oranye = f'&gt; 2 th: {pct(last["pe"])} pulih', True
    else:
        chip, oranye = f'Terbesar: {max(U, key=lambda u: u["pe"])["kel"]}', False
    return f'<div class="g-card">{h2("Tunggakan vs Pemulihan per Umur", chip, oranye)}{"".join(o)}</div>'


def kartu_peta(R, koord):
    kw = R["kanwil"]
    top3 = {x["nama"] for x in kw[:3]}
    data = [{"nama": x["nama"], "lon": koord[x["nama"]][0], "lat": koord[x["nama"]][1], "est": x["est"],
             "top": x["top"], "label": rp(x["est"]), "utama": x["nama"] in top3}
            for x in kw if x["nama"] in koord]
    mx = kw[0]["est"] if kw and kw[0]["est"] else 1
    g = "grid-template-columns: 118px 1fr 78px 44px; gap: 6px; align-items: center; white-space: nowrap"
    rows = [f'<div style="display: grid; {g}; font-size: 10.5px; font-weight: 700; color: #475569; letter-spacing: .4px; '
            f'text-transform: uppercase"><span>Kanwil</span><span></span><span style="text-align: right">Estimasi</span>'
            f'<span style="text-align: right">Nopol</span></div>']
    for i, x in enumerate(kw[:6]):
        hi = i < 3
        rows.append(f'<div style="display: grid; {g}; color: {"#0F172A" if hi else "#475569"}"><span style="font-weight: {800 if hi else 500}">{esc(x["nama"])}</span>'
                    f'<div style="height: 14px; border-radius: 4px; background: {BIRU if hi else BIRU_M}; width: {x["est"] / mx * 100:.0f}%"></div>'
                    f'<b style="text-align: right">{rp(x["est"])}</b><span style="text-align: right; font-size: 11px">{koma(x["top"], 0)}</span></div>')
    daftar = f'<div style="display: flex; flex-direction: column; gap: 9px; font-size: 12px">{"".join(rows)}</div>'
    peta = (f'<div id="peta" class="g-peta" data-titik=\'{esc(json.dumps(data))}\'>'
            f'<div class="g-peta-muat">Memuat peta…</div></div>')
    return (f'<div class="g-card">{h2("Estimasi Pemulihan per Kantor Wilayah", "Top 3 = " + pct(R["kanwil_top3"]))}'
            f'<div class="g-peta-row">{peta}{daftar}</div>'
            f'<div style="font-size: 11px; color: #475569">Kolom "Nopol" = jumlah nopol prioritas di Kanwil tersebut.</div></div>')


def kartu_golongan(R):
    G, k = R["golongan"], R["k"]
    tot = sum(g["est"] for g in G) or 1
    mx = (G[0]["est"] if G else 0) or 1
    dua = [g["gol"] for g in G[:2]]
    porsi2 = sum(g["est"] for g in G[:2]) / tot
    g_ = "grid-template-columns: 30px 1fr 64px 44px 58px; gap: 8px; align-items: center"
    rows = [f'<div style="display: grid; {g_}; font-size: 10.5px; font-weight: 700; color: #475569; letter-spacing: .4px; '
            f'text-transform: uppercase"><span>Gol</span><span>Estimasi pemulihan</span><span></span><span style="text-align: right">Peluang</span>'
            f'<span style="text-align: right">Nopol</span></div>']
    for g in G:
        hi = g["gol"] in dua
        rows.append(f'<div style="display: grid; {g_}; font-size: 12px; color: {"#0F172A" if hi else "#475569"}"><b>{esc(g["gol"])}</b>'
                    f'<div style="height: 13px; border-radius: 5px; background: #F1F5F9"><div style="height: 100%; width: {max(g["est"] / mx * 100, .8):.1f}%; '
                    f'border-radius: 5px; background: {BIRU if hi else ABU}"></div></div><b style="text-align: right">{rp(g["est"])}</b>'
                    f'<span style="text-align: right; font-size: 11px">p {pct(g["p"])}</span><span style="text-align: right; font-size: 11px">{koma(g["top"], 0)}</span></div>')
    chip = f'{" + ".join(dua)} = {pct(porsi2)}' if len(dua) == 2 else (f'{dua[0]} = 100%' if dua else "-")
    return f'<div class="g-card">{h2("Estimasi per Golongan", chip)}<div style="display: flex; flex-direction: column; gap: 7px">{"".join(rows)}</div></div>'


def kartu_kepemilikan(R):
    P = R["kepemilikan"]
    kos = {"n": 0, "nom": 0, "est": 0, "p": 0}
    po, bu = P.get("Perorangan", kos), P.get("Badan Usaha", kos)

    def stack(label, a, b):
        s = (a + b) or 1
        pa, pb = a / s * 100, b / s * 100
        kiri = f'Perorangan {koma(pa, 0)}%' if pa >= 25 else ""
        kanan = f'{koma(pb, 0)}%' if pb >= 6 else ""
        return (f'<div style="display: flex; flex-direction: column; gap: 5px"><span style="font-size: 12px; font-weight: 700; color: #475569">{label}</span>'
                f'<div style="display: flex; height: 26px; border-radius: 8px; overflow: hidden; font-size: 12px; font-weight: 800">'
                f'<div style="width: {pa:.1f}%; background: #BFDBFE; color: #0B1F3A; display: flex; align-items: center; padding-left: 10px; white-space: nowrap">{kiri}</div>'
                f'<div style="width: {pb:.1f}%; background: {BIRU}; color: #FFFFFF; display: flex; align-items: center; justify-content: center">{kanan}</div></div></div>')
    tot_est = (po["est"] + bu["est"]) or 1

    def ubin(v, label, warna):
        return (f'<div style="background: #EFF6FF; border-radius: 12px; padding: 9px 12px"><div style="font-size: 20px; font-weight: 800; color: {warna}">{v}</div>'
                f'<div style="font-size: 11px; color: #475569; font-weight: 600">{label}</div></div>')
    judul = h2("Jenis Kepemilikan", "Badan Usaha " + pct(bu["est"] / tot_est) + " estimasi")
    return (f'<div class="g-card" style="justify-content: space-between">{judul}'
            f'{stack("Porsi nopol", po["n"], bu["n"])}{stack("Porsi tunggakan", po["nom"], bu["nom"])}{stack("Porsi estimasi pemulihan", po["est"], bu["est"])}'
            f'<div class="g-grid2">{ubin(pct(po["p"], 1), "peluang · Perorangan", "#3B82F6")}'
            f'{ubin(pct(bu["p"], 1), "peluang · Badan Usaha", BIRU)}</div></div>')


def kartu_tabel(rows, k, maks):
    """Tabel prioritas yang bisa diurutkan (klik judul kolom; diurutkan di browser oleh app.js)."""
    kol = [("Peringkat", "n"), ("Nopol", "s"), ("Kanwil", "s"), ("Gol", "s"), ("Umur (hari)", "n"), ("Tindakan", "s"),
           ("Peluang bayar", "n"), ("Tunggakan", "n"), ("Skor prioritas", "n"), ("Pendorong utama", "s")]
    th = "".join(f'<th data-tipe="{t}" data-kol="{i}" tabindex="0">{nm}<span class="g-panah"></span></th>' for i, (nm, t) in enumerate(kol))
    smax = (rows[0]["skor"] if rows else 0) or 1
    tr = []
    for i, r in enumerate(rows):
        tk = TK.get(r["tindakan"], (r["tindakan"], "#F1F5F9", "#334155"))
        umur = r["umur"] if r["umur"] == r["umur"] else -1  # NaN
        tr.append(
            f'<tr><td data-v="{i + 1}"><b>{i + 1}</b></td>'
            f'<td data-v="{esc(r["nopol"])}"><b>{esc(r["nopol"])}</b><div class="g-mini">{esc(r["id"])}</div></td>'
            f'<td data-v="{esc(r["kanwil"])}">{esc(r["kanwil"])}</td><td data-v="{esc(r["gol"])}">{esc(r["gol"])}</td>'
            f'<td data-v="{umur}" style="text-align: right">{koma(umur, 0) if umur >= 0 else "-"}</td>'
            f'<td data-v="{esc(tk[0])}"><span class="g-pill" style="background: {tk[1]}; color: {tk[2]}">{tk[0]}</span></td>'
            f'<td data-v="{r["p"]:.4f}"><div class="g-sel"><div class="g-tr"><div style="width: {r["p"] * 100:.0f}%; background: {BIRU}"></div></div><b>{pct(r["p"])}</b></div></td>'
            f'<td data-v="{r["nominal"]:.0f}" style="text-align: right">{rp(r["nominal"])}</td>'
            f'<td data-v="{r["skor"]:.0f}"><div class="g-sel"><div class="g-tr"><div style="width: {r["skor"] / smax * 100:.0f}%; background: #0B1F3A"></div></div><b>{rp(r["skor"])}</b></div></td>'
            f'<td data-v="{esc(r["pendorong"])}"><span class="g-pill" style="background: #EDE9FE; color: #5B21B6">{esc(r["pendorong"])}</span></td></tr>')
    ket = (f'Menampilkan {koma(len(rows), 0)} teratas dari {koma(k, 0)} nopol prioritas; unduh CSV untuk daftar lengkap.'
           if len(rows) < k else f'{koma(k, 0)} nopol prioritas.')
    return (f'<div class="g-card"><div class="g-baris">{h2("Peringkat Nopol", "klik judul kolom untuk mengurutkan", gaya="justify-content: flex-start")}'
            f'<a id="unduh" class="g-btn" href="#">⬇ Unduh {koma(k, 0)} nopol (CSV)</a></div>'
            f'<div class="g-tabel-wrap"><table class="g-t" id="tabel-prioritas"><thead><tr>{th}</tr></thead><tbody>{"".join(tr)}</tbody></table></div>'
            f'<div style="font-size: 11px; color: #475569">{ket}</div></div>')


def aksi(R):
    tt = R["tindakan_top"]
    mulai = ", ".join(esc(x["nama"]) for x in R["kanwil"][:3])
    return (f'<div class="g-aksi"><span style="font-size: 12px; color: #93C5FD; font-weight: 700">AKSI · {koma(R["k"], 0)} NOPOL TERATAS</span>'
            f'<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: 15px; font-weight: 800">'
            f'<span class="g-pill g-pill-l" style="background: #1D4ED8; color: #FFFFFF">{koma(tt.get("Kunjungan Petugas", 0), 0)} kunjungan</span>'
            f'<span class="g-pill g-pill-l" style="background: #3B82F6; color: #FFFFFF">{koma(tt.get("Telepon", 0), 0)} telepon</span>'
            f'<span class="g-pill g-pill-l" style="background: #93C5FD; color: #0B1F3A">{koma(tt.get("SMS/WA", 0), 0)} SMS/WA</span>'
            f'<span style="margin-left: 4px">mulai {mulai}</span></div>'
            f'<a href="#kinerja" class="g-link">Bisa dipercaya? Lihat ② Kinerja Model →</a></div>')


def isi_prioritas(R, rows, koord, maks_tabel):
    return (f'<div class="g-row g-r1">{kartu_profil(R)}{kartu_umur(R)}</div>'
            f'{kartu_peta(R, koord)}'
            f'<div class="g-row g-r2">{kartu_golongan(R)}{kartu_kepemilikan(R)}</div>'
            f'{kartu_tabel(rows, R["k"], maks_tabel)}{aksi(R)}')


# =================================================================== HALAMAN 2 ==
FITUR_PENDEK = {
    "rasio_bayar_historis": "Rasio bayar historis", "jenis_tindakan": "Jenis tindakan", "umur_tunggakan_hari": "Umur tunggakan",
    "kontak_valid": "Kontak valid", "program_pemutihan": "Program pemutihan", "belum_balik_nama": "Belum balik nama",
    "samsat_keliling_tersedia": "Samsat keliling", "kontak_sebelumnya": "Kontak sebelumnya", "alamat_valid": "Alamat valid",
    "pernah_lunas_setelah_ditagih": "Pernah lunas ditagih", "punya_akun_digital": "Akun digital", "tipe_daerah": "Tipe daerah",
    "kantor_wilayah": "Kantor Wilayah", "log_nominal": "Nominal", "jenis_kendaraan": "Golongan",
    "usia_kendaraan_tahun": "Usia kendaraan", "status_kepemilikan": "Kepemilikan", "riwayat_bayar": "Riwayat bayar",
    "kontak_le_30_hari": "Kontak ≤ 30 hari", "jumlah_tunggakan_sebelumnya": "Tunggakan sebelumnya",
    "jumlah_kendaraan_dimiliki": "Jumlah kendaraan", "kanal_bayar_terakhir": "Kanal bayar",
}
SINGKAT_MODEL = {"Gradient Boosting": "GB", "Regresi Logistik": "LR", "XGBoost": "XGBoost"}


def halaman_kinerja(M, K2, koef):
    tab = {r["model"]: r for r in M["tabel"]}
    pilih = tab[M["model_terpilih"]]
    bl = M["tabel"][0]
    lain = next(r for r in M["tabel"][1:] if r["model"] != M["model_terpilih"])
    (tn, fp), (fn, tp) = M["confusion"]
    npos, nn = tp + fn, tn + fp + fn + tp
    amb = pilih["ambang"]

    def lb(v):
        return koma(v, 2)
    bagian = [hero("Kinerja Model", "Prediksi Pembayaran",
                   f'{esc(M["model_terpilih"])} · dilatih di {esc(M.get("lingkungan", "?"))} {esc(M.get("dibuat", ""))} · '
                   f'diuji pada {koma(nn, 0)} nopol data uji yang tidak dipakai melatih model')]

    def bar(w, c, h=8):
        return (f'<div style="height: {h}px; border-radius: 999px; background: #F1F5F9; overflow: hidden">'
                f'<div style="height: 100%; width: {w:.1f}%; background: {c}; border-radius: 999px"></div></div>')
    benar4 = round(pilih["precision"] * 4)
    dots = "".join(f'<span style="width: 14px; height: 14px; border-radius: 50%; background: {BIRU if i < benar4 else "#E2E8F0"}"></span>' for i in range(4))
    bagian.append(f'''<div class="g-grid4">
<div class="g-st"><span class="l">PR-AUC</span><span class="v" style="color: {BIRU}">{lb(pilih["pr_auc"])}</span>{bar(pilih["pr_auc"] * 100, BIRU)}{bar(bl["pr_auc"] * 100, "#94A3B8")}<span class="c"><b>{koma(pilih["pr_auc"] / bl["pr_auc"], 1)}×</b> baseline ({lb(bl["pr_auc"])})</span></div>
<div class="g-st"><span class="l">Precision</span><span class="v">{pct(pilih["precision"])}</span><div style="display: flex; gap: 6px">{dots}</div><span class="c"><b>{benar4} dari 4</b> prediksi "bayar" benar</span></div>
<div class="g-st"><span class="l">Recall</span><span class="v">{pct(pilih["recall"])}</span>{bar(pilih["recall"] * 100, BIRU)}<span class="c"><b>{koma(tp, 0)} dari {koma(npos, 0)}</b> pembayar tertangkap</span></div>
<div class="g-st"><span class="l">Kalibrasi rupiah</span><span class="v">{pct(M["kalibrasi_rupiah"])}</span>{bar(M["kalibrasi_rupiah"] * 100, BIRU)}<span class="c">est. <b>{rp(K2["est_total"])}</b> · aktual <b>{rp(K2["aktual"])}</b></span></div>
</div>''')
    bagian.append(kartu_recovery(M))
    bagian.append(f'<div class="g-row g-r3">{kartu_metrik(M, pilih, lain, bl)}{kartu_cleansing(M)}</div>')
    kb = M["kalibrasi"]
    sel = sum(abs(b["pred"] - b["obs"]) * b["n"] for b in kb) / sum(b["n"] for b in kb)
    bagian.append(f'<div class="g-row g-r4">'
                  f'{kecil("Precision–Recall", "PR-AUC " + lb(pilih["pr_auc"]), svg_pr(M, pilih, bl, amb))}'
                  f'{kecil("Kalibrasi Peluang", "selisih " + pct(sel, 1), svg_kalibrasi(kb))}'
                  f'{kecil("Sebaran Peluang", koma(K2["hist0"][0], 0) + "% non-bayar &lt; 10%", svg_sebaran(K2))}</div>')
    bagian.append(f'<div class="g-row g-r5">{kartu_confusion(tn, fp, fn, tp, npos, amb)}{kartu_fitur(M)}</div>')
    bagian.append(kartu_koefisien(koef))
    bagian.append('''<div class="g-card" style="flex-direction: row; flex-wrap: wrap; align-items: center; gap: 8px; padding: 16px 22px">
<b style="font-size: 13px; color: #0B1F3A; margin-right: 4px">Batasan:</b>
<span class="g-pill g-pill-l" style="background: #FEF3C7; color: #92400E">Data dummy, bukan data Jasa Raharja</span>
<span class="g-pill g-pill-l" style="background: #F1F5F9; color: #334155">Nomor polisi fiktif (format TNKB)</span>
<span class="g-pill g-pill-l" style="background: #F1F5F9; color: #334155">Efek tindakan bias seleksi</span>
<span class="g-pill g-pill-l" style="background: #F1F5F9; color: #334155">Efek Kanwil fiktif</span>
<span class="g-pill g-pill-l" style="background: #F1F5F9; color: #334155">Perlu uji ulang dengan data nyata</span></div>''')
    return "".join(bagian)


def kartu_recovery(M):
    R = M["recovery"]
    q = R.get("persen_k") or [k / R["k"][-1] * 100 for k in R["k"]]
    HR, XM = 300, 50.0                       # sumbu x: 0–50% nopol ditindak
    X = lambda v: 50 + 880 * min(v, XM) / XM
    Y0, Y1 = 20, HR - 30
    Y = lambda v: Y1 - (Y1 - Y0) * v / 100
    pts = lambda seq: " ".join(f"{X(a):.1f},{Y(v):.1f}" for a, v in zip(q, seq) if a <= XM)
    q0 = 12.5 if 12.5 in q else q[len(q) // 3]
    i = q.index(q0)
    m, n_ = R["model"][i], R["nominal"][i]
    o = [f'<svg viewBox="0 0 960 {HR}" class="g-svg" role="img" aria-label="Recovery at K">',
         '<g stroke="#EEF2F7">' + "".join(f'<line x1="50" y1="{Y(v):.1f}" x2="930" y2="{Y(v):.1f}"/>' for v in (25, 50, 75, 100)) + "</g>",
         f'<line x1="50" y1="{Y1}" x2="930" y2="{Y1}" stroke="#94A3B8"/>',
         f'<g font-size="12" fill="#475569" {FONT}>' + "".join(f'<text x="42" y="{Y(v) + 4:.1f}" text-anchor="end">{v}%</text>' for v in (0, 50, 100))
         + "".join(f'<text x="{X(a):.0f}" y="{Y1 + 20}" text-anchor="middle">{a}%</text>' for a in (0, 10, 20, 30, 40))
         + f'<text x="930" y="{Y1 + 20}" text-anchor="end">50% nopol ditindak</text></g>',
         f'<polygon fill="rgba(29,78,216,.10)" points="50,{Y1} {pts(R["model"])} 930,{Y1}"/>',
         f'<polyline fill="none" stroke="{ORANYE}" stroke-width="3.5" points="{pts(R["nominal"])}"/>',
         f'<polyline fill="none" stroke="{BIRU}" stroke-width="5" stroke-linejoin="round" points="{pts(R["model"])}"/>',
         f'<line x1="{X(q0)}" y1="{Y0}" x2="{X(q0)}" y2="{Y1}" stroke="#0B1F3A" stroke-dasharray="4 4"/>']
    for v, c, w, dy in [(m, BIRU, 70, 2), (n_, ORANYE, 62, -8)]:
        y = Y(v)
        o.append(f'<circle cx="{X(q0)}" cy="{y:.1f}" r="7" fill="#FFFFFF" stroke="{c}" stroke-width="3.5"/>'
                 f'<rect x="{X(q0) + 14}" y="{y + dy - 13:.1f}" width="{w}" height="24" rx="12" fill="{c}"/>'
                 f'<text x="{X(q0) + 14 + w / 2}" y="{y + dy + 4:.1f}" text-anchor="middle" font-size="13" font-weight="800" fill="#FFFFFF" {FONT}>{koma(v, 0)}%</text>')
    o.append(f'<g font-size="12" font-weight="600" {FONT}><rect x="640" y="{Y(30):.0f}" width="14" height="5" rx="2" fill="{BIRU}"/>'
             f'<text x="660" y="{Y(30) + 6:.0f}" fill="#0F172A">Skor model</text><rect x="760" y="{Y(30):.0f}" width="14" height="5" rx="2" fill="{ORANYE}"/>'
             f'<text x="780" y="{Y(30) + 6:.0f}" fill="#0F172A">Nominal terbesar</text></g></svg>')
    chip = f"{koma(q0, 1).replace(',0', '')}% nopol: {koma(m, 0)}% vs {koma(n_, 0)}%"
    return f'<div class="g-card">{h2("Recovery@K · Pelunasan Aktual yang Tertangkap", chip)}{"".join(o)}</div>'


def kartu_metrik(M, pilih, lain, bl):
    H = 350
    mm = [("PR-AUC", "pr_auc"), ("Precision", "precision"), ("Recall", "recall"), ("F1", "f1"), ("ROC-AUC", "roc_auc")]
    top, base = 36, H - 44
    s = base - top

    def lb(v):
        return koma(v, 2)
    o = [f'<svg viewBox="0 0 560 {H}" class="g-svg" role="img" aria-label="Perbandingan metrik model">']
    for t, l in [(1, "1"), (.5, "0,5"), (0, "0")]:
        y = base - t * s
        o.append(f'<line x1="40" y1="{y:.1f}" x2="556" y2="{y:.1f}" stroke="{"#94A3B8" if t == 0 else "#EEF2F7"}"/>'
                 f'<text x="34" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#475569" {FONT}>{l}</text>')
    for i, (nama, key) in enumerate(mm):
        x = 58 + i * 100
        for j, (v, c, tc) in enumerate([(lain[key], "#93C5FD", "#334155"), (pilih[key], BIRU, BIRU)]):
            xx, hh = x + j * 38, v * s
            o.append(f'<rect x="{xx}" y="{base - hh:.1f}" width="34" height="{hh:.1f}" rx="4" fill="{c}"/>'
                     f'<text x="{xx + 17}" y="{base - hh - 6:.1f}" text-anchor="middle" font-size="11" font-weight="800" fill="{tc}" {FONT}>{lb(v)}</text>')
        o.append(f'<text x="{x + 36}" y="{base + 18}" text-anchor="middle" font-size="12" font-weight="700" fill="#0F172A" {FONT}>{nama}</text>')
    yb = base - bl["pr_auc"] * s
    o.append(f'<line x1="52" y1="{yb:.1f}" x2="138" y2="{yb:.1f}" stroke="{ORANYE}" stroke-width="2.5" stroke-dasharray="5 4"/>'
             f'<text x="95" y="{base + 34}" text-anchor="middle" font-size="11" font-weight="800" fill="#C2410C" {FONT}>baseline {lb(bl["pr_auc"])}</text>')
    o.append(f'<g font-size="11" {FONT}><rect x="300" y="{H - 14}" width="10" height="10" rx="2" fill="#93C5FD"/><text x="314" y="{H - 5}" fill="#334155">{esc(lain["model"])}</text>'
             f'<rect x="420" y="{H - 14}" width="10" height="10" rx="2" fill="{BIRU}"/><text x="434" y="{H - 5}" fill="#334155">{esc(pilih["model"])}</text></g></svg>')
    cv = M["cv"].get(pilih["model"], {}).get("mean")
    chip = f"{SINGKAT_MODEL.get(pilih['model'], pilih['model'])} dipilih" + (f" (CV {lb(cv)})" if cv else "")
    return f'<div class="g-card">{h2("Perbandingan Model", chip)}{"".join(o)}</div>'


def kartu_cleansing(M):
    H2 = 320
    mb = {(r["model"].replace(" ", ""), r["data latih"]): r["PR-AUC"] for r in M["mentah_vs_bersih"]}
    pasangan = [(nm, key) for nm, key in [("Regresi L.", "RegresiLogistik"), ("Gradient B.", "GradientBoosting"), ("XGBoost", "XGBoost")]
                if (key, "MENTAH") in mb]
    nilai = [mb[(key, t)] for _, key in pasangan for t in ("MENTAH", "BERSIH")]
    lo, hi = min(nilai + [.70]) - .01, max(nilai + [.86]) + .01
    YS = lambda v: 40 + (H2 - 90) * (hi - v) / (hi - lo)

    def lb(v):
        return koma(v, 2)
    o = [f'<svg viewBox="0 0 400 {H2}" class="g-svg" role="img" aria-label="PR-AUC sebelum dan sesudah cleansing">']
    v = math.ceil(lo * 20) / 20
    while v <= hi:
        o.append(f'<line x1="70" y1="{YS(v):.1f}" x2="330" y2="{YS(v):.1f}" stroke="#EEF2F7"/><text x="62" y="{YS(v) + 4:.1f}" text-anchor="end" font-size="12" fill="#475569" {FONT}>{lb(v)}</text>')
        v += .05
    o.append(f'<line x1="120" y1="28" x2="120" y2="{H2 - 44}" stroke="#94A3B8"/><line x1="290" y1="28" x2="290" y2="{H2 - 44}" stroke="#94A3B8"/>'
             f'<g font-size="13" font-weight="800" {FONT} text-anchor="middle"><text x="120" y="{H2 - 22}" fill="#C2410C">Data mentah</text>'
             f'<text x="290" y="{H2 - 22}" fill="{BIRU}">Setelah cleansing</text></g>')
    naik = [0.0]
    for (nm, key), c, dy in zip(pasangan, [BIRU, BIRU_M, "#0B1F3A"], [-8, 16, 30]):
        a, b = mb[(key, "MENTAH")], mb[(key, "BERSIH")]
        naik.append(b - a)
        o.append(f'<line x1="120" y1="{YS(a):.1f}" x2="290" y2="{YS(b):.1f}" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
                 f'<circle cx="120" cy="{YS(a):.1f}" r="8" fill="{ORANYE}" stroke="#FFFFFF" stroke-width="2"/><circle cx="290" cy="{YS(b):.1f}" r="8" fill="{c}" stroke="#FFFFFF" stroke-width="2"/>'
                 f'<g font-size="12" font-weight="800" {FONT}><text x="108" y="{YS(a) + 4:.1f}" text-anchor="end" fill="#C2410C">{lb(a)}</text>'
                 f'<text x="302" y="{YS(b) + dy:.1f}" fill="{c}">{lb(b)} <tspan font-weight="600" fill="#334155">{nm}</tspan></text></g>')
    o.append("</svg>")
    return f'<div class="g-card">{h2("Efek Cleansing", f"+{lb(max(naik))} PR-AUC")}{"".join(o)}</div>'


W3, H3, X0, X1, YT, YB = 340, 300, 46, 328, 14, 246
XX = lambda v: X0 + (X1 - X0) * v
YY = lambda v: YB - (YB - YT) * v


def _sumbu(xl, yl, xt, yt):
    return (f'<g stroke="#EEF2F7"><line x1="{X0}" y1="{YY(1)}" x2="{X1}" y2="{YY(1)}"/><line x1="{X0}" y1="{YY(.5)}" x2="{X1}" y2="{YY(.5)}"/>'
            f'<line x1="{XX(.5)}" y1="{YT}" x2="{XX(.5)}" y2="{YB}"/></g><line x1="{X0}" y1="{YB}" x2="{X1}" y2="{YB}" stroke="#94A3B8"/>'
            f'<line x1="{X0}" y1="{YT}" x2="{X0}" y2="{YB}" stroke="#94A3B8"/><g font-size="12" fill="#475569" {FONT}>'
            + "".join(f'<text x="{X0 - 6}" y="{YY(v) + 4}" text-anchor="end">{yt[v]}</text>' for v in (0, .5, 1))
            + f'<text x="{X0}" y="{YB + 18}" text-anchor="middle">{xt[0]}</text><text x="{XX(.5)}" y="{YB + 18}" text-anchor="middle">{xt[.5]}</text>'
            f'<text x="{X1}" y="{YB + 18}" text-anchor="end">{xt[1]}</text><text x="{(X0 + X1) / 2}" y="{H3 - 4}" text-anchor="middle" font-weight="600">{xl}</text>'
            f'<text x="12" y="{(YT + YB) / 2}" text-anchor="middle" font-weight="600" transform="rotate(-90 12 {(YT + YB) / 2})">{yl}</text></g>')


def svg_pr(M, pilih, bl, amb):
    pc = sorted(M["pr_curve"], key=lambda t: (t[0], -t[1]))
    pl = " ".join(f"{XX(r):.1f},{YY(p):.1f}" for r, p in pc)
    lb = lambda v: koma(v, 2)
    return (f'<svg viewBox="0 0 {W3} {H3}" class="g-svg" role="img" aria-label="Kurva precision-recall">'
            + _sumbu("recall", "precision", {0: "0", .5: "0,5", 1: "1"}, {0: "0", .5: "0,5", 1: "1"})
            + f'<polygon fill="rgba(29,78,216,.10)" points="{XX(0)},{YB} {pl} {XX(1)},{YB}"/><polyline fill="none" stroke="{BIRU}" stroke-width="3.5" stroke-linejoin="round" points="{pl}"/>'
            f'<line x1="{X0}" y1="{YY(bl["pr_auc"]):.1f}" x2="{X1}" y2="{YY(bl["pr_auc"]):.1f}" stroke="{ORANYE}" stroke-width="2.5" stroke-dasharray="6 5"/>'
            f'<text x="{X0 + 8}" y="{YY(bl["pr_auc"]) - 7:.1f}" font-size="12" font-weight="700" fill="#C2410C" {FONT}>baseline {lb(bl["pr_auc"])}</text>'
            f'<circle cx="{XX(pilih["recall"]):.1f}" cy="{YY(pilih["precision"]):.1f}" r="6" fill="#FFFFFF" stroke="#0B1F3A" stroke-width="3"/>'
            f'<text x="{XX(pilih["recall"]) - 10:.1f}" y="{YY(pilih["precision"]) + 22:.1f}" text-anchor="end" font-size="12" font-weight="800" fill="#0B1F3A" {FONT}>ambang {lb(amb)}</text></svg>')


def svg_kalibrasi(kb):
    pts = " ".join(f'{XX(b["pred"]):.1f},{YY(b["obs"]):.1f}' for b in kb)
    nmax = max(b["n"] for b in kb) or 1
    titik = "".join(f'<circle cx="{XX(b["pred"]):.1f}" cy="{YY(b["obs"]):.1f}" r="{5 + 9 * math.sqrt(b["n"] / nmax):.1f}" fill="{BIRU}" fill-opacity=".85" stroke="#FFFFFF" stroke-width="2"/>' for b in kb)
    return (f'<svg viewBox="0 0 {W3} {H3}" class="g-svg" role="img" aria-label="Kalibrasi peluang">'
            + _sumbu("peluang prediksi", "bayar aktual", {0: "0%", .5: "50%", 1: "100%"}, {0: "0%", .5: "50%", 1: "100%"})
            + f'<line x1="{X0}" y1="{YB}" x2="{X1}" y2="{YT}" stroke="#94A3B8" stroke-width="2" stroke-dasharray="6 5"/>'
            f'<polyline fill="none" stroke="{BIRU}" stroke-width="2.5" points="{pts}"/>{titik}'
            f'<text x="{X1}" y="{YB - 10}" text-anchor="end" font-size="11" fill="#475569" {FONT}>besar titik = jumlah nopol</text></svg>')


def svg_sebaran(K2):
    b1, b0 = K2["hist1"], K2["hist0"]
    mid, sc, bw, gp = 148, 100 / 25, 26, 28.2
    xe = 30 + 9 * gp + bw
    o = [f'<svg viewBox="0 0 {W3} {H3}" class="g-svg" role="img" aria-label="Sebaran peluang pembayar dan bukan pembayar">']
    o += [f'<rect x="{30 + i * gp:.1f}" y="{mid - min(v, 25) * sc:.1f}" width="{bw}" height="{min(v, 25) * sc:.1f}" rx="3" fill="{BIRU}"/>' for i, v in enumerate(b1)]
    o += [f'<rect x="{30 + i * gp:.1f}" y="{mid + 2}" width="{bw}" height="{min(v, 25) * sc:.1f}" rx="3" fill="{ORANYE}"/>' for i, v in enumerate(b0)]
    o.append(f'<line x1="26" y1="{mid + 1}" x2="{xe + 4:.0f}" y2="{mid + 1}" stroke="#94A3B8"/>'
             f'<g font-size="12" font-weight="800" {FONT}><text x="{30 + bw + 6}" y="{mid + 94}" fill="#C2410C">{koma(b0[0], 0)}%</text>'
             f'<text x="{30 + 9 * gp + bw / 2:.0f}" y="{mid - min(b1[-1], 25) * sc - 6:.0f}" text-anchor="middle" fill="{BIRU}">{koma(b1[-1], 0)}%</text></g>'
             f'<g font-size="12" font-weight="700" {FONT}><text x="30" y="20" fill="{BIRU}">▲ pembayar ({koma(K2["npos"], 0)})</text>'
             f'<text x="{xe:.0f}" y="{mid + 96}" text-anchor="end" fill="#C2410C">▼ bukan ({koma(K2["nneg"], 0)})</text></g>'
             f'<g font-size="12" fill="#475569" {FONT}><text x="30" y="{YB + 18}">0%</text><text x="{(30 + xe) / 2:.0f}" y="{H3 - 4}" text-anchor="middle" font-weight="600">peluang prediksi</text>'
             f'<text x="{xe:.0f}" y="{YB + 18}" text-anchor="end">100%</text></g></svg>')
    return "".join(o)


def kecil(judul, chip, svg):
    return f'<div class="g-card" style="padding: 18px">{h2(judul, chip)}{svg}</div>'


def kartu_confusion(tn, fp, fn, tp, npos, amb):
    return (f'<div class="g-card">{h2("Confusion Matrix", f"{koma(tp, 0)} dari {koma(npos, 0)} tertangkap")}'
            f'<div style="display: grid; grid-template-columns: 64px 1fr 1fr; grid-template-rows: auto 1fr 1fr; gap: 8px; flex: 1; font-size: 11px">'
            f'<span></span><span style="text-align: center; font-weight: 700; color: #475569">Prediksi bayar</span><span style="text-align: center; font-weight: 700; color: #475569">Prediksi tidak</span>'
            f'<span style="align-self: center; font-weight: 700; color: #475569">Aktual bayar</span>'
            f'<div class="g-cm" style="background: {BIRU}; color: #FFFFFF"><span class="n">{koma(tp, 0)}</span><span class="d">tertangkap · ambang {koma(amb, 2)}</span></div>'
            f'<div class="g-cm" style="background: #FFEDD5; color: #9A3412"><span class="n">{koma(fn, 0)}</span><span class="d">terlewat</span></div>'
            f'<span style="align-self: center; font-weight: 700; color: #475569">Aktual tidak</span>'
            f'<div class="g-cm" style="background: #FFEDD5; color: #9A3412"><span class="n">{koma(fp, 0)}</span><span class="d">tindakan sia-sia</span></div>'
            f'<div class="g-cm" style="background: #EFF6FF; color: #1E3A8A"><span class="n">{koma(tn, 0)}</span><span class="d">benar dilewati</span></div></div></div>')


def kartu_fitur(M):
    imp = list(M["importance"].items())[:10]
    mx = imp[0][1] or 1
    rows = []
    for i, (f, v) in enumerate(imp):
        hi = i < 3
        rows.append(f'<div style="display: grid; grid-template-columns: 150px 1fr 40px; gap: 8px; align-items: center; color: {"#0F172A" if hi else "#475569"}">'
                    f'<span style="font-weight: {800 if hi else 500}; white-space: nowrap">{FITUR_PENDEK.get(f, f)}</span>'
                    f'<div style="height: 15px; border-radius: 5px; background: {BIRU if hi else ABU}; width: {max(v, 0) / mx * 100:.0f}%"></div>'
                    f'<span style="text-align: right; font-size: 11px">{koma(v, 2)}</span></div>')
    tiga = ", ".join(("tindakan" if f == "jenis_tindakan" else FITUR_PENDEK.get(f, f).split()[0].lower()) for f, _ in imp[:3])
    return (f'<div class="g-card">{h2("Fitur Paling Berpengaruh", f"Top 3: {tiga}")}'
            f'<div style="display: flex; flex-direction: column; gap: 9px; font-size: 12px">{"".join(rows)}</div>'
            f'<div style="font-size: 11px; color: #475569">Penurunan PR-AUC bila nilai fitur diacak (permutation importance)</div></div>')


def _nama_koef(n):
    for f in sorted(FITUR_PENDEK, key=len, reverse=True):
        if n == f:
            return FITUR_PENDEK[f]
        if n.startswith(f + "_"):
            return f'{FITUR_PENDEK[f]}: {n[len(f) + 1:].replace("Kantor Wilayah ", "")}'
    return n


def kartu_koefisien(koef, n=12):
    item = list(koef.items())[:n]
    mx = max((abs(v) for _, v in item), default=1) or 1
    rows = []
    for nm, v in item:
        w = abs(v) / mx * 50
        bar = (f'<div style="position: absolute; top: 3px; height: 14px; border-radius: 4px; background: {BIRU if v > 0 else ORANYE}; '
               f'{"left: 50%" if v > 0 else "right: 50%"}; width: {w:.1f}%"></div>')
        rows.append(f'<div class="g-koef"><span>{esc(_nama_koef(nm))}</span>'
                    f'<div style="position: relative; height: 20px"><div style="position: absolute; left: 50%; top: 0; bottom: 0; width: 1px; background: #94A3B8"></div>{bar}</div>'
                    f'<b style="text-align: right; color: {BIRU if v > 0 else "#C2410C"}">{"+" if v > 0 else "−"}{koma(abs(v), 2)}</b></div>')
    return (f'<div class="g-card">{h2("Koefisien Regresi Logistik", f"{n} terbesar · log-odds")}'
            f'<div style="display: flex; flex-wrap: wrap; gap: 16px; font-size: 11px; color: #475569"><span><b style="color: {BIRU}">■</b> menaikkan peluang bayar</span>'
            f'<span><b style="color: {ORANYE}">■</b> menurunkan peluang bayar</span><span>fitur numerik per 1 simpangan baku</span></div>'
            f'<div style="display: flex; flex-direction: column; gap: 6px">{"".join(rows)}</div></div>')
