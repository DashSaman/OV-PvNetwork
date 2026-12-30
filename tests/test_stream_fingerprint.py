import hashlib
import unittest
import tracemalloc

from scripts import pvnetwork_lifecycle as life


class FingerprintTests(unittest.TestCase):
    def test_exact_legacy_format_and_duplicates(self):
        for rows in ([], [(1,)], [(4, "آزمایش", None), (1, b"\x00"), (1, b"\x00"), ("\n", -2)]):
            reference = hashlib.sha256("\n".join(sorted(map(life.canonical, rows))).encode()).hexdigest()
            for limit in (0, 70, 10**6):
                self.assertEqual(life.row_fingerprint(iter(rows), buffer_bytes=limit),
                                 {"count": len(rows), "rows_sha256": reference})

    def test_no_full_table_python_copy(self):
        tracemalloc.start()
        try:
            result = life.row_fingerprint((i, "z" * 2048) for i in range(6000))
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(6000, result["count"])
        self.assertLess(peak, 4 * 1024**2)
