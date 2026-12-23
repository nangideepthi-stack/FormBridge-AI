requireLogin();
async function loadDashboard() {
  const layout = document.getElementById("layout");
  layout.innerHTML = sidebar("dashboard") + `<section><h1 id="welcome">Dashboard</h1><div class="stats" id="stats"></div><div class="card" style="margin-top:18px"><h2>Recent activity</h2><div id="activity"></div></div></section>`;
  const user = getUser();
  if (user) document.getElementById("welcome").textContent = `Welcome, ${user.name}`;
  try {
    const data = await api("/api/forms/dashboard/stats");
    document.getElementById("stats").innerHTML = `
      <div class="stat"><span>Total Forms</span><strong>${data.total}</strong></div>
      <div class="stat"><span>Completed</span><strong>${data.completed}</strong></div>
      <div class="stat"><span>Pending</span><strong>${data.pending}</strong></div>
      <div class="stat"><span>Missing Documents</span><strong>${data.missing_documents}</strong></div>`;
    document.getElementById("activity").innerHTML = data.activity.length
      ? data.activity.map(item => `<p><strong>${item.action}</strong> - ${item.details}</p>`).join("")
      : "<p>No recent activity.</p>";
  } catch (error) {
    document.getElementById("activity").innerHTML = `<div class="alert alert-error">${error.message}</div>`;
  }
}
loadDashboard();
