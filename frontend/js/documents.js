requireLogin();
const formId = new URLSearchParams(location.search).get("form");
async function loadDocuments() {
  if (!formId) { location.href="history.html"; return; }
  try {
    const data = await api(`/api/forms/${formId}/documents`);
    document.getElementById("documents").innerHTML = data.length ? data.map(item => `
      <article class="card field-card"><div style="display:flex;justify-content:space-between;gap:12px">
      <div><h3>${escapeHtml(item.document_name)}</h3><p>${escapeHtml(item.description)}</p><small>Source: ${escapeHtml(item.source)}</small></div>
      <label><input type="checkbox" ${item.available ? "checked" : ""} onchange="updateDocument(${item.id},this.checked)"> Available</label></div></article>`).join("") : "<div class='card'>Run form analysis to generate this checklist.</div>";
  } catch (error) { document.getElementById("documents").innerHTML = `<div class="alert alert-error">${error.message}</div>`; }
}
async function updateDocument(id, available) {
  await api(`/api/forms/${formId}/documents/${id}`, {method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({available})});
}
function escapeHtml(value) { const div=document.createElement("div"); div.textContent=value||""; return div.innerHTML; }
loadDocuments();
