"""Reproduce the piped bootstrap and verify generated public and private entry points."""
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('installer', ROOT/'scripts/pvnetwork_install.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class FirstInstallTests(unittest.TestCase):
    @unittest.skipUnless(os.name == 'posix' and os.geteuid() == 0, 'isolated Linux root fixture')
    def test_piped_bootstrap_survives_apt_reading_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            for name in ('bash', 'mktemp', 'rm', 'ln'):
                (path/name).symlink_to('/usr/bin/'+name)
            for name, body in {
                'curl': 'echo reached-release-download; exit 28',
                'apt-get': 'while read -r line; do :; done\nif [[ $1 == install ]]; then ln -s /usr/bin/python3 "$lab/python3"; fi',
            }.items():
                tool = path/name
                tool.write_text('#!/bin/bash\n'+body+'\n')
                tool.chmod(0o755)
            self.assertFalse((path/'python3').exists())
            proc = subprocess.run(['/bin/bash','-s','--'],input=(ROOT/'install.sh').read_text(),
                                  env={'lab':tmp,'PATH':tmp},text=True,capture_output=True,timeout=10)
            self.assertIn('reached-release-download',proc.stdout,proc.stderr)
            self.assertEqual(proc.returncode,28)

    def test_exact_root_only_on_ready_proxy(self):
        for domain,tls in [(None,False),('panel.example.org',True)]:
            conf=installer.proxy_config(19000,'my-panel',18443,domain,tls)
            self.assertEqual(conf.count('location = / { absolute_redirect off; return 302 /my-panel/; }'),1)
            self.assertIn('location / { proxy_pass http://127.0.0.1:19000;',conf)
        pending=installer.proxy_config(19000,'my-panel',18443,'panel.example.org',False)
        self.assertNotIn('return 302',pending)
        self.assertIn('return 503',pending)

    def test_public_webroot_under_private_umask(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'acme'
            previous=os.umask(0o077)
            try:
                installer.prepare_acme_webroot(path)
                self.assertEqual(path.stat().st_mode & 0o777,0o755)
                path.chmod(0o700)
                installer.prepare_acme_webroot(path)
                self.assertEqual(path.stat().st_mode & 0o777,0o755)
                if os.name=='posix':
                    link=Path(tmp)/'linked'
                    link.symlink_to(path)
                    with self.assertRaises(ValueError):
                        installer.prepare_acme_webroot(link)
            finally:
                os.umask(previous)
