from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app import config


class Base(DeclarativeBase):
    pass


engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)

# Audit events can be added and, after the retention period, deleted. Never edited.
NO_EDIT = (
    """CREATE OR REPLACE FUNCTION events_no_update() RETURNS trigger AS $$
       BEGIN RAISE EXCEPTION 'audit events cannot be edited'; END $$ LANGUAGE plpgsql""",
    "DROP TRIGGER IF EXISTS events_no_update ON events",
    "CREATE TRIGGER events_no_update BEFORE UPDATE ON events FOR EACH ROW EXECUTE FUNCTION events_no_update()",
)


def init_db():
    from app import models  # noqa: F401  (registers the tables)
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        for statement in NO_EDIT:
            conn.execute(text(statement))
