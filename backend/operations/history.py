import time

from sqlalchemy import func, insert, literal, select

from backend.db.engine import SessionLocal
from backend.db.models import UsageHistory, User
from backend.operations.diagnostics import sample_volume


def record_usage_history():
    """Take a consistent sample without loading all users into the worker."""
    sample = select(
        User.uuid, func.coalesce(User.used, 0), User.total, literal(int(time.time()))
    ).where(User.uuid.is_not(None))
    with SessionLocal.begin() as db:
        try:
            sample_volume(db)
        except OSError:
            pass  # A missing filesystem sample must never suppress accounting.
        db.execute(insert(UsageHistory.__table__).from_select(
            ["user_uuid", "used", "total", "sampled_at"], sample
        ))
