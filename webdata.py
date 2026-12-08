"""
Baut die Daten für die Web-App (web/songs.json) aus der Tabelle.
Redet nicht mit Spotify, darum leicht zu testen.
"""

import re
from datetime import datetime, timezone


def playlist_id(link_or_id):
    """
    Holt die Playlist-ID aus einem Spotify-Link.
    https://open.spotify.com/playlist/7hho...?si=abc  ->  7hho...
    spotify:playlist:7hho...                          ->  7hho...
    """
    m = re.search(r"playlist[/:]([A-Za-z0-9]+)", link_or_id)
    return m.group(1) if m else link_or_id.strip()


def build(categories, songs, playlists, prefix="", master_id=""):
    """
    categories: Liste der Kategorie-Namen
    songs:      Liste von {"uri", "title", "artist", "tags"}
    playlists:  {Kategorie: Playlist-ID} aus playlists.json
    """
    return {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prefix": prefix,
        "master": master_id,
        "categories": [
            {"name": c, "playlist": playlists.get(c),
             "count": sum(1 for s in songs if c in s["tags"])}
            for c in categories
        ],
        "songs": [
            {"uri": s["uri"], "title": s["title"], "artist": s["artist"],
             "tags": [c for c in categories if c in s["tags"]]}
            for s in songs
        ],
    }
