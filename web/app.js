// Hauptlogik der Web-App: Daten laden, Knöpfe anzeigen, Mix erstellen.
import { filterSongs } from "./filter.js";
import * as spotify from "./spotify.js";

const $ = (id) => document.getElementById(id);

// Zustand des Mix-Filters: pro Kategorie "in", "out" oder nichts,
// und pro "out"-Kategorie die Ausnahmen.
let data = null;
let state = JSON.parse(localStorage.getItem("filter_state") || '{"modes":{},"unless":{}}');

const openInSpotify = (playlistId) => {
  // spotify:-Links öffnen direkt die Spotify-App
  location.href = `spotify:playlist:${playlistId}`;
};

function currentRule() {
  const include = [], exclude = [];
  for (const c of data.categories) {
    const mode = state.modes[c.name];
    if (mode === "in") include.push(c.name);
    if (mode === "out") exclude.push({ tag: c.name, unless: state.unless[c.name] || [] });
  }
  return { include, exclude };
}

function saveState() {
  localStorage.setItem("filter_state", JSON.stringify(state));
}

function renderPlaylists() {
  const box = $("playlists");
  box.innerHTML = "";
  const add = (label, sub, id, cls = "") => {
    const a = document.createElement("a");
    a.href = `https://open.spotify.com/playlist/${id}`;
    a.className = cls;
    a.innerHTML = `${label}<small>${sub}</small>`;
    a.addEventListener("click", (e) => { e.preventDefault(); openInSpotify(id); });
    box.appendChild(a);
  };
  add("Alles", `${data.songs.length} Songs`, data.master, "all");
  for (const c of data.categories) {
    if (c.playlist) add(c.name, `${c.count} Songs`, c.playlist);
  }
}

function renderFilter() {
  const chips = $("chips");
  chips.innerHTML = "";
  for (const c of data.categories) {
    const b = document.createElement("button");
    const mode = state.modes[c.name];
    b.className = "chip" + (mode ? " " + mode : "");
    b.textContent = c.name;
    b.addEventListener("click", () => {
      // egal -> mit -> ohne -> egal
      state.modes[c.name] = mode === undefined ? "in" : mode === "in" ? "out" : undefined;
      if (state.modes[c.name] === undefined) delete state.modes[c.name];
      saveState();
      renderFilter();
    });
    chips.appendChild(b);
  }

  // Für jede "ohne"-Kategorie: Ausnahmen wählen
  const ex = $("exceptions");
  ex.innerHTML = "";
  for (const c of data.categories) {
    if (state.modes[c.name] !== "out") continue;
    const div = document.createElement("div");
    div.className = "exception";
    div.innerHTML = `<p><span class="tag-out">${c.name}</span> raus, ausser der Song ist auch in:</p>`;
    const row = document.createElement("div");
    row.className = "chips";
    const unless = state.unless[c.name] || [];
    for (const other of data.categories) {
      if (other.name === c.name) continue;
      const b = document.createElement("button");
      const on = unless.includes(other.name);
      b.className = "chip small" + (on ? " unless" : "");
      b.textContent = other.name;
      b.addEventListener("click", () => {
        state.unless[c.name] = on ? unless.filter((n) => n !== other.name) : [...unless, other.name];
        saveState();
        renderFilter();
      });
      row.appendChild(b);
    }
    div.appendChild(row);
    ex.appendChild(div);
  }

  const n = filterSongs(data.songs, currentRule()).length;
  $("count").textContent = `${n} Songs im Mix`;
  $("play").disabled = n === 0;
}

// ---------- Favoriten: gespeicherte Mix-Einstellungen ----------

const loadFavorites = () => JSON.parse(localStorage.getItem("favorites") || "[]");
const saveFavorites = (favs) => localStorage.setItem("favorites", JSON.stringify(favs));

function renderFavorites() {
  const favs = loadFavorites();
  const box = $("favorites");
  box.innerHTML = "";
  $("favHint").hidden = favs.length === 0;
  favs.forEach((fav, i) => {
    const b = document.createElement("button");
    b.className = "chip fav";
    b.textContent = fav.name;
    const x = document.createElement("span");
    x.className = "x";
    x.textContent = "✕";
    x.title = "Favorit löschen";
    x.addEventListener("click", (e) => {
      e.stopPropagation();
      saveFavorites(loadFavorites().filter((_, j) => j !== i));
      renderFavorites();
    });
    b.appendChild(x);
    b.addEventListener("click", () => {
      state = JSON.parse(JSON.stringify(fav.state));
      $("shuffle").checked = !!fav.shuffle;
      saveState();
      renderFilter();
      setStatus(`Favorit "${fav.name}" geladen.`);
    });
    box.appendChild(b);
  });
}

function addFavorite() {
  const name = $("favName").value.trim();
  if (!name) return setStatus("Gib dem Mix zuerst einen Namen.", true);
  const favs = loadFavorites().filter((f) => f.name !== name); // gleicher Name = überschreiben
  favs.push({ name, state: JSON.parse(JSON.stringify(state)), shuffle: $("shuffle").checked });
  saveFavorites(favs);
  $("favName").value = "";
  renderFavorites();
  setStatus(`"${name}" gemerkt.`);
}

function setStatus(text, error = false) {
  $("status").textContent = text;
  $("status").className = "status" + (error ? " error" : "");
}

async function playMix() {
  if (!spotify.isLoggedIn()) {
    setStatus("Einmalig bei Spotify anmelden ...");
    await spotify.login(); // verlässt die Seite und kommt zurück
    return;
  }
  const songs = filterSongs(data.songs, currentRule());
  let uris = songs.map((s) => s.uri);
  if ($("shuffle").checked) {
    for (let i = uris.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [uris[i], uris[j]] = [uris[j], uris[i]];
    }
  }
  $("play").disabled = true;
  setStatus("Mix wird erstellt ...");
  try {
    const id = await spotify.fillMix(`${data.prefix}Mix`, uris);
    setStatus("Fertig! Spotify öffnet sich.");
    openInSpotify(id);
  } catch (e) {
    setStatus("Hat nicht geklappt: " + e.message, true);
  } finally {
    $("play").disabled = false;
  }
}

async function main() {
  try {
    await spotify.handleRedirect();
    if (spotify.isLoggedIn() && sessionStorage.getItem("play_after_login")) {
      sessionStorage.removeItem("play_after_login");
      setStatus("Angemeldet. Tippe nochmals auf den Knopf.");
    }
  } catch (e) {
    setStatus(e.message, true);
  }

  const res = await fetch("songs.json", { cache: "no-cache" });
  data = await res.json();
  // Kategorien, die es nicht mehr gibt, aus dem gespeicherten Filter entfernen
  const names = new Set(data.categories.map((c) => c.name));
  for (const k of Object.keys(state.modes)) if (!names.has(k)) delete state.modes[k];

  let subtitle = `${data.songs.length} Songs`;
  if (data.prefix) {
    const name = data.prefix.replace(/^Für\s+/i, "").replace(/[\s–-]+$/, "");
    if (name) subtitle = `Für ${name} · ${subtitle}`;
  }
  $("subtitle").textContent = subtitle;
  renderPlaylists();
  renderFilter();
  renderFavorites();
  $("favSave").addEventListener("click", addFavorite);

  $("shuffle").checked = localStorage.getItem("shuffle") === "1";
  $("shuffle").addEventListener("change", () =>
    localStorage.setItem("shuffle", $("shuffle").checked ? "1" : "0"));
  $("play").addEventListener("click", () => {
    if (!spotify.isLoggedIn()) sessionStorage.setItem("play_after_login", "1");
    playMix();
  });
  $("logout").hidden = !spotify.isLoggedIn();
  $("logout").addEventListener("click", () => { spotify.logout(); location.reload(); });

  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
}

main();
