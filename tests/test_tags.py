"""Tests für das Lesen/Schreiben der Tabelle (ohne Spotify)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tags  # noqa: E402


class TestTags(unittest.TestCase):
    def test_schreiben_und_lesen(self):
        songs = [
            {"uri": "spotify:track:1", "title": "Ä Lied", "artist": "X", "tags": {"Dinner"}},
            {"uri": "spotify:track:2", "title": "B; mit Semikolon", "artist": "Y", "tags": set()},
        ]
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tags.csv")
            tags.write_tags(path, ["Dinner", "Reggae"], songs)
            cats, read = tags.read_tags(path)
        self.assertEqual(cats, ["Dinner", "Reggae"])
        self.assertEqual(read, songs)

    def test_komma_tabelle_und_verschiedene_kreuze(self):
        text = "uri,Titel,Interpret,Dinner,Reggae\nspotify:track:1,A,X,X,0\nspotify:track:2,B,Y,,1\n"
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tags.csv")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            _, read = tags.read_tags(path)
        self.assertEqual([s["tags"] for s in read], [{"Dinner"}, {"Reggae"}])

    def test_merge_behaelt_kreuze(self):
        old = [
            {"uri": "u1", "title": "alt", "artist": "A", "tags": {"Dinner"}},
            {"uri": "weg", "title": "Entfernt", "artist": "B", "tags": {"Reggae"}},
        ]
        master = [
            {"uri": "neu", "title": "Neu", "artist": "C"},
            {"uri": "u1", "title": "Titel neu", "artist": "A"},
        ]
        merged, new_count, orphans = tags.merge_with_master(["Dinner", "Reggae"], old, master)
        self.assertEqual([s["uri"] for s in merged], ["neu", "u1", "weg"])
        self.assertEqual(merged[1]["tags"], {"Dinner"})
        self.assertEqual(merged[1]["title"], "Titel neu")
        self.assertEqual(new_count, 1)
        self.assertEqual([s["uri"] for s in orphans], ["weg"])


if __name__ == "__main__":
    unittest.main()
