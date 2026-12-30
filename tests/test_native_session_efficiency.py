"""Exercise native sampling and the callback protocol with synthetic sessions only."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
HEADER = """
import asyncio, json, os, sys, tempfile, threading, time, urllib.error
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, "node-agent")
from core.service import sessions, accounting, user_managment as users
from core.config import settings
settings.panel_url = "https://controller.example.invalid"
"""


class SessionEfficiencyTests(unittest.TestCase):
    def child(self, script):
        result = subprocess.run([sys.executable, "-c", HEADER + script], cwd=ROOT, timeout=30,
                                env={**os.environ, "API_KEY": "fixture-local-key-for-native-agent"},
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_idle_sampling_spool_replay_and_explicit_reports(self):
        self.child(r'''
with tempfile.TemporaryDirectory() as d:
    p = Path(d)
    settings.accounting_file = str(p / "usage.db")
    settings.openvpn_status_file = str(p / "status")
    spool = p / "journal"
    spool.mkdir()
    settings.accounting_spool_dir = str(spool)
    (p / "status").write_text("CLIENT_LIST,user-Lab,127.0.0.1:123,,,50,60,now,1\nEND\n")
    with patch.object(accounting.UsageLedger, "totals", side_effect=AssertionError("history read")):
        ledger = users.sample_user_usage()
        first = Path(settings.accounting_file).stat().st_mtime_ns
        users.sample_user_usage()
        assert first == Path(settings.accounting_file).stat().st_mtime_ns
    assert users.get_users_usage().users == {"user-Lab": 110}
    for i in range(100):
        (spool / f"{i}.json").write_text(json.dumps(
            dict(name="user-Lab", remote="127.0.0.1:123", since=1, rx=i, tx=120-i)))
    (spool / "invalid.json").write_text("null")
    with patch.object(ledger, "observe", side_effect=OSError("disk unavailable")):
        try: ledger.consume_spool(spool)
        except OSError: pass
        else: raise AssertionError("commit failure swallowed")
    assert len(list(spool.iterdir())) == 101
    with patch.object(ledger, "observe", wraps=ledger.observe) as observe:
        ledger.consume_spool(spool)
        assert observe.call_count == 1
    assert list(spool.iterdir()) == [spool / "invalid.json"]
    assert users.get_users_usage().users == {"user-Lab": 219}
    # A new event arriving at the same path must survive retirement of the old one.
    event = spool / "new.json"
    data = dict(name="user-Lab", remote="127.0.0.1:123", since=1, rx=200, tx=100)
    event.write_text(json.dumps(data))
    original = ledger.observe
    def replace(rows):
        original(rows)
        other = spool / "replace.tmp"
        other.write_text(json.dumps(dict(data, rx=300)))
        os.replace(other, event)
    with patch.object(ledger, "observe", side_effect=replace):
        ledger.consume_spool(spool)
    assert event.is_file()
    assert users.get_users_usage().users == {"user-Lab": 420}
    assert not event.exists()
''')

    def test_concurrent_reports_do_not_block_or_leave_a_stale_response(self):
        self.child(r'''
import importlib
r = importlib.import_module("core.routers.router")
async def check():
    loop = asyncio.get_running_loop()
    released = threading.Event()
    entered = asyncio.Event()
    def read():
        loop.call_soon_threadsafe(entered.set)
        assert released.wait(3)
        return None
    with patch.object(r, "get_users_usage", side_effect=read) as report:
        calls = [asyncio.create_task(r.get_all_user_usage()) for _ in range(20)]
        await asyncio.wait_for(entered.wait(), 1)
        calls[0].cancel()
        await asyncio.sleep(.01)
        assert report.call_count == 1
        released.set()
        output = await asyncio.gather(*calls, return_exceptions=True)
        assert isinstance(output[0], asyncio.CancelledError)
        assert all(x.success for x in output[1:])
        assert (await r.get_all_user_usage()).success
        assert report.call_count == 2
asyncio.run(check())
''')

    def test_batched_calls_at_scale_and_legacy_fallback(self):
        self.child(r'''
class Response:
    status = 200
    def __init__(self, data): self.data = data
    def __enter__(self): return self
    def __exit__(self, *exc): pass
    def read(self, n): return json.dumps(self.data).encode()[:n]

samples = [dict(name=f"user{i}-Lab", remote=f"127.0.0.1:{1000+i}", since=i) for i in range(5000)]
def wire(req, timeout):
    action = req.full_url.split("/")[-1]
    packet = json.loads(req.data)
    calls.append(action)
    if action == "heartbeat-batch":
        if unsupported: raise urllib.error.HTTPError(req.full_url, unsupported, "", {}, None)
        assert 1 <= len(packet["sessions"]) <= 100
        return Response(dict(success=True, results=[dict(s, status=200) for s in packet["sessions"]]))
    if action == "snapshot": assert len(packet["sessions"]) == count
    return Response({})
with patch.object(sessions, "open_controller", side_effect=wire), patch.object(sessions, "terminate_session") as kill:
    for count, unsupported, expected in [(0,0,1),(1,0,2),(100,0,2),(1000,0,11),(4096,0,42),
                                         (5000,0,50),(10,404,12),(10,405,12)]:
        calls = []
        with patch.object(sessions, "status_samples", return_value=samples[:count]):
            assert sessions.synchronize() == (0 if count > 4096 else 200)
        assert len(calls) == expected, (count, calls)
        assert calls.count("snapshot") == (count <= 4096)
        assert calls.count("heartbeat") == (count if unsupported or count == 1 else 0)
    kill.assert_not_called()
''')

    def test_response_must_match_every_identity_before_acting(self):
        self.child(r'''
from io import BytesIO
samples = [dict(name=f"user{i}-Lab", remote=f"127.0.0.1:{i}", since=i) for i in (1,2)]
items = [dict(common_name=x["name"],remote_addr=x["remote"]) for x in samples]
good = [dict(items[0], status=403), dict(items[1], status=200)]
class Response(BytesIO): status = 200
for bad in (list(reversed(good)), good[:1], good + good, [good[0], {}],
            [good[0], dict(items[1], status=200.0)], "bad"):
    response = Response(json.dumps(dict(success=True, results=bad)).encode())
    with patch.object(sessions,"open_controller",return_value=response), \
         patch.object(sessions,"status_samples",return_value=samples), \
         patch.object(sessions,"terminate_session") as kill,patch.object(sessions,"callback") as old:
        assert sessions.synchronize() == 0
        kill.assert_not_called()
        old.assert_not_called()
for failure in (TimeoutError(), urllib.error.HTTPError("https://example.invalid",403,"",{},None)):
    with patch.object(sessions,"open_controller",side_effect=failure), \
         patch.object(sessions,"status_samples",return_value=samples), \
         patch.object(sessions,"terminate_session") as kill,patch.object(sessions,"callback") as old:
        assert sessions.synchronize() == 0
        kill.assert_not_called()
        old.assert_not_called()
with patch.object(sessions,"open_controller",return_value=Response(json.dumps(dict(success=True,results=good)).encode())), \
     patch.object(sessions,"status_samples",return_value=samples), \
     patch.object(sessions,"terminate_session") as kill,patch.object(sessions,"callback",return_value=200):
    assert sessions.synchronize() == 200
    kill.assert_called_once_with(samples[0], samples)
for invalid in ("CLIENT_LIST,truncated\nEND\n", "CLIENT_LIST,demo,127.0.0.1:10,,,1,2,now,1\n"):
    assert accounting.parse_status(invalid,require_complete=True) is None
''')
