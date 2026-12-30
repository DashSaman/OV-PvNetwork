import time

from sqlalchemy import func, insert, literal, select

from backend.db.engine import SessionLocal
from backend.db.models import UsageHistory, User


def record_usage_history():
    """Take a consistent sample without loading all users into the worker."""
    sample = select(
        User.uuid, func.coalesce(User.used, 0), User.total, literal(int(time.time()))
    ).where(User.uuid.is_not(None))
    with SessionLocal.begin() as db:
        db.execute(insert(UsageHistory.__table__).from_select(
            ["user_uuid", "used", "total", "sampled_at"], sample
        ))
