async function api(method, url, body) {
  const options = { method, headers: {} };
  if (body !== undefined) { options.headers["Content-Type"] = "application/json"; options.body = JSON.stringify(body); }
  try {
    const res = await fetch(url, options);
    const data = await res.json().catch(() => null);
    return { ok: res.ok, status: res.status, data };
  } catch (err) {
    return { ok: false, status: 0, data: { error: "Cannot reach the server. Is it running?" } };
  }
}
function errorText(data) { return data && typeof data.error === "string" ? data.error : "Something went wrong. Please try again."; }
const authPanel = document.getElementById("auth-panel"), notesPanel = document.getElementById("notes-panel");
const authForm = document.getElementById("auth-form"), authMessage = document.getElementById("auth-message");
const loginTab = document.getElementById("login-tab"), signupTab = document.getElementById("signup-tab");
const authSubmit = document.getElementById("auth-submit"), usernameBox = document.getElementById("username"), passwordBox = document.getElementById("password");
let authMode = "login";
function setMode(mode) {
  authMode = mode; loginTab.classList.toggle("active", mode === "login"); signupTab.classList.toggle("active", mode === "signup");
  authSubmit.textContent = mode === "login" ? "Login" : "Create account";
  passwordBox.autocomplete = mode === "login" ? "current-password" : "new-password"; authMessage.textContent = "";
}
loginTab.addEventListener("click", () => setMode("login"));
signupTab.addEventListener("click", () => setMode("signup"));
function showNotesPage(name) { authPanel.hidden = true; notesPanel.hidden = false; document.getElementById("who").textContent = name; loadNotes(); }
async function checkSession() {
  const result = await api("GET", "/api/me");
  if (result.ok && result.data.logged_in) showNotesPage(result.data.username);
}
authForm.addEventListener("submit", async (event) => {
  event.preventDefault(); authSubmit.disabled = true; authMessage.textContent = "";
  const result = await api("POST", authMode === "login" ? "/login" : "/signup", { username: usernameBox.value, password: passwordBox.value });
  authSubmit.disabled = false;
  if (!result.ok) { authMessage.textContent = errorText(result.data); authMessage.className = "error"; return; }
  passwordBox.value = ""; showNotesPage(result.data.username);
});
document.getElementById("logout").addEventListener("click", async () => {
  await api("POST", "/logout"); notesPanel.hidden = true; authPanel.hidden = false; setMode("login");
});
const form = document.getElementById("note-form"), textBox = document.getElementById("note-text"), saveButton = document.getElementById("save");
const message = document.getElementById("message"), list = document.getElementById("notes"), empty = document.getElementById("empty");
function showMessage(text, isError) { message.textContent = text; message.className = isError ? "error" : "muted"; }
function renderNotes(notes) {
  list.replaceChildren(); empty.hidden = notes.length > 0;
  for (const note of notes) {
    const item = document.createElement("li"), content = document.createElement("p"), date = document.createElement("small");
    content.textContent = note.text; date.textContent = note.created_at + " UTC"; item.append(content, date); list.append(item);
  }
}
async function loadNotes() {
  const result = await api("GET", "/notes");
  if (result.ok && Array.isArray(result.data)) renderNotes(result.data); else showMessage(errorText(result.data), true);
}
form.addEventListener("submit", async (event) => {
  event.preventDefault(); saveButton.disabled = true;
  const result = await api("POST", "/notes", { text: textBox.value });
  if (result.ok) { textBox.value = ""; showMessage("Saved", false); await loadNotes(); }
  else showMessage(errorText(result.data), true);
  saveButton.disabled = false;
});
checkSession();
