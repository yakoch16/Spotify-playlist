"""
Filter-Logik: Welche Songs gehören in einen Mix?

Diese Datei redet NICHT mit Spotify. Sie bekommt nur eine Liste von Songs
(jeder Song hat eine Menge von Kategorien = "Tags") und eine Filter-Regel,
und gibt die passenden Songs zurück. Dadurch kann man sie leicht testen.

Die gleiche Logik gibt es nochmals in JavaScript für die Web-App
(web/filter.js). Beide werden mit denselben Testfällen geprüft
(tests/filter_cases.json), damit sie sich immer gleich verhalten.

Aufbau einer Filter-Regel (ein Python-Dictionary):

    {
        "include": ["Dinner", "Chill"],          # nur Songs mit mind. einer dieser Kategorien
                                                 # (leere Liste = alle Songs)
        "exclude": [                             # diese Kategorien fliegen raus ...
            {"tag": "Hip-Hop", "unless": ["Kanye"]},   # ... ausser der Song ist auch in "Kanye"
            {"tag": "Reggae", "unless": []},
        ],
    }

Beispiel "Alles ohne Hip-Hop und Reggae, aber Hip-Hop-Songs von Kanye behalten":
    {"include": [], "exclude": [{"tag": "Hip-Hop", "unless": ["Kanye"]},
                                {"tag": "Reggae", "unless": []}]}
"""


def song_matches(song_tags, rule):
    """Prüft einen einzelnen Song. Gibt True zurück, wenn er in den Mix gehört."""
    tags = set(song_tags)
    include = rule.get("include") or []
    exclude = rule.get("exclude") or []

    # Schritt 1: Wenn "include" etwas enthält, muss der Song mind. eine davon haben.
    if include and not tags.intersection(include):
        return False

    # Schritt 2: Jede Ausschluss-Regel prüfen.
    for ex in exclude:
        if ex["tag"] in tags:
            ausnahmen = ex.get("unless") or []
            # Song hat die verbotene Kategorie. Er darf nur bleiben,
            # wenn er auch eine der Ausnahme-Kategorien hat.
            if not tags.intersection(ausnahmen):
                return False

    return True


def filter_songs(songs, rule):
    """
    Filtert eine Liste von Songs. Jeder Song ist ein Dictionary mit
    mindestens dem Schlüssel "tags". Die Reihenfolge bleibt erhalten.
    """
    return [song for song in songs if song_matches(song["tags"], rule)]


def parse_rule(nur=None, ohne=None):
    """
    Baut eine Filter-Regel aus einfachen Texten, wie man sie im Terminal tippt.

        nur  = ["Dinner", "Chill"]
        ohne = ["Hip-Hop ausser Kanye, Party", "Reggae"]

    "ausser" trennt die verbotene Kategorie von ihren Ausnahmen.
    Mehrere Ausnahmen werden mit Komma getrennt.
    """
    rule = {"include": [], "exclude": []}
    for text in nur or []:
        rule["include"].extend(t.strip() for t in text.split(",") if t.strip())
    for text in ohne or []:
        if " ausser " in text:
            tag, rest = text.split(" ausser ", 1)
            unless = [t.strip() for t in rest.split(",") if t.strip()]
        else:
            tag, unless = text, []
        rule["exclude"].append({"tag": tag.strip(), "unless": unless})
    return rule


def rule_categories(rule):
    """Alle Kategorie-Namen, die in einer Regel vorkommen (zum Prüfen auf Tippfehler)."""
    names = list(rule.get("include") or [])
    for ex in rule.get("exclude") or []:
        names.append(ex["tag"])
        names.extend(ex.get("unless") or [])
    return names
