const API_BASE = window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1"
  ? "http://127.0.0.1:8000"
  : "https://formbridge-ai.onrender.com";

function token() { return localStorage.getItem("formbridge_token"); }
function setSession(data) {
  localStorage.setItem("formbridge_token", data.access_token);
  localStorage.setItem("formbridge_user", JSON.stringify(data.user));
}
function getUser() {
  try { return JSON.parse(localStorage.getItem("formbridge_user") || "null"); } catch { return null; }
}
function logout() { localStorage.removeItem("formbridge_token"); localStorage.removeItem("formbridge_user"); location.href = "index.html"; }
async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (token()) headers.Authorization = `Bearer ${token()}`;
  const response = await fetch(API_BASE + path, { ...options, headers });
  const text = await response.text();
  let data = {};
  try { data = text ? JSON.parse(text) : {}; } catch { data = { detail: text }; }
  if (!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}
function requireLogin() {
  if (!token()) location.replace("login.html");
}
function sidebar(active) {
  return `<aside class="sidebar">
    <a href="dashboard.html" class="${active === "dashboard" ? "active" : ""}">Dashboard</a>
    <a href="upload.html" class="${active === "upload" ? "active" : ""}">Upload Form</a>
    <a href="history.html" class="${active === "history" ? "active" : ""}">My Forms</a>
    <a href="voice.html" class="${active === "voice" ? "active" : ""}">Voice Assistant</a>
    <a href="about.html" class="${active === "about" ? "active" : ""}">About</a>
  </aside>`;
}
function nav(showAppLinks = false) {
  const user = getUser();
  return `<header class="navbar"><a class="brand" href="index.html"><span class="brand-mark">FB</span>FormBridge AI</a>
    <nav class="nav-links">
      ${showAppLinks ? '<a href="dashboard.html">Dashboard</a>' : '<a href="about.html">About</a>'}
      ${user ? '<button class="btn btn-outline" onclick="logout()">Logout</button>' : '<a href="login.html">Login</a><a class="btn btn-primary" href="register.html">Register</a>'}
    </nav><button class="mobile-menu btn btn-outline" onclick="toggleMobile()">Menu</button></header>`;
}
function toggleMobile() {
  const links = document.querySelector(".nav-links");
  if (links) links.style.display = links.style.display === "flex" ? "none" : "flex";
}
function renderNav(showAppLinks = false) {
  document.body.insertAdjacentHTML("afterbegin", nav(showAppLinks));
}
