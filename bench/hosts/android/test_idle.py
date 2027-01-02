import unittest
from unittest.mock import patch

import idle


class Idle(unittest.TestCase):
    def test_require_same_foreground_process(self):
        for answers in (["456"], ["123", "topResumedActivity=other/Activity"]):
            with patch.object(idle, "adb", side_effect=answers), self.assertRaises(ValueError):
                idle.snapshot("sample", "123", 4096)
        fields = ["0"] * 22
        fields[11], fields[12], fields[19], fields[21] = "1", "2", "3", "4"
        with patch.object(idle, "adb", side_effect=["123", "topResumedActivity=sample/Activity",
                                                   "123 (name) " + " ".join(fields)]):
            self.assertEqual(idle.snapshot("sample", "123", 4096), (3, dict(cpu_ticks=3, rss=16384)))

    def test_fail_closed_and_stop_only_the_test_lane(self):
        first = (1, dict(cpu_ticks=1, rss=4096))
        for last in [(2, first[1]), (1, dict(cpu_ticks=0, rss=4096))]:
            with patch.object(idle, "adb", return_value="100") as adb, patch.object(idle, "sample"), \
                    patch.object(idle, "snapshot", side_effect=[first, last]), patch.object(idle.time, "sleep"), \
                    patch.object(idle.time, "monotonic_ns", side_effect=[0, 600_000_000_000]):
                with self.assertRaises(ValueError):
                    idle.measure("bare")
                adb.assert_called_with("shell", "am", "force-stop", "org.goldenblood.probe.nativehost.bare")


if __name__ == "__main__":
    unittest.main()
