const pauses = document.querySelector("#pauses");
const last = document.querySelector("#return");
const buttons = [...pauses.querySelectorAll("button")];

function choose(active) {
  for (const button of buttons) button.setAttribute("aria-pressed", String(button === active));
  const gap = Number(active.dataset.gap);
  const minutes = 9 * 60 + 5 + gap;
  const time = [Math.floor(minutes / 60), minutes % 60].map(n => String(n).padStart(2, "0")).join(":");
  const separate = gap > 30;
  const heading = document.createElement("b");
  heading.textContent = time + " · Application";
  last.replaceChildren(heading, separate ? "Visit 2" : "Visit 1");
  last.classList.toggle("separate", separate);
  document.querySelector("#totals").textContent =
    "1 visitor identifier · " + (separate ? "2 visits" : "1 visit") + " · 3 page views";
  document.querySelector("#reason").textContent = separate
    ? "After " + gap + " quiet minutes the application opens a new visit. The browser identifier stays the same."
    : "Only " + gap + " minutes have passed since the fees page. All three views belong to one visit.";
}
for (const button of buttons) button.addEventListener("click", () => choose(button));
pauses.hidden = false;
