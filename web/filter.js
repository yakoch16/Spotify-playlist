// Filter-Logik für die Web-App.
// Genau gleich wie filters.py (Python). Beide werden mit tests/filter_cases.json geprüft.
//
// Regel: { include: ["Dinner"], exclude: [{ tag: "Hip-Hop", unless: ["Kanye"] }] }
//   include leer  -> alle Songs
//   exclude       -> Songs mit dieser Kategorie fliegen raus,
//                    ausser sie haben auch eine der "unless"-Kategorien

export function songMatches(songTags, rule) {
  const tags = new Set(songTags);
  const include = rule.include || [];
  const exclude = rule.exclude || [];

  if (include.length && !include.some((t) => tags.has(t))) return false;

  for (const ex of exclude) {
    if (tags.has(ex.tag)) {
      const unless = ex.unless || [];
      if (!unless.some((t) => tags.has(t))) return false;
    }
  }
  return true;
}

export function filterSongs(songs, rule) {
  return songs.filter((song) => songMatches(song.tags, rule));
}
