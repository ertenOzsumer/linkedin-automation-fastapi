let payload = null;

document.getElementById("collect").onclick = async () => {
  const res = await chrome.runtime.sendMessage({ type: "COLLECT" });
  const out = document.getElementById("names");
  if (!res.ok) {
    out.textContent = "Error: " + res.error;
    return;
  }
  payload = { cookies: res.cookies, user_agent: res.userAgent };
  const names = res.cookies.map(c => c.name);
  out.textContent = "Cookies: " + JSON.stringify(names, null, 2);
};

document.getElementById("send").onclick = async () => {
  const api = document.getElementById("api").value;
  if (!payload) {
    alert("Collect first"); 
    return;
  }
  try {
    const r = await fetch(api, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const j = await r.json();
    document.getElementById("out").textContent = JSON.stringify(j, null, 2);
  } catch (e) {
    document.getElementById("out").textContent = "Error: " + e;
  }
};
