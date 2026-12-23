requireLogin();
async function loadForms() {
  try {
    const forms = await api("/api/forms");
    document.getElementById("forms").innerHTML = forms.length ? forms.map(form => `
      <tr><td>${escapeHtml(form.filename)}</td><td><span class="badge ${form.status === "completed" ? "badge-ok" : "badge-warning"}">${escapeHtml(form.status)}</span></td>
      <td>${new Date(form.created_at).toLocaleString()}</td><td>
      ${form.status === "completed" ? `<a class="btn btn-outline" href="explanation.html?form=${form.id}">View</a>` : `<button class="btn btn-primary" onclick="analyze(${form.id})">Analyze</button>`}
      <button class="btn btn-danger" onclick="deleteForm(${form.id})">Delete</button></td></tr>`).join("") : '<tr><td colspan="4">No uploaded forms yet.</td></tr>';
  } catch (error) { document.getElementById("forms").innerHTML = `<tr><td colspan="4">${error.message}</td></tr>`; }
}
async function analyze(id) {
  await api(`/api/forms/${id}/analyze`, {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({language:getUser()?.preferred_language||"en",consent:true})});
  location.href=`explanation.html?form=${id}`;
}
async function deleteForm(id) {
  if (!confirm("Delete this form and all related analysis?")) return;
  await api(`/api/forms/${id}`, {method:"DELETE"});
  loadForms();
}
function escapeHtml(value) { const div=document.createElement("div"); div.textContent=value||""; return div.innerHTML; }
loadForms();
