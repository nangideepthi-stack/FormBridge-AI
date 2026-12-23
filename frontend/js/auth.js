async function login(event) {
  event.preventDefault();
  const form = event.target;
  const alert = document.getElementById("auth-alert");
  alert.textContent = "Signing in...";
  try {
    const data = await api("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: form.email.value, password: form.password.value }),
    });
    setSession(data);
    location.href = "dashboard.html";
  } catch (error) {
    alert.className = "alert alert-error";
    alert.textContent = error.message;
  }
}

async function register(event) {
  event.preventDefault();
  const form = event.target;
  const alert = document.getElementById("auth-alert");
  alert.textContent = "Creating account...";
  try {
    const data = await api("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: form.name.value,
        email: form.email.value,
        password: form.password.value,
        preferred_language: form.language.value,
      }),
    });
    setSession(data);
    location.href = "dashboard.html";
  } catch (error) {
    alert.className = "alert alert-error";
    alert.textContent = error.message;
  }
}
