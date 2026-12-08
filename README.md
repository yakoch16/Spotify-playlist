# Spotify Playlist-Sortierer 🎧

Eine grosse Master-Playlist, sortiert in Stimmungen und Anlässe, plus eine kleine
Web-App fürs Handy, mit der man eigene Mixe filtern kann. Zum Beispiel:
**"Alles ausser Hip-Hop und Reggae, aber Kanye darf bleiben."** Das kann Spotify selbst nicht.

Entstanden als Geschenk für meine Freundin.

## So funktioniert es

```
Master-Playlist (Spotify)
        │  python sync.py export
        ▼
   tags.csv  ──── ich setze Kreuze pro Kategorie (Excel / Numbers)
        │  python sync.py sync          python sync.py web
        ▼                                    ▼
Unter-Playlists auf Spotify          web/songs.json → Web-App (PWA)
"Für … – Dinner", "– Reggae" …       Knöpfe + eigener Filter-Mix
```

- **Python-Skript** (`sync.py`): liest die Master-Playlist, pflegt die Tabelle und
  erstellt pro Kategorie eine Spotify-Playlist.
- **Filter-Logik** (`filters.py` und `web/filter.js`): gleiche Regeln in Python und
  JavaScript, geprüft mit gemeinsamen Testfällen.
- **Web-App** (`web/`): statische Seite, als App auf dem Homescreen. Feste
  Playlists öffnen direkt in Spotify; ein eigener Mix wird per einmaligem
  Spotify-Login (PKCE, ohne Server und ohne Secret) in eine "Mix"-Playlist geschrieben.
  Lieblings-Mixe lassen sich als Favoriten speichern.
- **Tagging-Tool** (`tagger.py`): lokale Browser-Oberfläche zum Kreuze-Setzen.

## Setup

### 1. Spotify-App anlegen
1. [developer.spotify.com/dashboard](https://developer.spotify.com/dashboard) mit einem
   Premium-Account öffnen, **Create app**.
2. Redirect URI: `http://127.0.0.1:8888/callback` (genau so, `localhost` ist nicht erlaubt).
3. API: **Web API** anhaken, speichern.
4. Unter **Settings** stehen Client ID und Client Secret.
5. Unter **User Management** weitere Nutzer eintragen (im Development Mode max. 5).

### 2. Installation (Mac)
```bash
conda create -n playlist python=3.12 -y
conda activate playlist
pip install -r requirements.txt
cp config.example.env .env      # danach .env mit deinen Werten ausfüllen
```

### 3. Benutzen
```bash
python sync.py check                       # Login testen
python sync.py export                      # neue Songs in tags.csv übernehmen
python tagger.py                           # Kreuze setzen im Browser (oder tags.csv in Excel)
python sync.py sync --probe                # zeigt nur an, was passieren würde
python sync.py sync                        # Unter-Playlists erstellen
python sync.py mix --ohne "Hip-Hop ausser Kanye" --ohne Reggae --probe
python sync.py web                         # Daten für die Web-App (macht sync auch automatisch)
```

### Tagging-Tool
`python tagger.py` öffnet eine lokale Seite mit allen Songs. Pro Song Kategorien antippen,
neue Kategorien oben hinzufügen, mit ⌘S speichern. Filter "Nur ohne Kreuz" zeigt, was noch fehlt,
▶ spielt den Song in Spotify an. Vor jedem Speichern wird `tags.csv.bak` angelegt.

### Tabelle `tags.csv`
| uri | Titel | Interpret | Dinner | Reggae | Hip-Hop | Kanye |
|-----|-------|-----------|--------|--------|---------|-------|
| spotify:track:… | Song A | Künstler A | x | | | |
| spotify:track:… | Song B | Künstler B | | | x | x |

Neue Kategorie = neue Spalte. Ein Song kann in beliebig vielen Kategorien sein.

### Web-App lokal testen
```bash
cd web && python -m http.server 8000
```
Dann `http://127.0.0.1:8000/` öffnen. Für den Login muss genau diese Adresse
zusätzlich als Redirect URI im Dashboard stehen.

### Tests
```bash
python -m unittest discover tests
node tests/test_filter.mjs
```

## Sicherheit
Client Secret und Login-Token liegen nur lokal in `.env` und `.cache`; beide sind per
`.gitignore` ausgeschlossen. Die Web-App braucht nur die (öffentliche) Client ID.

## Spotify API (Stand Dezember 2026)
Seit Februar 2026 gelten im Development Mode strengere Regeln: Premium für den
Entwickler, eine App pro Entwickler, max. 5 Nutzer. Playlist-Songs laufen über
`/playlists/{id}/items` statt `/tracks`. Details im [DEVLOG](DEVLOG.md).
