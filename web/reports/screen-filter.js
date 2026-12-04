const search = document.querySelector("#query");
const statusFilter = document.querySelector("#status");
function filterScreen() {
  const query = search.value.trim().toLowerCase();
  let count = 0;
  for (const row of document.querySelectorAll("[data-key]")) {
    row.hidden = !row.dataset.key.includes(query) ||
      Boolean(statusFilter.value && row.dataset.status !== statusFilter.value);
    if (!row.hidden) count++;
  }
  const matched = document.querySelector("#matched");
  matched.textContent = count ? count + (matched.dataset.unit || "종목") : "검색 결과가 없습니다.";
}
search.addEventListener("input", filterScreen);
statusFilter.addEventListener("change", filterScreen);
document.querySelector("#screen-filter").addEventListener("submit", event => event.preventDefault());
