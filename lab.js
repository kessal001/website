/* Independent, local demonstrations. No uploads, APIs, or stored inputs. */
(() => {
  const it = document.documentElement.lang === "it";
  const t = (en, italian) => it ? italian : en;
  const number = (value, precision = 0) => new Intl.NumberFormat(
    t("en-GB", "it-IT"), { maximumFractionDigits: precision }
  ).format(value);
  const signed = (value, precision = 1) => (value > 0 ? "+" : "") + number(value, precision);
  const money = (thousands) => "€" + number(thousands * 1000);

  function sales(form) {
    const b = form.elements.store;
    const mark = (el, value) => {
      el.style.setProperty("--size", (value / 70 * 100) + "%");
      el.classList.toggle("short", value < 50);
    };
    form.querySelector("[data-target]").addEventListener("click", () => {
      b.value = 50;
      b.dispatchEvent(new Event("input", { bubbles: true }));
    });
    return () => {
      const current = Number(b.value);
      const total = 62 + current + 54;
      const change = signed((total - 150) / 150 * 100) + "%";
      const gap = Math.abs(current - 50);
      const note = current === 50
        ? t("Store B is on target.", "Il negozio B è in linea con l’obiettivo.")
        : current < 50
          ? t("Store B is " + money(gap) + " below target.", "Al negozio B mancano " + money(gap) + " per raggiungere l’obiettivo.")
          : t("Store B is " + money(gap) + " above target.", "Il negozio B supera l’obiettivo di " + money(gap) + ".");
      b.setAttribute("aria-valuetext", money(current));
      form.querySelector("[data-value]").textContent = money(current);
      form.querySelector("[data-amount]").textContent = money(current);
      mark(form.querySelector("[data-bar]"), current);
      form.querySelector("[data-total]").textContent = money(total);
      form.querySelector("[data-delta]").textContent = change;
      form.querySelector("[data-insight]").textContent = note;
    };
  }

  // This small synthetic table models the column profiler without reading private files.
  function schema(form) {
    const rows = [
      ["A", "101", 12], ["A", "102", 18], ["B", "101", null], ["B", "103", 7],
      ["C", "104", 11], ["B", "103", 7], ["C", "102", null], ["A", "105", 23]
    ];
    const body = form.querySelector("tbody");
    return () => {
      const column = Number(form.elements.column.value);
      const store = form.elements.filterBy.value;
      const filtered = rows.filter(row => !store || row[0] === store);
      const valid = filtered.map(row => row[column]).filter(value => value !== null);
      const distinct = new Set(valid).size;
      const missing = filtered.length - valid.length;
      const field = form.elements.column.selectedOptions[0].textContent;
      form.querySelectorAll("thead th").forEach((el, i) => {
        el.classList.toggle("active-field", i === column);
      });
      body.replaceChildren(...filtered.map(row => {
        const tr = document.createElement("tr");
        row.forEach((value, i) => {
          const td = document.createElement("td");
          td.textContent = value ?? "NULL";
          if (value === null) td.classList.add("null-value");
          if (i === column) td.classList.add("active-field");
          tr.append(td);
        });
        return tr;
      }));
      form.querySelector("[data-insight]").textContent = field + " · " +
        t("Rows ", "Righe ") + filtered.length + " · " + t("Distinct values ", "Valori distinti ") +
        distinct + " · " + t("Missing ", "Mancanti ") + missing;
    };
  }

  // Path coordinates are in the same fixed viewBox as the guide line and axes.
  function drawCurve(form, valueAt, ceiling, position, steps) {
    const point = x => [12 + x * 456, 158 - 144 * valueAt(x) / ceiling];
    const path = Array.from({ length: steps + 1 }, (_, step) =>
      (step === 0 ? "M" : "L") + point(step / steps).join(" ")
    ).join(" ");
    const [x, y] = point(position);
    form.querySelector("[data-path]").setAttribute("d", path);
    form.querySelector("[data-guide]").setAttribute("d", "M" + x + " 158V" + y);
    const dot = form.querySelector("[data-point]");
    dot.setAttribute("cx", x);
    dot.setAttribute("cy", y);
  }

  function risk(form) {
    const { weight, correlation } = form.elements;
    return () => {
      const fraction = Number(weight.value) / 100;
      const rho = Number(correlation.value) / 100;
      const sigma = w => {
        const a = w * 10;
        const b = (1 - w) * 20;
        return Math.sqrt(Math.max(0, a * a + b * b + 2 * a * b * rho));
      };
      form.querySelector("[data-value]").textContent = weight.value + "%";
      weight.setAttribute("aria-valuetext", weight.value + "%");
      form.querySelector("[data-rho]").textContent = number(rho, 2);
      correlation.setAttribute("aria-valuetext", number(rho, 2));
      form.querySelector("[data-total]").textContent = number(sigma(fraction), 2) + "%";
      form.querySelector("[data-insight]").textContent =
        "A " + weight.value + "% · B " + (100 - Number(weight.value)) + "% · ρ = " + number(rho, 2);
      drawCurve(form, sigma, 20, fraction, 150);
    };
  }

  function series(form) {
    const input = form.elements.terms;
    const limit = Math.PI ** 2 / 6;
    const sums = [0];
    for (let k = 1; k <= Number(input.max); k++) sums.push(sums[k - 1] + 1 / (k * k));
    return () => {
      const n = Number(input.value);
      const last = sums.length - 1;
      form.querySelector("[data-value]").textContent = n;
      form.querySelector("[data-total]").textContent = number(sums[n], 6);
      form.querySelector("[data-insight]").textContent = t("Gap to π²/6", "Distanza da π²/6") +
        " ≈ " + number(limit - sums[n], 6);
      drawCurve(form, x => sums[1 + Math.round((last - 1) * x)], limit, (n - 1) / (last - 1), last - 1);
    };
  }

  const initialise = { sales, schema, risk, series };
  document.querySelectorAll("form[data-demo]").forEach(form => {
    const refresh = initialise[form.dataset.demo](form);
    form.addEventListener("input", refresh);
    // The browser restores default input values after dispatching the reset event.
    form.addEventListener("reset", () => requestAnimationFrame(refresh));
    form.addEventListener("submit", event => event.preventDefault());
    window.addEventListener("pageshow", refresh);
    refresh();
    form.hidden = false;
    form.closest(".experiment").querySelector(".demo-fallback").hidden = true;
  });
})();
