import os
from pathlib import Path
import subprocess
import sys
from unittest import TestCase

ROOT=Path(__file__).resolve().parents[1]


class NativeAccountingTests(TestCase):
    def test_pending_handshakes_do_not_become_users_or_billable_sessions(self):
        code=r'''
import sys,tempfile,pathlib,json,sqlite3
sys.path.insert(0,'node-agent')
from core.service.accounting import UsageLedger,parse_status
from core.service import user_managment as users
with tempfile.TemporaryDirectory() as d:
 root=pathlib.Path(d);path=root/'usage.db';ledger=UsageLedger(path)
 pending='CLIENT_LIST,UNDEF,127.0.0.1:2000,,,1649,62,now,1'
 connected='CLIENT_LIST,UNDEF-Lab,127.0.0.1:2000,10.44.0.2,,120,80,now,1'
 status=root/'status'
 users.settings.openvpn_status_file=str(status)
 users.settings.accounting_file=None
 for sep in (',','\t'):
  text=(pending+'\n'+connected+'\nEND\n').replace(',',sep)
  samples=parse_status(text,require_complete=True)
  assert [s['name'] for s in samples]==['UNDEF-Lab'],samples
  status.write_text(text)
  assert users.get_users_usage().users=={'UNDEF-Lab':200}
  ledger.observe(samples)
 with sqlite3.connect(path) as db:
  db.execute('INSERT INTO sessions VALUES(?,?,?,?)',('historical','UNDEF',1649,62))
 spool=root/'spool';spool.mkdir()
 (spool/'pending.json').write_text(json.dumps(dict(samples[0],name='UNDEF')))
 ledger.consume_spool(spool)
 assert not list(spool.iterdir())
 assert ledger.totals()=={'users':{'UNDEF-Lab':200},'users_rx':{'UNDEF-Lab':120},'users_tx':{'UNDEF-Lab':80}}
 with sqlite3.connect(path) as db:
  assert db.execute('SELECT id FROM sessions WHERE name=?',('UNDEF',)).fetchall()==[('historical',)]
'''
        result=subprocess.run([sys.executable,'-c',code],cwd=ROOT,env={**os.environ,'API_KEY':'ci-node-key-not-production-32bytes'},capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_reconnect_final_bytes_parallel_sessions_restart_and_replay(self):
        code=r'''
import sys,tempfile,pathlib,json
sys.path.insert(0,'node-agent')
from core.service.accounting import UsageLedger
with tempfile.TemporaryDirectory() as d:
 path=pathlib.Path(d)/'usage.db';ledger=UsageLedger(path)
 first={'name':'demo','remote':'127.0.0.1:1000','since':1,'rx':100,'tx':50}
 ledger.observe([first]);assert ledger.totals()['users']['demo']==150
 first.update(rx=200,tx=80);ledger.observe([first]);ledger.observe([first])
 second={'name':'demo','remote':'127.0.0.1:1001','since':2,'rx':500,'tx':200}
 ledger.observe([second]);assert ledger.totals()['users']['demo']==980
 ledger=UsageLedger(path);assert ledger.totals()['users']['demo']==980
 first.update(rx=250,tx=90);spool=pathlib.Path(d)/'spool';spool.mkdir()
 (spool/'sample.json').write_text(json.dumps(first));ledger.consume_spool(spool)
 assert ledger.totals()=={'users':{'demo':1040},'users_rx':{'demo':750},'users_tx':{'demo':290}}
 assert not list(spool.iterdir());ledger.observe([first]);assert ledger.totals()['users']['demo']==1040
 assert path.stat().st_mode&0o777==0o600
'''
        result=subprocess.run([sys.executable,'-c',code],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
