import logging
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from backend import logger


class DiagnosticTests(unittest.TestCase):
    def test_tail_and_interleaved_rotation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'app.log'
            with patch.object(logger, 'LOG_FILE', str(path)):
                self.assertEqual([], logger.get_10_logs())
                with path.open('wb') as stream:
                    stream.seek(150 * 1024**2)
                    stream.write(b'\n' + b'line\n' * 12)
                self.assertEqual(['line\n'] * 10, logger.get_10_logs())
                handlers = [logger.DiagnosticLog(path, maxBytes=128, backupCount=3, delay=True) for _ in range(2)]
                try:
                    handlers[0].emit(logging.makeLogRecord({'msg': 'آزمایش' * 100}))
                    self.assertLessEqual(path.stat().st_size, 128)
                    for n in range(180):
                        handlers[n % 2].emit(logging.makeLogRecord({'msg': 'test-message-' + str(n)}))
                finally:
                    for handler in handlers:
                        handler.close()
                self.assertEqual(len(list(Path(tmp).glob('*'))), 4)
                for generation in Path(tmp).iterdir():
                    self.assertLessEqual(generation.stat().st_size, 128, generation.name)
                self.assertEqual('test-message-179\n', logger.get_10_logs()[-1])
