"""Tests for the SilverFox / ValleyRAT campaign dataset and static dashboard."""
import csv
import io
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
JSON_FILE = os.path.join(DATA, "silverfox_campaign.json")
HTML_FILE = os.path.join(ROOT, "docs", "index.html")


def load():
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


class TestDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = load()

    def test_top_level(self):
        d = self.doc
        self.assertEqual(d["schema_version"], "1.0")
        self.assertIn("SilverFox", d["family"])
        self.assertTrue(d["generated"])
        self.assertGreaterEqual(len(d["sources"]), 1)

    def test_ioc_types_and_values(self):
        allowed = {"sha256", "path", "registry", "registry_value", "service",
                   "scheduled_task", "device", "ioctl", "ip", "domain",
                   "url_path", "user_agent", "export", "pdb", "mutex", "guid"}
        rs = self.doc["iocs"]
        self.assertGreater(len(rs), 40)
        for i in rs:
            self.assertIn(i["type"], allowed)
            self.assertTrue(i["value"])
        # every sha256 is 64 hex chars and unique
        shas = [i["value"] for i in rs if i["type"] == "sha256"]
        self.assertEqual(len(shas), len(set(shas)))
        for h in shas:
            self.assertRegex(h, r"^[0-9A-F]{64}$")

    def test_only_published_ip(self):
        ips = [i["value"] for i in self.doc["iocs"] if i["type"] == "ip"]
        self.assertEqual(ips, ["8.218.106.149"])

    def test_counts_match(self):
        counts = {}
        for i in self.doc["iocs"]:
            counts[i["type"]] = counts.get(i["type"], 0) + 1
        self.assertEqual(counts, self.doc["ioc_counts"])

    def test_ttps(self):
        ts = self.doc["ttps"]
        self.assertGreaterEqual(len(ts), 20)
        for t in ts:
            self.assertRegex(t["technique_id"], r"^T\d{4}(\.\d{3})?$")
            self.assertTrue(t["tactic"])
            self.assertTrue(t["technique"])
            self.assertTrue(t["evidence"])

    def test_chain(self):
        cs = self.doc["chain"]
        self.assertGreaterEqual(len(cs), 6)
        shas = {i["value"] for i in self.doc["iocs"] if i["type"] == "sha256"}
        for s in cs:
            self.assertTrue(s["stage"] and s["name"] and s["detail"])
            if s["sha256"] is not None:
                self.assertIn(s["sha256"], shas)

    def test_encoding_constants(self):
        names = {e["name"] for e in self.doc["encoding_constants"]}
        for n in ("image_tail", "host_tail", "f.dat", "tad", "edge"):
            self.assertIn(n, names)

    def test_notes(self):
        self.assertTrue(self.doc["notes"]["defensive_use_only"])
        self.assertEqual(self.doc["notes"]["victim_ips_published"], 0)

    def test_csv_sync(self):
        with open(os.path.join(DATA, "iocs.csv"), "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(self.doc["iocs"]))
        with open(os.path.join(DATA, "ttps.csv"), "r", encoding="utf-8") as f:
            trows = list(csv.DictReader(f))
        self.assertEqual(len(trows), len(self.doc["ttps"]))


class TestDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = load()
        with open(HTML_FILE, "r", encoding="utf-8") as f:
            cls.html = f.read()

    def test_single_file(self):
        self.assertIn("<!doctype html>", self.html.lower())
        self.assertNotIn("__DATA__", self.html)
        self.assertNotIn("<script src=", self.html)
        self.assertNotIn("<link rel=stylesheet", self.html)

    def test_embedded_data(self):
        for h in ("6D6BA2BC9AD414837826F7278BC3E0116F1AEDA02D0C2284ED65819F5D9180A8",
                  "8.218.106.149", "T1204.002"):
            self.assertIn(h, self.html)
        self.assertIn(self.doc["family"], self.html)

    def test_no_victim_ip(self):
        for bad in ("1013", "20 province"):
            self.assertNotIn(bad, self.html)


if __name__ == "__main__":
    unittest.main()
