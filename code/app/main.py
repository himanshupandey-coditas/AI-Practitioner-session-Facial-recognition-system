import logging
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from app import config, scheduler
from app.bootstrap import bootstrap, check_config
from app.db import SessionLocal, init_db
from app.web import routes_admin, routes_auth, routes_consent, routes_gate, routes_reports

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app):
    check_config()
    for attempt in range(30):                 # wait for PostgreSQL
        try:
            init_db()
            break
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)
    with SessionLocal() as db:
        bootstrap(db)
        db.commit()
    stop = threading.Event()
    if config.SCHEDULER:
        scheduler.start(stop)
    yield
    stop.set()


app = FastAPI(title="FaceGate", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(SessionMiddleware, secret_key=config.SECRET_KEY or "unset",
                   same_site="strict", max_age=8 * 3600)
for module in (routes_auth, routes_gate, routes_reports, routes_admin, routes_consent):
    app.include_router(module.router)


@app.get("/health")
def health():
    return {"status": "ok"}
