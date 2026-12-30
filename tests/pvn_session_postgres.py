"""Isolated test cluster, no TCP or inherited connection settings."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


@contextmanager
def rehearsal_cluster():
    """Run an unprivileged restore in a fresh local cluster with no TCP listeners."""
    from sqlalchemy.engine import URL

    if os.name != "posix" or os.geteuid() == 0:
        raise ValueError("Run the rehearsal as an unprivileged account on an isolated recovery host")
    if not all(shutil.which(x) for x in ("initdb", "pg_ctl", "psql", "pg_restore")):
        raise ValueError("Add the PostgreSQL server and client tools to PATH")
    with tempfile.TemporaryDirectory(prefix="pvn-pg-") as home:
        root = Path(home)
        if len(os.fsencode(home)) > 80 or not re.fullmatch(r"/[A-Za-z0-9_./-]+", home):
            raise ValueError("Use a short, private temporary directory")
        # Discard ambient service, database, password, host and connection options.
        env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR", "LD_LIBRARY_PATH", "PYTHONHOME")
               if k in os.environ}
        env.update(HOME=home, PGHOST=home, PGPORT="5432", PGUSER="pvn_rehearsal", PGDATABASE="pvn_recovery",
                   PGCONNECT_TIMEOUT="5", PGPASSFILE=str(root / "no-password-file"))
        data = root / "data"

        def execute(*args, timeout=60):
            subprocess.run(args, check=True, env=env, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)

        execute("initdb", "--no-sync", "-D", data, "-U", "pvn_admin", "--auth-local=trust", "--auth-host=reject",
                "--encoding=UTF8", "--locale=C")
        control = ["pg_ctl", "-D", data, "-w", "-t", "45"]
        try:
            execute(*control, "-l", root / "postgres.log", "-o",
                    f"-c listen_addresses= -k {home} -p 5432 -c unix_socket_permissions=0700 -F", "start")
            for statement in ("CREATE ROLE pvn_rehearsal LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE",
                              "CREATE DATABASE pvn_recovery OWNER pvn_rehearsal"):
                execute("psql", "-X", "-U", "pvn_admin", "-d", "postgres", "-v", "ON_ERROR_STOP=1",
                        "-c", statement)
            url = URL.create("postgresql+psycopg", username=env["PGUSER"], database=env["PGDATABASE"],
                             host=home, port=5432)
            yield url, env
        finally:
            if (data / "postmaster.pid").exists():
                execute(*control, "-m", "fast", "stop")
