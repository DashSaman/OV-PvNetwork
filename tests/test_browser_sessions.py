import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi import HTTPException, Response
from starlette.requests import Request

from backend.auth import auth, browser_sessions as store
from backend.config import config
from backend.routers import security


def request(cookie="", origin="https://demo.invalid", site="same-origin", header="1"):
    headers = {"host": "demo.invalid", "origin": origin, "sec-fetch-site": site,
               "x-pvnetwork-browser": header, "cookie": store.COOKIE + "=" + cookie}
    return Request({"type": "http", "scheme": "https", "path": "/api/security/sessions",
                    "headers": [(k.encode(), v.encode()) for k, v in headers.items()]})


class SessionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = patch.dict(os.environ, PVNETWORK_STATE_DIR=directory.name)
        env.start()
        self.addCleanup(env.stop)
        self.actor = {"username": config.ADMIN_USERNAME, "type": "main_admin"}

    def login(self):
        response = Response()
        body = store.create(request(), response, self.actor)
        self.assertNotIn("access_token", body)
        cookie = response.headers["set-cookie"]
        for flag in ("Secure", "HttpOnly", "SameSite=strict", "Path=/"):
            self.assertIn(flag, cookie)
        return cookie.split(";", 1)[0].split("=", 1)[1]

    def test_selective_revoke_expiry_and_logout(self):
        a, b = self.login(), self.login()
        actor = auth.get_current_user(None, None, request(a))
        rows = security.sessions(actor).data
        self.assertEqual(len(rows), 2)
        self.assertEqual(1, sum(row["current"] for row in rows))
        self.assertNotIn(a, str(rows))
        ref = next(row["ref"] for row in rows if not row["current"])
        store.revoke(dict(actor, username="different"), ref)
        self.assertEqual(2, len(store.listing(actor)))
        security.revoke_session(ref, actor)
        with self.assertRaises(HTTPException):
            auth.get_current_user(None, None, request(b))
        with self.assertRaises(HTTPException):
            security.sessions(dict(actor, auth_kind="api_token"))
        with self.assertRaises(HTTPException):
            security.revoke_session(actor["session_ref"], actor)
        auth.logout(Response(), request(a), actor)
        with self.assertRaises(HTTPException):
            auth.get_current_user(None, None, request(a))
        c = self.login()
        with patch.object(store.time, "time", return_value=9999999999), self.assertRaises(HTTPException):
            store.current(request(c))

    def test_cross_origin_and_missing_csrf_header_rejected(self):
        cookie = self.login()
        for options in ({"site": "same-site"}, {"origin": "https://other.invalid"}, {"header": ""}):
            with self.assertRaises(HTTPException) as exc:
                auth.get_current_user(None, None, request(cookie, **options))
            self.assertEqual(403, exc.exception.status_code)
