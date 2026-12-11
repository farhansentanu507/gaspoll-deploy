// Dashboard GASPOLL (DATA DUMMY): filter, pindah halaman, peta, tabel yang bisa diurutkan.
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const pilihan = { kanwil: new Set(), golongan: new Set(), kepemilikan: new Set() };
  let OPSI = null, kinerjaTermuat = false, minta = 0, tunda = null, kManual = false;
  const fmt = (x) => Number(x).toLocaleString('id-ID');

  // ------------------------------------------------------------ util --------
  function muat(on) { $('#muat').hidden = !on; }
  function params(extra = {}) {
    const p = new URLSearchParams();
    for (const [nama, set] of Object.entries(pilihan)) for (const v of set) p.append(nama, v);
    const t = $('#tindakan').value;
    if (t && t !== 'Sesuai rencana') p.set('tindakan', t);
    const k = $('#k-angka').value;
    if (k) p.set('k', k);
    for (const [a, b] of Object.entries(extra)) p.set(a, b);
    return p;
  }

  // ------------------------------------------------------------ multiselect -
  function buatMultiselect(el, nilai) {
    const nama = el.dataset.nama, label = el.dataset.label, semua = el.dataset.semua;
    el.innerHTML = `<span>${label}</span><button type="button" class="g-ms-btn" aria-haspopup="true" aria-expanded="false"></button>
      <div class="g-ms-panel" hidden><input type="search" placeholder="Cari ${label.toLowerCase()}…" aria-label="Cari ${label}">
      <div class="g-ms-list"></div><div class="g-ms-aksi"><button type="button" data-a="bersih">Bersihkan</button><button type="button" data-a="tutup">Selesai</button></div></div>`;
    const btn = $('.g-ms-btn', el), panel = $('.g-ms-panel', el), list = $('.g-ms-list', el), cari = $('input', panel);
    const tampil = (v) => v.replace('Kantor Wilayah ', '');
    list.innerHTML = nilai.map((v) => `<label><input type="checkbox" value="${v}"> ${tampil(v)}</label>`).join('');
    const perbarui = () => {
      const n = pilihan[nama].size;
      btn.textContent = n === 0 ? semua : (n === 1 ? tampil([...pilihan[nama]][0]) : `${n} dipilih`);
    };
    perbarui();
    btn.addEventListener('click', () => {
      const buka = panel.hidden;
      $$('.g-ms-panel').forEach((p) => { p.hidden = true; });
      $$('.g-ms-btn').forEach((b) => b.setAttribute('aria-expanded', 'false'));
      panel.hidden = !buka; btn.setAttribute('aria-expanded', String(buka));
      if (buka) cari.focus();
    });
    cari.addEventListener('input', () => {
      const q = cari.value.toLowerCase();
      $$('label', list).forEach((l) => { l.hidden = !l.textContent.toLowerCase().includes(q); });
    });
    list.addEventListener('change', (e) => {
      const v = e.target.value;
      e.target.checked ? pilihan[nama].add(v) : pilihan[nama].delete(v);
      perbarui(); jadwal(!kManual);
    });
    panel.addEventListener('click', (e) => {
      const a = e.target.dataset.a;
      if (a === 'bersih') { pilihan[nama].clear(); $$('input[type=checkbox]', list).forEach((c) => { c.checked = false; }); perbarui(); jadwal(!kManual); }
      if (a === 'tutup') { panel.hidden = true; btn.setAttribute('aria-expanded', 'false'); }
    });
  }
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.g-ms')) { $$('.g-ms-panel').forEach((p) => { p.hidden = true; }); }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') $$('.g-ms-panel').forEach((p) => { p.hidden = true; });
  });

  // ------------------------------------------------------------ halaman 1 ---
  function jadwal(resetK = false) {
    clearTimeout(tunda);
    tunda = setTimeout(() => muatPrioritas(resetK), 250);
  }

  async function muatPrioritas(resetK = false) {
    const id = ++minta;
    muat(true);
    const p = params();
    if (resetK) p.delete('k');
    try {
      const r = await fetch('/api/prioritas?' + p.toString());
      const d = await r.json();
      if (id !== minta) return;                    // ada permintaan yang lebih baru
      $('#hero').innerHTML = d.hero;
      $('#isi').innerHTML = d.isi;
      const s = $('#k'), a = $('#k-angka');
      s.max = Math.max(d.n, 1); a.max = Math.max(d.n, 1);
      s.value = d.k; a.value = d.k;
      s.disabled = a.disabled = d.n <= 1;
      gambarPeta();
      pasangTabel();
      const u = $('#unduh');
      if (u) u.href = '/api/unduh?' + params({ k: d.k }).toString();
      if (!kManual) { s.value = d.k; a.value = d.k; }
    } catch (err) {
      $('#isi').innerHTML = `<div class="g-card">Gagal memuat data: ${err}</div>`;
    } finally {
      if (id === minta) muat(false);
    }
  }

  function gambarPeta() {
    const el = $('#peta');
    if (!el) return;
    const titik = JSON.parse(el.dataset.titik || '[]');
    if (!window.Plotly) { $('.g-peta-muat', el).textContent = 'Peta butuh koneksi internet (Plotly).'; return; }
    if (!titik.length) { $('.g-peta-muat', el).textContent = 'Tidak ada data peta.'; return; }
    const mx = Math.max(...titik.map((t) => t.est)) || 1;
    const urut = [...titik].sort((a, b) => b.est - a.est);
    const label = urut.slice(0, 5);
    Plotly.newPlot(el, [
      { type: 'scattergeo', mode: 'markers', lon: urut.map((t) => t.lon), lat: urut.map((t) => t.lat),
        text: urut.map((t) => `<b>${t.nama}</b><br>${t.label} · ${fmt(t.top)} nopol prioritas`), hovertemplate: '%{text}<extra></extra>',
        marker: { size: urut.map((t) => 8 + 40 * Math.sqrt(t.est / mx)), color: urut.map((t) => (t.utama ? '#1D4ED8' : '#60A5FA')),
          opacity: 0.8, line: { width: 1.2, color: '#FFFFFF' } } },
      { type: 'scattergeo', mode: 'text', lon: label.map((t) => t.lon), lat: label.map((t) => t.lat - 1.4),
        text: label.map((t) => `<b>${t.nama}</b> ${t.label}`), hoverinfo: 'skip',
        textfont: { size: 11, color: '#0B1F3A', family: 'Plus Jakarta Sans, Segoe UI, Arial' } },
    ], {
      geo: { projection: { type: 'mercator' }, lonaxis: { range: [94, 142] }, lataxis: { range: [-11.5, 7] }, resolution: 50,
        showland: true, landcolor: '#E2E8F0', showocean: false, showlakes: false, showcountries: true, countrycolor: '#FFFFFF',
        coastlinecolor: '#CBD5E1', showframe: false, bgcolor: 'rgba(0,0,0,0)' },
      height: 300, margin: { l: 0, r: 0, t: 0, b: 0 }, paper_bgcolor: 'rgba(0,0,0,0)', showlegend: false,
    }, { displayModeBar: false, responsive: true });
  }

  function pasangTabel() {
    const t = $('#tabel-prioritas');
    if (!t) return;
    const ths = $$('th', t);
    const urutkan = (th) => {
      const i = Number(th.dataset.kol), angka = th.dataset.tipe === 'n';
      const naik = th.dataset.arah !== 'naik';
      ths.forEach((h) => { delete h.dataset.arah; $('.g-panah', h).textContent = ''; h.removeAttribute('aria-sort'); });
      th.dataset.arah = naik ? 'naik' : 'turun';
      $('.g-panah', th).textContent = naik ? '▲' : '▼';
      th.setAttribute('aria-sort', naik ? 'ascending' : 'descending');
      const body = $('tbody', t);
      const baris = $$('tr', body);
      baris.sort((a, b) => {
        let x = a.children[i].dataset.v, y = b.children[i].dataset.v;
        if (angka) { x = Number(x); y = Number(y); return naik ? x - y : y - x; }
        return naik ? x.localeCompare(y, 'id') : y.localeCompare(x, 'id');
      });
      baris.forEach((r) => body.appendChild(r));
    };
    ths.forEach((th) => {
      th.addEventListener('click', () => urutkan(th));
      th.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); urutkan(th); } });
    });
  }

  // ------------------------------------------------------------ halaman 2 ---
  async function muatKinerja() {
    if (kinerjaTermuat) return;
    muat(true);
    try {
      const d = await (await fetch('/api/kinerja')).json();
      $('#kinerja').innerHTML = d.html;
      kinerjaTermuat = true;
    } finally { muat(false); }
  }

  // ------------------------------------------------------------ navigasi ----
  function rute() {
    const hal = location.hash === '#kinerja' ? 'kinerja' : 'prioritas';
    $('#hal-prioritas').hidden = hal !== 'prioritas';
    $('#hal-kinerja').hidden = hal !== 'kinerja';
    $('#tab-prioritas').classList.toggle('on', hal === 'prioritas');
    $('#tab-kinerja').classList.toggle('on', hal === 'kinerja');
    $('#tab-prioritas').setAttribute('aria-current', hal === 'prioritas' ? 'page' : 'false');
    $('#tab-kinerja').setAttribute('aria-current', hal === 'kinerja' ? 'page' : 'false');
    if (hal === 'kinerja') muatKinerja();
    window.scrollTo(0, 0);
  }

  // ------------------------------------------------------------ mulai -------
  async function mulai() {
    OPSI = await (await fetch('/api/opsi')).json();
    buatMultiselect($('[data-nama=kanwil]'), OPSI.kanwil);
    buatMultiselect($('[data-nama=golongan]'), OPSI.golongan);
    buatMultiselect($('[data-nama=kepemilikan]'), OPSI.kepemilikan);
    $('#tindakan').innerHTML = OPSI.tindakan.map((t) => `<option>${t}</option>`).join('');
    $('#tindakan').addEventListener('change', () => jadwal(!kManual));
    const s = $('#k'), a = $('#k-angka');
    s.max = a.max = OPSI.n; s.value = a.value = OPSI.k_awal;
    s.addEventListener('input', () => { kManual = true; a.value = s.value; jadwal(); });
    a.addEventListener('change', () => { kManual = true; s.value = a.value; jadwal(); });
    window.addEventListener('hashchange', rute);
    rute();
    await muatPrioritas();
  }
  mulai();
})();
