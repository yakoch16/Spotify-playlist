// Prüft die JavaScript-Filter-Logik der Web-App mit denselben Fällen wie Python.
// Ausführen (Node.js nötig):  node tests/test_filter.mjs
import { readFileSync } from "node:fs";
import { filterSongs } from "../web/filter.js";

const data = JSON.parse(readFileSync(new URL("./filter_cases.json", import.meta.url), "utf-8"));
let failed = 0;
for (const c of data.cases) {
  const got = filterSongs(data.songs, c.rule).map((s) => s.id).join(",");
  const want = c.expect.join(",");
  if (got === want) console.log(`ok    ${c.name}`);
  else { failed++; console.log(`FEHLER ${c.name}: erwartet ${want}, bekommen ${got}`); }
}
process.exit(failed ? 1 : 0);
