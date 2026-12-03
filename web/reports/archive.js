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
const opinion = document.querySelector("#opinion");
const confidence = document.querySelector("#confidence");
const latest = document.querySelector("#latest");
let finalsOnly = params.get("view") !== "all" && !params.get("kind");
opinion.value = params.get("opinion") || "";
confidence.value = params.get("confidence") || "";
latest.checked = params.get("latest") === "1";
let catalog = [];
const latestDates = new Map();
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
    if (row.kind === "최종보고서") {
      const badge = document.createElement("span");
      badge.className = "verdict";
      badge.textContent = row.opinion || "의견 미표기";
      if (row.confidence) {
        const score = document.createElement("small");
        score.textContent = " ★" + row.confidence;
        badge.append(score);
      }
      link.append(badge);
    }
    item.append(link);
    list.append(item);
  }
  shown = list.children.length;
  more.hidden = shown >= matches.length;
}

function filter() {
  const words = search.value.trim().toLocaleLowerCase().split(/\s+/);
  document.querySelector("#final-filters").hidden = !finalsOnly;
  document.querySelector("#legend").hidden = !finalsOnly;
  document.querySelector("#kind-label").hidden = finalsOnly;
  document.querySelector("#finals").setAttribute("aria-pressed", String(finalsOnly));
  document.querySelector("#all").setAttribute("aria-pressed", String(!finalsOnly));
  matches = catalog.filter(row => {
    if (finalsOnly) {
      if (row.kind !== "최종보고서") return false;
      if (latest.checked && (!row.date || row.date !== latestDates.get(row.group))) return false;
      if (opinion.value && row.opinion !== opinion.value) return false;
      if (confidence.value && !(row.confidence >= Number(confidence.value))) return false;
    }
    const key = [row.title, row.file, row.group, row.ticker].join(" ").toLocaleLowerCase();
    return (finalsOnly || !kind.value || row.kind === kind.value) && words.every(word => key.includes(word));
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
  for (const [key, value] of [["q", search.value], ["view", finalsOnly ? "" : "all"], ["kind", finalsOnly ? "" : kind.value],
    ["latest", finalsOnly && latest.checked ? "1" : ""], ["confidence", finalsOnly && confidence.value],
    ["opinion", finalsOnly && opinion.value], ["sort", sort.value === "primary" ? "" : sort.value]]) {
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
    for (const row of catalog) {
      if (row.kind === "최종보고서" && row.date > (latestDates.get(row.group) || "")) {
        latestDates.set(row.group, row.date);
      }
    }
    for (const tab of ["finals", "all"]) {
      document.getElementById(tab).addEventListener("click", () => {
        finalsOnly = tab === "finals";
        filter();
      });
    }
    for (const control of [opinion, confidence, latest]) control.addEventListener("change", filter);
    search.addEventListener("input", filter);
    kind.addEventListener("change", filter);
    sort.addEventListener("change", filter);
    filter();
  } catch {
    count.textContent = "목록을 불러오지 못했습니다. 페이지를 새로고침해 주세요.";
  }
}
load();
