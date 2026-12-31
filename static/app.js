const field = $("#text"), answer = $("#answer");
let from = "uz", turn = 0, examples = [], at = 0, human = "";
const to = () => from === "uz" ? "en" : "uz";
const names = () => { $("#from").textContent = t(from); $("#to").textContent = t(to()); $("#human").textContent = human && t("human", { text: human }); };

async function translate() {
  const text = field.value.trim(), mine = ++turn;
  names();
  if (!text) { answer.textContent = ""; return; }
  const wait = m => { if (mine === turn) { answer.className = "wait"; answer.textContent = m; } };
  wait("…");
  try {
    const r = await ask("api/translate", { text, source: from }, wait);
    if (mine === turn) { answer.className = "new"; answer.textContent = r.text; }
  } catch (e) { wait(problem(e)); }
}
function show() { const x = examples[at]; field.value = x[from]; human = x[to()]; translate(); }
field.oninput = () => { human = ""; $("#human").textContent = ""; };
field.onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("#form").requestSubmit(); } };
$("#form").onsubmit = e => { e.preventDefault(); field.blur(); translate(); };
$("#next").onclick = () => { at = (at + 1) % examples.length; show(); };
$("#swap").onclick = () => {   // an example shows its other side, a visitor's text continues from its translation
  const ready = answer.className === "new" && answer.textContent;
  from = to();
  if (human) return show();
  if (ready) field.value = answer.textContent;
  translate();
};
start(report => {
  field.placeholder = t("write");
  if (examples.length) return names();
  examples = report.examples;
  show();
});
