"""
Tagging-Tool: Kreuze setzen im Browser statt in Excel.

Start (im Projektordner, Umgebung aktiviert):

    python tagger.py

Es öffnet sich http://127.0.0.1:8001 im Browser. Dort siehst du alle Songs aus
tags.csv und kannst pro Song die Kategorien antippen. "Speichern" schreibt
tags.csv (vorher wird eine Sicherheitskopie tags.csv.bak angelegt).
Beenden im Terminal mit Ctrl + C.

Technik: Ein kleiner Webserver aus der Python-Standardbibliothek (http.server).
Er läuft nur auf deinem Mac (127.0.0.1) und ist von aussen nicht erreichbar.
"""

import json
import os
import shutil
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import tags

PORT = 8001
HERE = os.path.dirname(os.path.abspath(__file__))
TAGS_FILE = os.path.join(HERE, "tags.csv")
PAGE = os.path.join(HERE, "tagger", "index.html")


def load_data():
    categories, songs = tags.read_tags(TAGS_FILE)
    return {
        "categories": categories,
        "songs": [{**s, "tags": [c for c in categories if c in s["tags"]]} for s in songs],
    }


def save_data(data):
    """Prüft die Daten aus dem Browser und schreibt tags.csv."""
    categories = [c.strip() for c in data["categories"] if c.strip()]
    if len(set(categories)) != len(categories):
        raise ValueError("Eine Kategorie kommt doppelt vor.")
    known = {s["uri"] for s in tags.read_tags(TAGS_FILE)[1]}
    songs = []
    for s in data["songs"]:
        if s["uri"] not in known:
            raise ValueError(f"Unbekannter Song: {s['uri']}")
        songs.append({"uri": s["uri"], "title": s["title"], "artist": s["artist"],
                      "tags": set(s["tags"]) & set(categories)})
    if os.path.exists(TAGS_FILE):
        shutil.copyfile(TAGS_FILE, TAGS_FILE + ".bak")
    tags.write_tags(TAGS_FILE, categories, songs)


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(PAGE, "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif self.path == "/api/data":
            self._send(200, json.dumps(load_data(), ensure_ascii=False))
        else:
            self._send(404, '{"error": "nicht gefunden"}')

    def do_POST(self):
        if self.path != "/api/save":
            return self._send(404, '{"error": "nicht gefunden"}')
        try:
            length = int(self.headers.get("Content-Length", 0))
            save_data(json.loads(self.rfile.read(length)))
            self._send(200, '{"ok": true}')
        except (ValueError, KeyError) as e:
            self._send(400, json.dumps({"error": str(e)}, ensure_ascii=False))

    def log_message(self, *args):
        pass  # keine Zeile pro Anfrage im Terminal


def main():
    if not os.path.exists(TAGS_FILE):
        raise SystemExit("tags.csv fehlt. Zuerst 'python sync.py export' ausführen.")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"Tagging-Tool läuft auf {url}  (beenden mit Ctrl + C)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")


if __name__ == "__main__":
    main()
