import subprocess
import sys
import unittest
from unittest.mock import patch

import simulator_idle as idle


class SimulatorIdle(unittest.TestCase):
    def test_only_expected_process(self):
        with self.assertRaises(ValueError):
            idle.CounterProcess("app", "other: 123")
        with patch.object(subprocess, "check_output", return_value="Sat Jan 2 12:00:00 2027 /other"):
            with self.assertRaises(ValueError):
                idle.CounterProcess("app", "app: 123")
        rows = ["Sat Jan 2 12:00:00 2027 /Test Device/GBProbe"] * 2
        rows.append("Sat Jan 2 12:01:00 2027 /Test Device/GBProbe")
        with patch.object(subprocess, "check_output", side_effect=rows):
            proc = idle.CounterProcess("app", "app: 123")
            self.assertIsNone(proc.poll())
            self.assertIsNotNone(proc.poll())

    def test_reject_incomplete_samples(self):
        counters = dict(cpu_ticks=10, rss=4096, package_wakes=1, interrupt_wakes=3)
        row = dict(elapsed_ns=600_000_000_000, before=counters, after=counters, executable_bytes=4)
        idle.verify_idle(row)
        for change in (dict(elapsed_ns=1), dict(executable_bytes=0), dict(after=dict(counters, rss=0)),
                       dict(after=dict(counters, cpu_ticks=9)), dict(after=dict(counters, package_wakes=0))):
            with self.assertRaises(ValueError):
                idle.verify_idle(dict(row, **change))

    @unittest.skipUnless(sys.platform == "darwin", "macOS process counters")
    def test_real_child_counters(self):
        with subprocess.Popen([sys.executable, "-u", "-c", "import time; print(1); time.sleep(15)"],
                              stdout=subprocess.PIPE) as child:
            try:
                self.assertEqual(child.stdout.readline(), b"1\n")
                self.assertGreater(idle.mac_counters(child)["rss"], 0)
            finally:
                child.terminate()


if __name__ == "__main__":
    unittest.main()
