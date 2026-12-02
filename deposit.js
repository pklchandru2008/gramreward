document.getElementById("depositForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    ration_card: document.getElementById("card").value.trim(),
    category: document.getElementById("category").value,
    grams: document.getElementById("grams").value
  };
  const res = await fetch("/api/deposit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  const out = document.getElementById("result");
  if (data.status === "ACCEPTED") {
    out.textContent = `Accepted! Reward ₹${data.reward}`;
    out.style.color = "green";
  } else {
    out.textContent = `Rejected: ${data.reason}`;
    out.style.color = "red";
  }
});