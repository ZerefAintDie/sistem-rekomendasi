"""FastAPI app: static files, templates, and one TraceService loaded at startup."""
import os
import sys
import threading
from contextlib import asynccontextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from fastapi.templating import Jinja2Templates  # noqa: E402

from app import formatting  # noqa: E402
from app.services import TraceService  # noqa: E402

APP_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))
formatting.register(templates.env)


@asynccontextmanager
async def lifespan(app: FastAPI):
    service = TraceService(os.environ.get("REACTA_APP_CONFIG", "configs/app.yaml"))
    app.state.service = service
    # Load in the background so the page can show its loading state meanwhile.
    threading.Thread(target=service.load, daemon=True).start()
    yield


app = FastAPI(title="Replikasi REACTA", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=2048)   # trace pages carry every vector value as text
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")

from app.routes import router  # noqa: E402

app.include_router(router)
