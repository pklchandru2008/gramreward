async function loadDashboard() {
  const res = await fetch("/api/dashboard");
  const data = await res.json();
  document.getElementById("deposits").textContent = data.totals.deposits;
  document.getElementById("grams").textContent = Math.round(data.totals.grams);
  document.getElementById("rewards").textContent = data.totals.rewards.toFixed(2);

  const table = document.getElementById("catTable");
  data.by_category.forEach(row => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${row.category}</td><td>${Math.round(row.grams)}</td>`;
    table.appendChild(table.lastChild ? table : table);
    table.appendChild(tr);
  });
}
loadDashboard();