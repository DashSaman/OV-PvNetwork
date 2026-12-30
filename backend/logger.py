import logging
from logging.handlers import RotatingFileHandler
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(os.path.dirname(BASE_DIR), "data", "app.log")

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)


class DiagnosticLog(RotatingFileHandler):
    """Bound diagnostic logs independently of the database audit trail."""

    def _open(self):
        def private(path, flags):
            return os.open(path, flags | getattr(os, "O_NOFOLLOW", 0), 0o600)
        return open(self.baseFilename, self.mode, encoding=self.encoding, errors="backslashreplace", opener=private)

    def format(self, record):
        value = super().format(record)
        if self.maxBytes <= 0:
            return value
        limit = max(0, self.maxBytes - len(self.terminator.encode("utf-8")))
        encoded = value.encode("utf-8", errors="backslashreplace")
        if len(encoded) > limit:
            return encoded[:max(0, limit - 3)].decode("utf-8", errors="ignore") + "." * min(3, limit)
        return encoded.decode("utf-8")

    def shouldRollover(self, record):
        if self.stream is None:
            self.stream = self._open()
        # tell() may lag behind a second writer, and UTF-8 bytes differ from characters.
        size = os.fstat(self.stream.fileno()).st_size
        return self.maxBytes > 0 and size > 0 and (
            size + len((self.format(record) + self.terminator).encode("utf-8")) > self.maxBytes
        )

    def emit(self, record):
        if os.name != "posix":
            return super().emit(record)
        import fcntl
        try:
            # Sibling workers must reopen an inode rotated by another writer.
            directory = os.open(os.path.dirname(self.baseFilename), os.O_RDONLY | os.O_DIRECTORY)
            try:
                fcntl.flock(directory, fcntl.LOCK_EX)
                if self.stream is not None:
                    try:
                        current = os.path.samestat(os.fstat(self.stream.fileno()), os.lstat(self.baseFilename))
                    except FileNotFoundError:
                        current = False
                    if not current:
                        self.stream.close()
                        self.stream = None
                super().emit(record)
            finally:
                os.close(directory)
        except OSError:
            self.handleError(record)


logging.basicConfig(
    handlers=[DiagnosticLog(LOG_FILE, maxBytes=8 * 1024**2, backupCount=3, encoding="utf-8", delay=True)],
    format="{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
    level=logging.WARNING,
)

logger = logging.getLogger("AppLogger")


def get_10_logs():
    """Read at most 64 KiB, even after upgrading a server with a huge old log."""
    try:
        fd = os.open(LOG_FILE, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
        with os.fdopen(fd, "rb") as stream:
            start = max(0, stream.seek(0, os.SEEK_END) - 65536)
            stream.seek(start)
            chunk = stream.read(65536)
    except OSError:
        return []
    if start:
        chunk = chunk.partition(b"\n")[2]
    return chunk.decode("utf-8", errors="replace").splitlines(keepends=True)[-10:]
