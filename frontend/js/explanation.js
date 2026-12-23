requireLogin();
const formId = new URLSearchParams(location.search).get("form");
if (!formId) location.href = "history.html";
async function loadAnalysis() {
  try {
    const data = await api(`/api/forms/${formId}/analysis`);
    document.getElementById("documents-link").href = `documents.html?form=${formId}`;
    document.getElementById("voice-link").href = `voice.html?form=${formId}`;
    document.getElementById("analysis-status").className = "alert alert-success";
    document.getElementById("analysis-status").textContent = `${data.summary} AI mode: ${data.ai_status}`;
    const fields = document.getElementById("fields");
    fields.innerHTML = data.fields.length ? data.fields.map(field => `
      <article class="card field-card"><h3>${escapeHtml(field.label)}</h3>
      <p>${escapeHtml(field.translated_explanation || field.explanation)}</p>
      <p><strong>Example:</strong> ${escapeHtml(field.example)}</p>
      <div class="badges">${field.is_required ? '<span class="badge badge-warning">Required</span>' : '<span class="badge badge-ok">Optional</span>'}</div>
      <div class="form-group" style="margin-top:14px"><label>Correct value</label><input class="input" value="${escapeAttr(field.value)}" onchange="updateField(${field.id}, this.value)"></div>
      </article>`).join("") : "<div class='card'>No fields could be extracted. Try a clearer image or searchable PDF.</div>";
  } catch (error) {
    document.getElementById("analysis-status").className = "alert alert-error";
    document.getElementById("analysis-status").textContent = error.message;
  }
}
async function updateField(fieldId, value) {
  await api(`/api/forms/${formId}/fields/${fieldId}`, { method:"PATCH", headers:{ "Content-Type":"application/json" }, body:JSON.stringify({value}) });
  alert("Field value saved.");
}
function escapeHtml(value) { const div=document.createElement("div"); div.textContent=value||""; return div.innerHTML; }
function escapeAttr(value) { return escapeHtml(value).replace(/"/g,"&quot;"); }
loadAnalysis();
