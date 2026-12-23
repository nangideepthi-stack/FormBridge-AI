requireLogin();
const fileInput = document.getElementById("file");
const dropzone = document.getElementById("dropzone");
fileInput.addEventListener("change", () => {
  document.getElementById("file-name").textContent = fileInput.files[0]?.name || "Maximum file size: 10 MB";
});
["dragenter","dragover"].forEach(name => dropzone.addEventListener(name, event => {
  event.preventEvent?.(); event.preventDefault(); dropzone.classList.add("dragging");
}));
["dragleave","drop"].forEach(name => dropzone.addEventListener(name, event => {
  event.preventDefault(); dropzone.classList.remove("dragging");
  if (name === "drop" && event.dataTransfer.files.length) {
    fileInput.files = event.dataTransfer.files;
    document.getElementById("file-name").textContent = event.dataTransfer.files[0].name;
  }
}));
document.getElementById("upload-form").addEventListener("submit", async event => {
  event.preventDefault();
  const alert = document.getElementById("upload-alert");
  alert.className = "alert"; alert.textContent = "Uploading...";
  const form = new FormData();
  form.append("file", fileInput.files[0]);
  form.append("language", document.getElementById("language").value);
  form.append("consent", document.getElementById("consent").checked ? "true" : "false");
  try {
    const uploaded = await api("/api/forms/upload", { method:"POST", body:form });
    alert.className = "alert alert-success"; alert.textContent = "Upload complete. Starting analysis...";
    await api(`/api/forms/${uploaded.id}/analyze`, {
      method:"POST", headers:{ "Content-Type":"application/json" },
      body:JSON.stringify({ language:document.getElementById("language").value, consent:true })
    });
    location.href = `explanation.html?form=${uploaded.id}`;
  } catch (error) {
    alert.className = "alert alert-error"; alert.textContent = error.message;
  }
});
