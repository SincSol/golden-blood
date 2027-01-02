import copy
import hashlib
import unittest
import host_idle
from window_idle import LOGIC, check_cost, summary


class Idle(unittest.TestCase):
    def setUp(self):
        snapshot = dict(cpu_ticks=0, rss=1, package_wakes=0, interrupt_wakes=0)
        digest = hashlib.sha256(LOGIC.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        self.rows = [dict(target="darwin", lane=lane, logic_sha256=digest, elapsed_ns=600_000_000_000,
                          stripped_dev_bytes=1, before=snapshot.copy(), after=snapshot.copy())
                     for lane in ("bare", "attached")]

    def test_bad_evidence(self):
        for change in (dict(target="linux"), dict(lane="bare"), dict(logic_sha256="other"),
                       dict(elapsed_ns=599_999_999_999), dict(stripped_dev_bytes=0)):
            with self.assertRaises(ValueError):
                summary("darwin", [self.rows[0], dict(self.rows[1], **change)])
        for field in ("package_wakes", "interrupt_wakes", "cpu_ticks"):
            rows = copy.deepcopy(self.rows)
            del rows[0]["after"][field]
            with self.assertRaises(ValueError):
                summary("darwin", rows)
            rows[0]["after"][field] = 0
            rows[0]["before"][field] = 1
            with self.assertRaises(ValueError):
                summary("darwin", rows)

    def test_boundaries(self):
        result = summary("darwin", self.rows)
        for key, limit in (("added_before_rss", 5_000_000), ("added_after_rss", 5_000_000),
                           ("added_stripped_dev_bytes", 2_000_000)):
            check_cost(dict(result, **{key: limit}))
            with self.assertRaises(RuntimeError):
                check_cost(dict(result, **{key: limit + 1}))

    def test_cross_platform_counter_units(self):
        for target, rate in (("linux", 100), ("win32", 10_000_000)):
            source = LOGIC.read_bytes().replace(b"\r\n", b"\n")
            if target == "win32":
                source = source.replace(b"\n", b"\r\n")
            rows = copy.deepcopy(self.rows)
            for row in rows:
                row.update(target=target, logic_sha256=hashlib.sha256(source).hexdigest())
                for edge in ("before", "after"):
                    row[edge] = dict(cpu_ticks=1, rss=12, ticks_per_second=rate)
            self.assertEqual(summary(target, rows)["ticks_per_second"], rate)
            rows[1]["after"]["ticks_per_second"] += 1
            with self.assertRaises(ValueError):
                summary(target, rows)

    def test_host_samples_fail_closed(self):
        android = host_idle.load("android")
        android[1]["before"]["cpu_ticks"] = android[1]["after"]["cpu_ticks"] + 1
        with self.assertRaises(ValueError):
            host_idle.compare("android", android)
        chrome = host_idle.load("chrome")
        self.assertGreater(host_idle.compare("chrome", chrome)["end_delta"], 5_000_000)
        chrome[0]["elapsed_ns"] = 599_999_999_999
        with self.assertRaises(ValueError):
            host_idle.compare("chrome", chrome)
        windows = host_idle.load("windows-control")
        with self.assertRaises(ValueError):
            host_idle.check_workers(windows[:2])
        windows[1]["new_after_work"] = 1
        with self.assertRaises(ValueError):
            host_idle.check_workers(windows)

    def test_partial_memory_readings_do_not_count_as_zero(self):
        for change in (dict(renderers=2), dict(unavailable=1), dict(tree_pss=None),
                       dict(renderer_pss=0), dict(tree_pss=1)):
            rows = host_idle.load("chrome-pss")
            rows[0]["before_memory"].update(change)
            with self.assertRaises(ValueError):
                host_idle.chrome_memory(rows)

    def test_ios_clocks_and_footprint_are_independent(self):
        bare, attached = copy.deepcopy(self.rows)
        for row in (bare, attached):
            row["executable_bytes"] = 12
            for edge in ("before", "after"):
                row[edge]["footprint"] = 5
        attached["after"].update(footprint=3, rss=20)
        summary = host_idle.ios_memory([bare, attached])
        self.assertEqual(summary["rss"], [0, 19])
        self.assertEqual(summary["footprint"], [0, -2])
        attached["before"]["package_wakes"] = 10
        with self.assertRaises(ValueError):
            host_idle.ios_memory([bare, attached])

    def test_activity_is_visible(self):
        self.rows[1]["after"].update(cpu_ticks=3, package_wakes=1, interrupt_wakes=2)
        result = summary("darwin", self.rows)
        self.assertEqual([result[k]["attached"] for k in ("cpu_ticks", "package_wakes", "interrupt_wakes")],
                         [3, 1, 2])


if __name__ == "__main__":
    unittest.main()
