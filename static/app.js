const statusBox = document.querySelector("#status");
const tracksBox = document.querySelector("#tracks");
const playlistsBox = document.querySelector("#playlists-list");
const tokenKey = "musiccatalog_token";

function token() { return localStorage.getItem(tokenKey); }
function showStatus(message, isError = false) {
  statusBox.textContent = message;
  statusBox.classList.toggle("error", isError);
}
async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token()) headers.Authorization = `Bearer ${token()}`;
  const response = await fetch(path, { ...options, headers });
  const body = response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) throw new Error(body?.detail || "Ошибка запроса");
  return body;
}
function setLoggedIn(value) {
  document.querySelector("#logout-button").classList.toggle("hidden", !value);
  document.querySelector("#auth").classList.toggle("hidden", value);
  document.querySelector("#playlist-form").classList.toggle("hidden", !value);
}
async function loadTracks() {
  try {
    const params = new URLSearchParams();
    const search = document.querySelector("#search").value.trim();
    if (search) params.set("search", search);
    const tracks = await api(`/api/tracks?${params.toString()}`);
    tracksBox.replaceChildren();
    if (!tracks.length) { tracksBox.textContent = "Пока нет треков. Добавь их через Swagger после входа."; return; }
    tracks.forEach(track => {
      const item = document.createElement("article");
      item.className = "track";
      const title = document.createElement("strong");
      title.textContent = track.title;
      const meta = document.createElement("span");
      meta.textContent = `${track.genre} · ${Math.floor(track.duration_sec / 60)}:${String(track.duration_sec % 60).padStart(2, "0")}`;
      item.append(title, meta);
      tracksBox.append(item);
    });
  } catch (error) { tracksBox.textContent = error.message; }
}
async function loadPlaylists() {
  if (!token()) { playlistsBox.textContent = "Войди в аккаунт, чтобы управлять плейлистами."; return; }
  try {
    const playlists = await api("/api/playlists");
    playlistsBox.replaceChildren();
    if (!playlists.length) { playlistsBox.textContent = "У тебя пока нет плейлистов."; return; }
    playlists.forEach(playlist => {
      const item = document.createElement("article");
      item.className = "playlist";
      const name = document.createElement("strong");
      name.textContent = playlist.title;
      const count = document.createElement("span");
      count.textContent = `${playlist.tracks.length} трек(ов)`;
      item.append(name, count);
      playlistsBox.append(item);
    });
  } catch (error) { playlistsBox.textContent = error.message; }
}
document.querySelector("#login-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget; const data = Object.fromEntries(new FormData(form));
  try {
    const result = await api("/api/auth/login", { method: "POST", body: JSON.stringify(data) });
    localStorage.setItem(tokenKey, result.access_token);
    setLoggedIn(true);
    showStatus("Ты вошёл в MusicCatalog.");
    await loadPlaylists();
  } catch (error) { showStatus(error.message, true); }
});
document.querySelector("#register-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget; const data = Object.fromEntries(new FormData(form));
  try {
    await api("/api/users", { method: "POST", body: JSON.stringify(data) });
    showStatus("Аккаунт создан. Теперь войди.");
    form.reset();
  } catch (error) { showStatus(error.message, true); }
});
document.querySelector("#playlist-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget; const data = Object.fromEntries(new FormData(form));
  try {
    await api("/api/playlists", { method: "POST", body: JSON.stringify(data) });
    form.reset();
    showStatus("Плейлист создан.");
    await loadPlaylists();
  } catch (error) { showStatus(error.message, true); }
});
document.querySelector("#logout-button").addEventListener("click", async () => {
  try { await api("/api/auth/logout", { method: "POST" }); } catch (_) {}
  localStorage.removeItem(tokenKey);
  setLoggedIn(false);
  showStatus("Ты вышел из аккаунта.");
  await loadPlaylists();
});
document.querySelector("#search").addEventListener("input", loadTracks);
setLoggedIn(Boolean(token()));
loadTracks();
loadPlaylists();
