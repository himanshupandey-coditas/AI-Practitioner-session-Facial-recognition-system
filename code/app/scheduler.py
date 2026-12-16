import logging
import threading
import time

from app.db import SessionLocal
from app.modules.m1_data_sync.adapters import default_sources
from app.modules.m1_data_sync.service import sync
from app.modules.m2_enrolment import service as enrolment
from app.modules.m7_audit import service as audit
from app.modules.m9_admin import service as admin
from app.modules.m9_admin import settings

log = logging.getLogger(__name__)


def run_jobs(db, sources=None):
    sync(db, *(sources or default_sources()))
    enrolment.purge_expired(db)
    audit.purge(db)


def start(stop: threading.Event):
    def loop():
        last_sync = last_sample = time.monotonic()
        while not stop.wait(5):
            try:
                with SessionLocal() as db:
                    if time.monotonic() - last_sample >= 60:
                        admin.sample_health(db)
                        enrolment.purge_expired(db)
                        last_sample = time.monotonic()
                    if time.monotonic() - last_sync >= 60 * settings.get(db, "sync_interval_minutes"):
                        run_jobs(db)
                        last_sync = time.monotonic()
                    db.commit()
            except Exception:
                log.exception("Scheduled job failed")

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    return thread
