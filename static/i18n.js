// Language and small helpers. ?lang=en|ru|uz wins, then the last choice, then English.
const LANGS = ["en", "ru", "uz"];
let lang = new URLSearchParams(location.search).get("lang");
if (!LANGS.includes(lang)) try { lang = localStorage.getItem("lang"); } catch {}
if (!LANGS.includes(lang)) lang = "en";
const COMMON = {   // the same words on every page with a large model
  en: { close: "Close", more: "Details", thinking: "Thinking…", loading: "Loading the model, the first time takes a few seconds…", busy: "Too many visitors right now. Try again in a minute.", failed: "No connection. Try again." },
  ru: { close: "Закрыть", more: "Подробнее", thinking: "Думаю…", loading: "Загружаю модель, в первый раз это несколько секунд…", busy: "Сейчас слишком много посетителей. Попробуйте через минуту.", failed: "Нет связи. Попробуйте ещё раз." },
  uz: { close: "Yopish", more: "Batafsil ma'lumot", thinking: "O'ylayapman…", loading: "Model yuklanmoqda, birinchi marta bir necha soniya ketadi…", busy: "Hozir tashrif ko'p. Bir daqiqadan keyin urinib ko'ring.", failed: "Aloqa yo'q. Yana urinib ko'ring." },
};
let facts = {}; // measured numbers from model/report.json, used as {name} or {name:digits} in the texts

const $ = (query, root = document) => root.querySelector(query);
const $$ = (query, root = document) => [...root.querySelectorAll(query)];
const num = (value, digits = 0) => value.toLocaleString(lang === "en" ? "en-US" : "ru-RU",
  { minimumFractionDigits: digits, maximumFractionDigits: digits });
const fill = (text, vars) => text.replace(/\{(\w+)(?::(\d))?\}/g, (all, key, digits) => {
  const value = { ...facts, ...vars }[key];
  return typeof value === "number" ? num(value, +(digits || 0)) : value ?? all;
});
const t = (key, vars) => fill(TEXT[lang][key] ?? COMMON[lang][key] ?? key, vars);

async function api(path, body) {
  const file = body instanceof Blob;
  const reply = await fetch(path, body && { method: "POST", headers: { "Content-Type": file ? body.type : "application/json" }, body: file ? body : JSON.stringify(body) });
  const data = await reply.json().catch(() => ({}));
  if (!reply.ok) throw new Error(typeof data.detail === "string" ? data.detail : "bad_input");
  return data;
}

// A large model is loaded by the first request. If the answer is late, show(text) says what is going on.
async function ask(path, body, show) {
  let done = false;
  setTimeout(async () => {
    const { ready } = done ? {} : await api("api/ready").catch(() => ({ ready: true }));
    if (!done) show(t(ready ? "thinking" : "loading"));
  }, 350);
  try { return await api(path, body); } finally { done = true; }
}
const problem = error => t(COMMON.en[error.message] || TEXT.en[error.message] ? error.message : "failed");

function drawTexts() {
  document.documentElement.lang = lang;
  document.title = t("title");
  $$("[data-t]").forEach(e => e.innerHTML = t(e.dataset.t));
  $$("[data-aria]").forEach(e => e.setAttribute("aria-label", t(e.dataset.aria)));
  $$("[data-lang]").forEach(b => b.setAttribute("aria-pressed", b.dataset.lang === lang));
  $("#notes").innerHTML = TEXT[lang].notes.map(([head, body]) => `<h3>${head}</h3>${fill(body)}`).join("");
}

// Call once: loads the numbers, draws the texts, then runs the page's own draw() now and after every language change.
async function start(draw) {
  const report = await api("api/report");
  facts = report.facts;
  $$("[data-lang]").forEach(b => b.onclick = () => {
    lang = b.dataset.lang;
    try { localStorage.setItem("lang", lang); } catch {}
    const url = new URL(location); url.searchParams.set("lang", lang); history.replaceState(null, "", url);
    drawTexts(); draw(report);
  });
  const sheet = $("#details");
  $("#more").onclick = () => { sheet.showModal(); sheet.scrollTop = 0; };
  sheet.onclick = e => { if (e.target === sheet || e.target.closest("[data-close]")) sheet.close(); };
  drawTexts(); draw(report);
}
