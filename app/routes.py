"""Pages and JSON endpoints. Every number shown comes from a Trace."""
from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app import aliases
from app.main import templates
from app.player_view import parse_results, player_view
from app.services import LOADING, READY, NotFound
from reacta.config import resolve

router = APIRouter()

STEPS = [
    ("pilih", "Pilih user"),
    ("riwayat", "Riwayat sesi"),
    ("actr", "Komponen ACT-R"),
    ("pisa", "PISA"),
    ("baru", "Lagu baru"),
    ("skor", "Skor & ranking"),
    ("evaluasi", "Evaluasi"),
]


def _svc(request: Request):
    return request.app.state.service


def _home(request: Request, user_id=None, error: str = "", code: int = 200):
    svc = _svc(request)
    users = svc.users() if svc.status.state not in (LOADING,) and svc.bundle is not None else None
    return templates.TemplateResponse(request, "home.html", {
        "status": svc.status, "users": users, "user_id": user_id, "error": error,
        "steps": STEPS, "current": "pilih", "page": "home"}, status_code=code)


@router.get("/")
def home(request: Request, user: int | None = None):
    return _home(request, user_id=user)


@router.get("/lihat")
def lihat(request: Request, user: str = "", sesi: str = ""):
    svc = _svc(request)
    if svc.status.state != READY:
        return _home(request, error=svc.status.message, code=503)
    user = user.strip()
    if not user.isdigit():
        return _home(request, error="Isi ID user dengan angka, misalnya salah satu ID di daftar.", code=422)
    uid = int(user)
    try:
        targets = svc.targets(uid)
    except NotFound as err:
        return _home(request, user_id=uid, error=str(err), code=404)
    sesi = sesi.strip()
    sid = int(sesi) if sesi.isdigit() else targets[-1]["session_id"]
    return RedirectResponse(f"/trace/{uid}/{sid}#langkah-riwayat", status_code=303)


@router.get("/trace/{user_id}/{session_id}")
def trace_page(request: Request, user_id: int, session_id: int):
    svc = _svc(request)
    if svc.status.state == LOADING:
        return templates.TemplateResponse(request, "loading.html", {
            "status": svc.status, "steps": STEPS, "page": "loading"}, status_code=503)
    if svc.status.state != READY:
        return _home(request, user_id=user_id, error=svc.status.message, code=503)
    try:
        tr = svc.trace(user_id, session_id)
        targets = svc.targets(user_id)
    except NotFound as err:
        return _home(request, user_id=user_id, error=str(err), code=404)
    except Exception as err:  # trace could not be built
        return templates.TemplateResponse(request, "error.html", {
            "title": "Trace gagal dibuat", "message": f"{type(err).__name__}: {err}",
            "user_id": user_id, "steps": STEPS, "page": "error"}, status_code=500)
    return templates.TemplateResponse(request, "trace.html", {
        "t": tr, "is_toy": False, "targets": targets, "steps": STEPS, "page": "trace",
        "json_url": f"/api/trace/{user_id}/{session_id}"})


@router.get("/contoh")
def toy_page(request: Request):
    return templates.TemplateResponse(request, "trace.html", {
        "t": _svc(request).toy(), "is_toy": True, "targets": [], "steps": STEPS, "page": "toy",
        "json_url": "/api/contoh"})


# ---------------------------------------------------------------- JSON
@router.get("/api/status")
def api_status(request: Request):
    s = _svc(request).status
    return {"state": s.state, "message": s.message, "detail": s.detail,
            "checkpoint": s.checkpoint, "model_name": s.model_name, "info": s.info}


@router.get("/api/users")
def api_users(request: Request, q: str = Query("", max_length=40)):
    svc = _svc(request)
    if svc.bundle is None:
        return JSONResponse({"error": svc.status.message, "state": svc.status.state}, status_code=503)
    return svc.users(q)


@router.get("/api/users/{user_id}/targets")
def api_targets(request: Request, user_id: int):
    svc = _svc(request)
    if svc.bundle is None:
        return JSONResponse({"error": svc.status.message, "state": svc.status.state}, status_code=503)
    try:
        return {"user_id": user_id, "targets": svc.targets(user_id)}
    except NotFound as err:
        return JSONResponse({"error": str(err)}, status_code=404)


@router.get("/api/trace/{user_id}/{session_id}")
def api_trace(request: Request, user_id: int, session_id: int):
    svc = _svc(request)
    if svc.status.state != READY:
        return JSONResponse({"error": svc.status.message, "state": svc.status.state}, status_code=503)
    try:
        return svc.trace(user_id, session_id)
    except NotFound as err:
        return JSONResponse({"error": str(err)}, status_code=404)


@router.get("/api/player/{user_id}/{session_id}")
def api_player(request: Request, user_id: int, session_id: int):
    """Compact recommendation result for the React UI in web/."""
    svc = _svc(request)
    if svc.status.state != READY:
        return JSONResponse({"error": svc.status.message, "state": svc.status.state}, status_code=503)
    try:
        return player_view(svc.trace(user_id, session_id), aliases.current.track, aliases.current.user)
    except NotFound as err:
        return JSONResponse({"error": str(err)}, status_code=404)
    except Exception as err:  # trace could not be built
        return JSONResponse({"error": f"Rekomendasi gagal dihitung. {type(err).__name__}: {err}"},
                            status_code=500)


@router.get("/api/model-stats")
def api_model_stats():
    path = resolve("docs/RESULTS.md")
    rows = parse_results(path.read_text(encoding="utf-8")) if path.exists() else []
    if not rows:
        return JSONResponse({"error": "Tabel hasil di docs/RESULTS.md belum ada. "
                                      "Jalankan scripts/05_evaluate.py."}, status_code=404)
    return {"source": "docs/RESULTS.md", "models": rows}


@router.get("/api/contoh")
def api_toy(request: Request):
    return _svc(request).toy()
