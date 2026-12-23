from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from audit import audit
from make_fixture import make_bag


class AuditTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.bag = Path(directory.name) / "fixture with spaces.db3"
        make_bag(self.bag)

    def test_dropped_sample_and_endpoints(self):
        report = audit(self.bag, "/camera", "/touch", 2_000_000)
        self.assertEqual(report["within_tolerance"], 3)
        self.assertEqual(report["outside_tolerance_timestamps_ns"], [66_000_000])
        self.assertEqual(report["max_nearest_offset_ns"], 34_000_000)
        self.assertEqual(report["largest_sample_gap_ns"], 69_000_000)

    def test_missing_topic(self):
        with self.assertRaisesRegex(ValueError, "/missing"):
            audit(self.bag, "/camera", "/missing", 1)

    def test_cli_exit_status_and_read_only(self):
        original = self.bag.read_bytes()
        for tolerance, status in [(2_000_000, 1), (34_000_000, 0)]:
            result = subprocess.run(
                [sys.executable, "audit.py", str(self.bag), "/camera", "/touch",
                 "--tolerance-ns", str(tolerance)],
                cwd=Path(__file__).parent, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, status, result.stderr)
        self.assertEqual(self.bag.read_bytes(), original)
