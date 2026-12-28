let pair = null;
let busy = false;

function render(side, set) {
  const card = document.getElementById(side);
  card.querySelector("img").src = set.img_url;
  card.querySelector("img").alt = set.name;
  card.querySelector(".name").textContent = set.name;
  card.querySelector(".meta").textContent =
    `${set.root_theme} · ${set.year} · ${set.num_parts.toLocaleString()} pieces`;
}

function showError(message) {
  document.getElementById("error").textContent = message;
}

async function loadPair() {
  const res = await fetch("/pair");
  if (!res.ok) throw new Error(`Could not load a pair (${res.status})`);
  pair = await res.json();
  render("a", pair.a);
  render("b", pair.b);
}

async function vote(side) {
  if (busy || !pair) return;
  busy = true;
  try {
    const winner = pair[side];
    const loser = pair[side === "a" ? "b" : "a"];
    const res = await fetch("/vote", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ winner: winner.set_num, loser: loser.set_num }),
    });
    if (!res.ok) throw new Error(`Vote failed (${res.status})`);
    const data = await res.json();
    document.getElementById("count").textContent = data.total_votes;
    await loadPair();
    showError("");
  } catch (err) {
    showError(err.message);
  } finally {
    busy = false;
  }
}

async function skip() {
  if (busy) return;
  busy = true;
  try {
    await loadPair();
  } catch (err) {
    showError(err.message);
  } finally {
    busy = false;
  }
}

document.getElementById("a").addEventListener("click", () => vote("a"));
document.getElementById("b").addEventListener("click", () => vote("b"));
document.getElementById("skip").addEventListener("click", skip);

document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft") vote("a");
  else if (e.key === "ArrowRight") vote("b");
  else if (e.key.toLowerCase() === "s") skip();
});

async function init() {
  try {
    const res = await fetch("/stats");
    const data = await res.json();
    document.getElementById("count").textContent = data.total_votes;
    await loadPair();
  } catch (err) {
    showError(err.message);
  }
}

init();