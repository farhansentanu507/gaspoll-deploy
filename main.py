"""
Dashboard prediktif UC-03 · Prioritisasi target GASPOLL (DATA DUMMY) — FastAPI + HTML/CSS/JS.

Jalankan lokal:   uvicorn main:app --reload        lalu buka http://127.0.0.1:8000
Hugging Face:     lihat Dockerfile (port 7860)

Model dimuat sekali saat server menyala (models/*.joblib hasil Google Colab); tidak ada pelatihan ulang.
"""
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from layanan import Layanan

BASE = Path(__file__).resolve().parent
app = FastAPI(title="GASPOLL · Dashboard Prioritas (DATA DUMMY)", docs_url="/api/docs", redoc_url=None)
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
layanan = Layanan(BASE)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def beranda():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/api/opsi")
def opsi():
    return layanan.opsi()


@app.get("/api/prioritas")
def prioritas(kanwil: list[str] = Query(default=[]), golongan: list[str] = Query(default=[]),
              kepemilikan: list[str] = Query(default=[]), tindakan: str | None = None, k: int | None = None):
    return JSONResponse(layanan.prioritas(kanwil, golongan, kepemilikan, tindakan, k))


@app.get("/api/kinerja")
def kinerja():
    return {"html": layanan.kinerja()}


@app.get("/api/unduh")
def unduh(kanwil: list[str] = Query(default=[]), golongan: list[str] = Query(default=[]),
          kepemilikan: list[str] = Query(default=[]), tindakan: str | None = None, k: int | None = None):
    isi = layanan.unduh(kanwil, golongan, kepemilikan, tindakan, k)
    return Response(isi, media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="gaspoll_prioritas_DATA_DUMMY.csv"'})


@app.get("/api/info")
def info():
    return layanan.info()
