requireLogin();
const formId = new URLSearchParams(location.search).get("form");
const chat = document.getElementById("chat");
async function loadHistory() {
  const history = await api(`/api/voice/history${formId ? `?form_id=${formId}` : ""}`);
  chat.innerHTML = history.map(item => `<div class="message ${item.role === "assistant" ? "assistant" : "user"}">${escapeHtml(item.message)}</div>`).join("");
  chat.scrollTop = chat.scrollHeight;
}
document.getElementById("chat-form").addEventListener("submit", async event => {
  event.preventDefault();
  const input = document.getElementById("question");
  try {
    const data = await api("/api/voice/ask", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:input.value,form_id:formId?Number(formId):null,language:getUser()?.preferred_language||"en"})});
    input.value="";
    await loadHistory();
  } catch (error) { chat.insertAdjacentHTML("beforeend", `<div class="alert alert-error">${error.message}</div>`); }
});
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
document.getElementById("mic").addEventListener("click", () => {
  if (!SpeechRecognition) { alert("Speech recognition is not supported by this browser."); return; }
  const recognition = new SpeechRecognition();
  recognition.lang = ({te:"te-IN",hi:"hi-IN",ta:"ta-IN",kn:"kn-IN",ml:"ml-IN"})[getUser()?.preferred_language] || "en-US";
  recognition.onresult = event => { document.getElementById("question").value = event.results[0][0].transcript; };
  recognition.start();
});
function escapeHtml(value) { const div=document.createElement("div"); div.textContent=value||""; return div.innerHTML; }
loadHistory().catch(error => chat.innerHTML = `<div class="alert alert-error">${error.message}</div>`);
