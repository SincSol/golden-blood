import unittest
import sys
import json
from pathlib import Path
from compatibility import FIELDS, REQUIRED, TARGETS, catalog, level, table


class Publication(unittest.TestCase):
    def test_publication(self):
        doc = Path(__file__).resolve().parents[2] / "docs/compatibility.md"
        self.assertIn(table(catalog()), doc.read_text())
        for row in catalog():
            identity = [row[k] for k in FIELDS]
            prefix = f"{row['variant']} | {row['target']} | {row['compiler']} | "
            line, = [line for line in doc.read_text().splitlines() if line.startswith(prefix)]
            self.assertIn(row["partner"], line)
            self.assertIn(row["host"], line)
            self.assertIn(row["summary"], line)
            for evidence in row["evidence"]:
                self.assertEqual(evidence["tuple"], identity)
                self.assertIn(evidence["job"], line)

    def test_demotion(self):
        for target in TARGETS:
            row = dict(catalog()[0], target=target, owner="SincSol/golden-blood",
                       driver="synthetic-driver", floor="synthetic-floor")
            key = [row[k] for k in FIELDS]
            row["evidence"] = [dict(kind=kind, tuple=key, job=catalog()[0]["evidence"][0]["job"])
                               for kind in sorted(REQUIRED)]
            self.assertEqual(level(row), "official")
            failure = dict(row["evidence"][0], kind="failed-startup")
            self.assertEqual(level(dict(row, evidence=row["evidence"] + [failure])), "planned")
            for field in FIELDS:
                self.assertEqual(level({**row, field: "other"}), "planned")
            for receipt in row["evidence"]:
                partial = [item for item in row["evidence"] if item != receipt]
                self.assertEqual(level(dict(row, evidence=partial)), "planned")

    def test_receipts_cannot_cross_hosts(self):
        row = dict(catalog()[0], target="android", owner="SincSol/golden-blood",
                   host="avd", floor="28", driver="fixture")
        identity = [row[k] for k in FIELDS]
        row["evidence"] = [dict(kind=k, tuple=identity.copy(), job=catalog()[0]["evidence"][0]["job"])
                           for k in sorted(REQUIRED)]
        self.assertEqual(level(row), "official")
        build, = [r for r in row["evidence"] if r["kind"] == "build"]
        build["tuple"][FIELDS.index("host")] = "linux cross-compiler"
        self.assertEqual(level(row), "planned")

    def test_native_submission_receipts(self):
        bench = Path(__file__).resolve().parents[1]
        sys.path.insert(0, str(bench / "runtime"))
        import desktop_pair

        doc = (bench.parent / "docs/compatibility.md").read_text()
        for target in ("macos", "windows", "linux"):
            row, = [r for r in catalog() if r["variant"] == "zrowui" and r["target"] == target]
            receipt, = [e for e in row["evidence"] if e["kind"] == "submission"]
            record = json.loads((bench / "results/zrowui" / (target + ".json")).read_text())
            self.assertEqual(receipt["tuple"], record["identity"])
            self.assertEqual(receipt["job"], record["job"])
            for pair in record["pairs"]:
                for lane in ("bare", "attached"):
                    sample = pair[lane]
                    self.assertGreater(sample["first_ns"], 0)
                    self.assertEqual(len(sample["frame_ns"]), 12)
                    self.assertEqual(len(sample["dispatch_ns"]), 12)
                    for frame, call in zip(sample["frame_ns"], sample["dispatch_ns"]):
                        self.assertTrue(frame > 0 and 0 <= call <= frame)
            result = desktop_pair.compare(record["pairs"])
            self.assertEqual(record["summary"], result)
            desktop_pair.check(result)
            first, late = result["first_p95_ns"], result["late"]
            self.assertIn(f"/zrowui/{target}.json) | {first['bare']} / {first['attached']} | "
                          f"{result['dispatch_p95_ns']} | {late['bare']} / {late['attached']}", doc)

    def test_mac_submission_regression(self):
        bench = Path(__file__).resolve().parents[1]
        sys.path.insert(0, str(bench / "runtime"))
        import desktop_pair

        folder = bench / "results/zrowui"
        pr = json.loads((folder / "macos.json").read_text())
        merged = json.loads((folder / "macos-main.json").read_text())
        revision = FIELDS.index("revision")
        self.assertNotEqual(pr["identity"][revision], merged["identity"][revision])
        for index, field in enumerate(FIELDS):
            if field != "revision":
                self.assertEqual(pr["identity"][index], merged["identity"][index])
        result = desktop_pair.compare(merged["pairs"])
        self.assertEqual(result, merged["summary"])
        self.assertEqual(result["added_ns"], 155_733_084)
        self.assertEqual(result["added_late"], 9)
        with self.assertRaisesRegex(RuntimeError, "Desktop budget exceeded"):
            desktop_pair.check(result)
        # Keep the two independent failures visible even if the other metric passes.
        for field in ("added_ns", "added_late"):
            with self.assertRaisesRegex(RuntimeError, "Desktop budget exceeded"):
                desktop_pair.check(dict(result, **{field: 0}))
        for record, expected in ((pr, [11, 6]), (merged, [4, 13])):
            self.assertEqual([sum(pair[lane]["frame_ns"][3] > 16_666_667 for pair in record["pairs"])
                              for lane in ("bare", "attached")], expected)
        self.assertIn(merged["job"], (bench.parent / "docs/compatibility.md").read_text())

    def test_short_pairs(self):
        directory = Path(__file__).resolve().parents[1] / "results/linux-x64"
        rows = [json.loads(line) for line in (directory / "counter.jsonl").read_text().splitlines()]
        self.assertEqual(len(rows), 8)
        doc = (directory.parents[2] / "docs/compatibility.md").read_text()
        for number in range(4):
            pair = [r for r in rows if r["pair"] == number]
            if number % 2:
                pair.reverse()
            a, b = pair
            self.assertEqual((a["lane"], b["lane"]), ("bare", "attached"))
            self.assertEqual(b["dev_bytes"] - a["dev_bytes"], 4888)
            for row in pair:
                self.assertGreaterEqual(row["idle_ns"], 5_000_000_000)
                self.assertEqual((row["ticks"], row["ticks_per_second"]), (0, 100))
            ms = (b["visible_upper_ns"] - a["visible_upper_ns"]) / 1e6
            self.assertIn(f'{number} | {ms:.3f} | {b["end_rss"] - a["end_rss"]}', doc)

    def test_ambiguous_or_untrusted(self):
        row = catalog()[0]
        with self.assertRaisesRegex(ValueError, "GB641"):
            table([row, row])
        with self.assertRaisesRegex(ValueError, "GB642"):
            table([dict(row, evidence=[{"job": "https://example.org"}])])


if __name__ == "__main__":
    unittest.main()
