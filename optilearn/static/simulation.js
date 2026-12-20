// The server owns the phase, clock and item order. No solutions or local drafts.
let pending = false;

async function send(path, body) {
  if (pending) return;
  pending = true;
  const main = document.querySelector("main");
  const error = document.querySelector(".sim-error");
  const status = document.querySelector("#sim-status");
  error.hidden = true;
  status.textContent = "Saving your dry run…";
  status.focus({preventScroll: true});
  main.inert = true;
  let stale = false;
  try {
    const response = await fetch("/simulation/" + path, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(12000),
    });
    stale = response.status === 409;
    if (!response.ok) throw new Error();
    location.replace("/simulation");
  } catch {
    pending = false;
    main.inert = false;
    status.textContent = "";
    error.querySelector("span").textContent = stale
      ? "This step has changed. Check your saved progress before continuing."
      : "Couldn’t confirm the save. Check your connection to the local app and reload to see whether it went through.";
    error.hidden = false;
    error.querySelector("a").focus();
  }
}

function step() {
  return document.querySelector("#sim-controls").dataset.step;
}

document.querySelector("#start")?.addEventListener("submit", event => {
  event.preventDefault();
  send("start", {confirm: "synthetic-only", review: event.target.elements.review.checked});
});

document.querySelector("#assessment")?.addEventListener("submit", event => {
  event.preventDefault();
  const fields = new FormData(event.target);
  send("answer", {step: step(), decision: fields.get("decision") || null, reason: fields.get("reason")});
});

document.addEventListener("click", event => {
  const action = event.target.closest("[data-control]")?.dataset.control;
  if (!action) return;
  if (action === "withdraw" && !confirm("Permanently delete this synthetic run and all its ratings?")) return;
  if (action === "revoke" && !confirm("Erase all saved explanations and human ratings for this run?")) return;
  if (action === "miss" && !confirm("Close this run without follow-up responses?")) return;
  send("control", {step: step(), action});
});

window.addEventListener("pageshow", event => {
  if (event.persisted) location.reload();
});

// Expose submission and clock controls only after their handlers are in place.
document.documentElement.classList.add("sim-ready");
