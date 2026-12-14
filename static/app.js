async function addItem(id, button) {
  const old = button.textContent; button.textContent = "ADDING…"; button.disabled = true;
  try {
    const response = await fetch(`/add/${id}`, {method:"POST"});
    const data = await response.json();
    if (!data.ok) throw new Error("Could not add item");
    button.textContent = "ADDED ✓";
    setTimeout(() => {button.textContent = old; button.disabled = false;}, 900);
  } catch(e) { button.textContent = "TRY AGAIN"; button.disabled = false; }
}
const search = document.getElementById("search");
if (search) search.addEventListener("input", () => {
  const q = search.value.toLowerCase();
  document.querySelectorAll(".restaurant-card").forEach(card => {
    card.style.display = card.dataset.search.toLowerCase().includes(q) ? "" : "none";
  });
});
