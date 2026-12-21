/* Mobile navigation: full-screen menu toggled by the header button. */
(() => {
  const root = document.documentElement;
  const header = document.querySelector(".site-header");
  const button = header && header.querySelector(".nav-toggle");
  const nav = header && header.querySelector("#site-nav");
  if (!button || !nav) {
    root.classList.remove("has-nav-js");
    return;
  }

  root.classList.add("has-nav-js");
  const background = document.querySelectorAll("main, .site-footer, .skip-link, .site-tools, .site-mark");
  const language = header.querySelector(".language-switch");
  if (language && language.hasAttribute("data-paired")) {
    const target = language.getAttribute("href");
    const updateLanguage = () => {
      language.setAttribute("href", target + location.hash);
    };
    updateLanguage();
    window.addEventListener("hashchange", updateLanguage);
  }
  const links = () => Array.from(nav.querySelectorAll("a"));

  const setOpen = (open, { focusButton = true } = {}) => {
    root.classList.toggle("nav-open", open);
    background.forEach((element) => { element.inert = open; });
    button.setAttribute("aria-expanded", String(open));
    button.querySelector(".nav-toggle__label").textContent = open
      ? (root.lang === "it" ? "Chiudi" : "Close") : "Menu";
    if (open) {
      nav.scrollTop = 0;
      const first = links()[0];
      if (first) first.focus({ preventScroll: true });
    } else if (focusButton) {
      button.focus({ preventScroll: true });
    }
  };

  button.addEventListener("click", () => setOpen(!root.classList.contains("nav-open")));

  window.addEventListener("pageshow", () => {
    if (root.classList.contains("nav-open")) setOpen(false);
  });

  nav.addEventListener("click", (e) => {
    if (e.target.closest("a") && root.classList.contains("nav-open")) setOpen(false);
  });

  document.addEventListener("keydown", (e) => {
    if (!root.classList.contains("nav-open")) return;
    if (e.key === "Escape") {
      setOpen(false);
      return;
    }
    if (e.key !== "Tab") return;
    // Keep focus inside the open menu (button + links).
    const items = [button, ...links()];
    const i = items.indexOf(document.activeElement);
    if (e.shiftKey && i <= 0) {
      e.preventDefault();
      items[items.length - 1].focus();
    } else if (!e.shiftKey && i === items.length - 1) {
      e.preventDefault();
      items[0].focus();
    }
  });

  // Close if the viewport grows past the mobile breakpoint.
  matchMedia("(max-width: 51.25em)").addEventListener("change", (e) => {
    if (!e.matches) {
      const wasOnButton = document.activeElement === button;
      setOpen(false, { focusButton: false });
      if (wasOnButton) links()[0]?.focus({ preventScroll: true });
    } else if (nav.contains(document.activeElement)) {
      button.focus({ preventScroll: true });
    }
  });
})();
