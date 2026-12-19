const guide = document.querySelector("dialog");
const openGuide = document.querySelector("#guide-open");
openGuide.addEventListener("click", () => guide.showModal());
openGuide.disabled = false;

let lab = document.querySelector(".lab");
let pending = false;
// Explanations belong to this document only. Never put them in browser storage.
const reasons = new Map();

function updateTrace() {
  const chosen = lab.querySelector("[name=example]:checked").value;
  const examples = lab.querySelectorAll(".example");
  examples.forEach((example, i) => example.hidden = i !== Number(chosen));
  const example = examples[chosen];
  const index = Number(example.querySelector(":checked")?.value ?? 0);
  example.querySelectorAll(".iteration").forEach((step, i) => step.hidden = i !== index);
  const active = example.querySelector(".iteration:not([hidden])") ?? example.querySelector(".dependency");
  lab.querySelector("#trace-update").textContent = active.innerText + " " + example.querySelector(".outputs").innerText;
}

function activate() {
  document.querySelector(".skip").hash = lab.dataset.stage === "trace" ? "trace-heading" : "prediction";
  lab.querySelector(".trace")?.addEventListener("change", updateTrace);
  const toggle = lab.querySelector("#view-toggle");
  const diagram = lab.querySelector("#diagram");
  if (toggle) toggle.disabled = false;
  toggle?.addEventListener("click", () => {
    diagram.hidden = !diagram.hidden;
    lab.querySelector("#text-view").classList.toggle("visually-hidden", !diagram.hidden);
    toggle.textContent = diagram.hidden ? "Diagram view" : "Text view";
  });

  for (const text of lab.querySelectorAll("[data-reason]")) {
    const reason = reasons.get(text.dataset.reason);
    if (reason) text.textContent = reason;
  }

  const edit = lab.querySelector("#edit");
  const revision = lab.querySelector("#revision");
  if (edit) {
    const keep = lab.querySelector('[value="keep"]');
    edit.addEventListener("click", () => {
      revision.hidden = !revision.hidden;
      keep.hidden = !revision.hidden;
      edit.setAttribute("aria-expanded", String(!revision.hidden));
      edit.textContent = revision.hidden ? "Revise my prediction" : "Cancel revision";
      if (revision.hidden) keep.focus();
      else revision.querySelector(":checked").focus();
    });
  }
  const reason = lab.querySelector("textarea");
  reason?.addEventListener("input", () => reason.setCustomValidity(""));
  for (const form of lab.querySelectorAll("form")) {
    form.addEventListener("input", () => delete form.dataset.submission);
    form.addEventListener("submit", submit);
  }
  lab.querySelector("#loading").hidden = true;
  lab.querySelector("#controls").hidden = false;
}

async function submit(event) {
  event.preventDefault();
  if (pending || !event.submitter) return;
  const form = event.target;
  const action = event.submitter.value;
  const command = {action, attempt: lab.dataset.attempt};
  if (action === "reflect") {
    command.rule = form.elements.rule.value.trim();
    if (!command.rule) {
      form.elements.rule.setCustomValidity("Add your rule before finishing.");
      form.reportValidity();
      return;
    }
  }
  if (action === "predict" || action === "revise") {
    const {prediction, speed, confidence, reason} = Object.fromEntries(new FormData(form));
    if (!reason.trim()) {
      form.elements.reason.setCustomValidity("Add a short reason before continuing.");
      form.reportValidity();
      return;
    }
    command.answer = {prediction, speed, confidence: Number(confidence)};
    command.reason = reason.trim();
    command.submission = form.dataset.submission ??= crypto.randomUUID();
  }

  const status = lab.querySelector("#status");
  const error = lab.querySelector("#error");
  const controls = lab.querySelector("#controls");
  pending = true;
  error.hidden = true;
  controls.inert = true;
  status.textContent = "Saving your step…";
  try {
    const response = await fetch("/practice", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(command),
      signal: AbortSignal.timeout(12000),
    });
    if (!response.ok) {
      if (response.status === 409) {
        error.querySelector("span").textContent = "This attempt has changed. Resume to continue.";
        error.hidden = false;
        error.querySelector("a").focus();
        return;
      }
      throw new Error();
    }
    const next = new DOMParser().parseFromString(await response.text(), "text/html").querySelector(".lab");
    if (!next) throw new Error();
    if (action === "reset") reasons.clear();
    if (command.reason) {
      const key = action === "predict" ? "first" : "revised";
      reasons.set(`${command.attempt}-${key}`, command.reason);
    }
    lab.closest("main").replaceWith(next.closest("main"));
    lab = next;
    activate();
    if (command.rule) lab.querySelector("#own-rule").textContent = command.rule;
    const overview = lab.dataset.stage === "predict" || (lab.querySelector(".results") && !command.rule);
    const target = overview ? document.querySelector("#objective")
      : lab.querySelector(lab.dataset.stage === "trace" ? "#trace-heading" : "#question");
    target.focus({preventScroll: true});
    if (overview) window.scrollTo(0, 0);
    else target.scrollIntoView({block: "start"});
  } catch {
    error.querySelector("span").textContent = "Couldn’t confirm the save. Retry or check your saved step.";
    error.hidden = false;
    controls.inert = false;
    event.submitter.focus();
  } finally {
    pending = false;
    controls.inert = false;
    status.textContent = "";
  }
}

// A restored browser history entry may predate a save in a different tab.
window.addEventListener("pageshow", event => {
  if (event.persisted) location.reload();
});
activate();
