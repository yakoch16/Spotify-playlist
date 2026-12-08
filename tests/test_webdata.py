"""Tests für die Web-App-Daten."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import webdata  # noqa: E402


class TestWebdata(unittest.TestCase):
    def test_playlist_id(self):
        self.assertEqual(webdata.playlist_id(
            "https://open.spotify.com/playlist/7hhoUBJtYLdIpOVBKTjwuz?si=0fb94e&pt=c0d0"),
            "7hhoUBJtYLdIpOVBKTjwuz")
        self.assertEqual(webdata.playlist_id("spotify:playlist:abc123"), "abc123")
        self.assertEqual(webdata.playlist_id("abc123"), "abc123")

    def test_build(self):
        songs = [{"uri": "u1", "title": "A", "artist": "X", "tags": {"Reggae", "Dinner"}},
                 {"uri": "u2", "title": "B", "artist": "Y", "tags": set()}]
        data = webdata.build(["Dinner", "Reggae"], songs, {"Dinner": "pl1"}, "Für A – ", "m")
        self.assertEqual(data["categories"], [
            {"name": "Dinner", "playlist": "pl1", "count": 1},
            {"name": "Reggae", "playlist": None, "count": 1}])
        self.assertEqual(data["songs"][0]["tags"], ["Dinner", "Reggae"])  # feste Reihenfolge
        self.assertEqual(data["master"], "m")


if __name__ == "__main__":
    unittest.main()
