const search = document.querySelector("#search");
const kind = document.querySelector("#kind");
const sort = document.querySelector("#sort");
const list = document.querySelector("#list");
const count = document.querySelector("#count");
const more = document.querySelector("#more");
const params = new URLSearchParams(location.search);
search.value = params.get("q") || "";
kind.value = params.get("kind") || "";
sort.value = params.get("sort") || "primary";
let catalog = [];
let matches = [];
let shown = 0;

function appendPage() {
  for (const row of matches.slice(shown, shown + 40)) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = row.url;
    const meta = document.createElement("small");
    meta.textContent = [row.group, row.ticker, row.kind, row.date].filter(Boolean).join(" · ");
    const title = document.createElement("strong");
    title.textContent = row.title;
    link.append(meta, title);
    item.append(link);
    list.append(item);
  }
  shown = list.children.length;
  more.hidden = shown >= matches.length;
}

function filter() {
  const words = search.value.trim().toLocaleLowerCase().split(/\s+/);
  matches = catalog.filter(row => {
    const key = [row.title, row.file, row.group, row.ticker].join(" ").toLocaleLowerCase();
    return (!kind.value || row.kind === kind.value) && words.every(word => key.includes(word));
  });
  matches.sort((a, b) => {
    if (sort.value === "primary") {
      const priority = Number(b.kind === "최종보고서") - Number(a.kind === "최종보고서");
      if (priority) return priority;
    }
    if (sort.value !== "name" && a.date !== b.date) return b.date.localeCompare(a.date);
    return a.group.localeCompare(b.group, "ko") || a.title.localeCompare(b.title, "ko");
  });
  const url = new URL(location.href);
  for (const [key, value] of [["q", search.value], ["kind", kind.value], ["sort", sort.value === "primary" ? "" : sort.value]]) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  history.replaceState(null, "", url);
  count.textContent = matches.length ? "보고서 " + matches.length.toLocaleString("ko") + "건" : "검색 결과가 없습니다.";
  list.replaceChildren();
  shown = 0;
  appendPage();
}

document.querySelector("form").addEventListener("submit", event => event.preventDefault());
more.addEventListener("click", appendPage);
async function load() {
  try {
    const res = await fetch("catalog.json");
    if (!res.ok) throw Error(res.status);
    catalog = await res.json();
    search.addEventListener("input", filter);
    kind.addEventListener("change", filter);
    sort.addEventListener("change", filter);
    filter();
  } catch {
    count.textContent = "목록을 불러오지 못했습니다. 페이지를 새로고침해 주세요.";
  }
}
load();
