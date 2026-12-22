const guide = document.querySelector("dialog");
const openGuide = document.querySelector("#guide-open");
openGuide.addEventListener("click", () => guide.showModal());
openGuide.disabled = false;

let lab = document.querySelector(".lab");
let pending = false;
// Explanations belong to this document only. Never put them in browser storage.
const reasons = new Map();
const panel = document.querySelector("#data-panel");
const practiceUrl = panel ? "/practice" : "/simulation/practice";
const permission = panel?.querySelector("#permission");
const notice = panel?.querySelector("#data-status");
const remove = panel?.querySelector("#remove");
const confirmation = panel?.querySelector("#confirm-delete");

function showPermission() {
  const saving = lab.dataset.retain === "yes";
  if (panel) {
    panel.querySelector("#saving-state").textContent = saving ? "On" : "Off";
    permission.textContent = saving ? "Stop saving and erase saved reasons" : "Save future reasons for this pair";
  }
  for (const text of lab.querySelectorAll("[data-reason]")) {
    const reason = reasons.get(text.dataset.reason);
    if (reason) text.textContent = reason;
    else {
      text.textContent = saving
        ? "Hidden after reload. Your export still includes any saved reasons."
        : "Reason cleared on reload.";
    }
  }
  const hint = lab.querySelector("#reason-saving");
  if (hint) hint.textContent = saving ? "Your export will include this reason." : "Reason clears on reload.";
}

async function manage(path, fields) {
  if (pending) return;
  pending = true;
  const reload = panel.querySelector("#data-reload");
  reload.hidden = true;
  notice.textContent = "Working…";
  try {
    const response = await fetch("/practice/" + path, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({attempt: lab.dataset.attempt, ...fields}),
      signal: AbortSignal.timeout(12000),
    });
    if (!response.ok) throw new Error();
    if (path === "delete") {
      reasons.clear();
      location.replace("/");
    } else if (path === "privacy") {
      const setting = await response.json();
      lab.dataset.revision = setting.revision;
      lab.dataset.retain = setting.retain ? "yes" : "no";
      showPermission();
      notice.textContent = fields.retain ? "Only new reasons will be saved." : "Saving is off. Saved reasons erased.";
    } else {
      const link = document.createElement("a");
      link.href = URL.createObjectURL(await response.blob());
      link.download = "optilearn-practice." + fields.format;
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 10000);
      notice.textContent = "Download requested.";
    }
  } catch {
    notice.textContent = "Couldn’t confirm this action. Reload to check your settings and saved step.";
    reload.hidden = false;
    if (panel.open) reload.focus();
  } finally {
    pending = false;
  }
}

if (panel) {
  permission.addEventListener("click", () => manage("privacy", {
    purpose: "personal-export-v1", revision: Number(lab.dataset.revision), retain: lab.dataset.retain !== "yes",
  }));
  for (const button of panel.querySelectorAll("[data-format]")) {
    button.addEventListener("click", () => manage("export", {format: button.dataset.format}));
  }
  remove.addEventListener("click", () => {
    remove.hidden = true;
    confirmation.hidden = false;
    panel.querySelector("#cancel-delete").focus();
  });
  panel.querySelector("#cancel-delete").addEventListener("click", () => {
    confirmation.hidden = true;
    remove.hidden = false;
    remove.focus();
  });
  panel.querySelector("#erase").addEventListener("click", () => manage("delete", {}));
}

function updateTrace() {
  const chosen = lab.querySelector("[name=example]:checked").value;
  const examples = lab.querySelectorAll(".example");
  examples.forEach((example, i) => example.hidden = i !== Number(chosen));
  const example = examples[chosen];
  const index = Number(example.querySelector(":checked")?.value ?? 0);
  example.querySelectorAll(".iteration").forEach((step, i) => step.hidden = i !== index);
  const active = example.querySelector(".iteration:not([hidden])") ?? example.querySelector(".dependency");
  // Announce the change once. Full read/write details remain available below the controls.
  const heading = active.querySelector("h3")?.textContent;
  const explanation = active.querySelector(".dependency") ?? active;
  lab.querySelector("#trace-update").textContent = [heading, explanation.innerText.trim(),
    example.querySelector(".outputs").innerText].filter(Boolean).join(" ");
}

function activate() {
  const mode = document.querySelector(".sim-banner") ? "Synthetic practice" : "Practice";
  const mission = document.querySelector("#mission-step").firstChild.textContent.trim();
  document.title = [lab.querySelector("#question").textContent.trim(), mission, mode, "OptiLearn"].join(" · ");
  showPermission();
  lab.querySelector("#data-open")?.addEventListener("click", () => {
    if (!pending && panel.querySelector("#data-reload").hidden) notice.textContent = "";
    remove.hidden = false;
    confirmation.hidden = true;
    panel.showModal();
  });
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
    if (lab.dataset.retain === "yes") command.export_revision = Number(lab.dataset.revision);
    command.submission = form.dataset.submission ??= crypto.randomUUID();
  }

  const status = lab.querySelector("#status");
  const error = lab.querySelector("#error");
  const controls = lab.querySelector("#controls");
  pending = true;
  error.hidden = true;
  status.textContent = "Saving your step…";
  status.focus({preventScroll: true});
  controls.inert = true;
  try {
    const response = await fetch(practiceUrl, {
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
    error.scrollIntoView({block: "nearest"});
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
