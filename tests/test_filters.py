"""
Tests für die Filter-Logik. Ausführen im Projektordner mit:

    python -m unittest discover tests
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import filters  # noqa: E402

CASES_FILE = os.path.join(os.path.dirname(__file__), "filter_cases.json")


class TestFilters(unittest.TestCase):
    def test_gemeinsame_faelle(self):
        """Dieselben Fälle prüft auch tests/test_filter.mjs für die Web-App."""
        with open(CASES_FILE, encoding="utf-8") as f:
            data = json.load(f)
        for case in data["cases"]:
            with self.subTest(case["name"]):
                result = filters.filter_songs(data["songs"], case["rule"])
                self.assertEqual([s["id"] for s in result], case["expect"])

    def test_parse_rule(self):
        rule = filters.parse_rule(["Dinner, Chill"], ["Hip-Hop ausser Kanye, Party", "Reggae"])
        self.assertEqual(rule, {
            "include": ["Dinner", "Chill"],
            "exclude": [
                {"tag": "Hip-Hop", "unless": ["Kanye", "Party"]},
                {"tag": "Reggae", "unless": []},
            ],
        })


if __name__ == "__main__":
    unittest.main()
