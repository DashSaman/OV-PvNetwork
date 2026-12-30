from pathlib import Path
import tempfile
import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.db.models import SecuritySettings
from scripts.pvnetwork_lifecycle import backup_retention_days


class BackupRetentionRuntimeTests(unittest.TestCase):
    def test_native_retention_honors_the_panel_setting_including_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            url = f"sqlite:///{Path(tmp) / 'fixture.db'}"
            engine = create_engine(url)
            try:
                SecuritySettings.__table__.create(engine)
                for days in (14, 0, 3650):
                    with Session(engine) as db:
                        db.merge(SecuritySettings(id=1, backup_retention_days=days))
                        db.commit()
                    self.assertEqual(backup_retention_days({"DATABASE_URL": url}), days)
            finally:
                engine.dispose()
