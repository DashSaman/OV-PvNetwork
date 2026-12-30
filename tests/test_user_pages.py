from datetime import date
import unittest

from sqlalchemy import create_engine, insert
from sqlalchemy.orm import Session

from backend.db.models import Base, User
from backend.routers.users import _user_page


class PageTests(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.db = Session(engine)
        self.addCleanup(self.db.close)
        self.actor = {"type": "admin", "username": "demo"}
        self.db.execute(insert(User), [
            dict(name=f"demo_{n:05}", uuid=str(n), owner="demo" if n < 9991 else "other",
                 used=n, total=10000 if n else 0, is_active=n % 2 == 0, expiry_date=date(2030, 1, 1))
            for n in range(10000)
        ])
        self.db.commit()

    def page(self, page=1, search="", sort="newest"):
        return _user_page(self.db, self.actor, {"9999": 9, "5": 3, "7": 1}, page, 10, search, sort)

    def test_large_pages_owner_changes_and_deletion(self):
        result = self.page()
        self.assertEqual(len(result["items"]), 10)
        self.assertEqual(result["stats"], {"total": 9991, "active": 4996, "inactive": 4995})
        self.assertEqual(result["items"][0].uuid, "9990")
        self.assertEqual(self.page(1000)["items"][0].uuid, "0")
        self.db.query(User).filter_by(uuid="9990").update({"owner": "other"})
        self.assertEqual(self.page()["items"][0].uuid, "9989")
        self.assertEqual(self.page(1000)["page"], 999)
        self.assertEqual(self.page(search="DEMO_0999")["matches"], 0)
        self.assertEqual(self.page(search="%")["matches"], 0)

    def test_stable_sorts_and_literal_search(self):
        for sort, first in (("expiry_late", "9990"), ("expiry_soon", "9990"), ("name_desc", "9990"),
                            ("oldest", "0"), ("name_asc", "0"), ("traffic_desc", "9990"),
                            ("remaining_desc", "0"), ("online_first", "5")):
            self.assertEqual(self.page(sort=sort)["items"][0].uuid, first)
        self.assertEqual(self.page(2, "DEMO_0000")["matches"], 10)
