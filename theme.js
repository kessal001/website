/* Set the preference before the first stylesheet paints, even on a deep link. */
(() => {
  const root = document.documentElement;
  const system = matchMedia("(prefers-color-scheme: dark)");
  const meta = document.querySelector('meta[name="theme-color"]');
  const key = "lp-colour-scheme";
  let choice;
  let button;

  function apply() {
    const dark = choice === "dark" || (choice !== "light" && system.matches);
    root.dataset.theme = dark ? "dark" : "light";
    meta?.setAttribute("content", dark ? "#131720" : "#f6f4ef");
    button?.setAttribute("aria-pressed", String(dark));
  }

  function restore() {
    try { choice = localStorage.getItem(key); } catch { /* Storage is optional. */ }
    apply();
  }

  restore();
  system.addEventListener("change", apply);
  window.addEventListener("pageshow", restore);
  window.addEventListener("storage", event => {
    if (event.key === key || event.key === null) restore();
  });

  document.addEventListener("DOMContentLoaded", () => {
    button = document.querySelector(".theme-switch");
    if (!button) return;
    apply();
    button.hidden = false;
    button.addEventListener("click", () => {
      choice = root.dataset.theme === "dark" ? "light" : "dark";
      apply();
      try { localStorage.setItem(key, choice); } catch { /* Only this page changes. */ }
    });
  });
})();
