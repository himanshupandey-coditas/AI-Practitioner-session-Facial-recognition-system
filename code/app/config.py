import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://facegate@127.0.0.1:5433/facegate")
SECRET_KEY = os.getenv("SECRET_KEY", "")          # signs sessions and invite codes
DATA_KEY = os.getenv("DATA_KEY", "")              # Fernet key for templates and captures
SOURCES_URL = os.getenv("SOURCES_URL", "http://sources:9000")
TIMEZONE = "Asia/Kolkata"
DRIVE_START = "2027-02-15"
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
SCHEDULER = os.getenv("SCHEDULER", "on") == "on"

# Editable by an admin at run time: key -> (default, minimum, maximum)
SETTINGS = {
    "match_threshold": (0.85, 0.50, 0.99),
    "close_match_gap": (0.05, 0.00, 0.30),
    "max_retries": (2, 0, 5),
    "barrier_close_seconds": (10, 1, 60),
    "sync_interval_minutes": (5, 1, 15),
    "early_entry_minutes": (60, 0, 240),
    "noshow_minutes": (30, 5, 240),
    "refused_image_days": (7, 1, 30),
    "candidate_template_hours": (24, 1, 24),
    "audit_retention_days": (365, 30, 3650),
}
LANES = (1, 2)
MODULES = ("m1_data_sync", "m2_enrolment", "m3_recognition", "m4_decision", "m5_gate",
           "m6_guard", "m7_audit", "m8_reporting", "m9_admin")
