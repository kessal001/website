/* Only decorative elements move. Links and text are present from first paint. */
(() => {
  const root = document.documentElement;
  const motion = document.querySelector(".av__motion");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const bar = document.querySelector(".scroll-progress");
  const rail = document.querySelector(".timeline__rail");
  const fill = document.querySelector(".timeline__fill");
  let paused = false;
  let frame = 0;

  function paint() {
    frame = 0;
    if (!root.classList.contains("motion-enabled")) return;
    const clamp = (n) => Math.min(1, Math.max(0, n));
    const max = root.scrollHeight - root.clientHeight;
    const rect = rail.getBoundingClientRect();
    const progress = max ? clamp(root.scrollTop / max) : 0;
    const trajectory = clamp((root.clientHeight * 0.65 - rect.top) / (rect.height || 1));
    bar.style.transform = "scaleX(" + progress + ")";
    fill.style.transform = "scaleY(" + trajectory + ")";
  }

  function requestPaint() {
    if (!frame) frame = requestAnimationFrame(paint);
  }

  function updateMotion() {
    const enabled = !reduced.matches && !paused;
    root.classList.toggle("motion-enabled", enabled);
    motion.hidden = reduced.matches;
    motion.textContent = root.lang === "it"
      ? (paused ? "Riprendi" : "Pausa")
      : (paused ? "Resume motion" : "Pause motion");
    if (enabled) {
      window.addEventListener("scroll", requestPaint, { passive: true });
      window.addEventListener("resize", requestPaint);
      requestPaint();
    } else {
      window.removeEventListener("scroll", requestPaint);
      window.removeEventListener("resize", requestPaint);
      if (reduced.matches) {
        bar.style.removeProperty("transform");
        fill.style.removeProperty("transform");
      }
    }
    document.dispatchEvent(new Event("motionchange"));
  }

  motion.addEventListener("click", () => {
    paused = !paused;
    updateMotion();
  });
  reduced.addEventListener("change", updateMotion);
  updateMotion();
})();
