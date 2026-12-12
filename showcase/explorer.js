const $ = (id) => document.getElementById(id);
const ns = "http://www.w3.org/2000/svg";
const c = (k) => getComputedStyle(document.body).getPropertyValue(k).trim();
function el(tag, attrs, text) {
  const n = document.createElementNS(ns, tag);
  for (const [key, value] of Object.entries(attrs)) n.setAttribute(key, value);
  if (text !== undefined) n.textContent = text;
  return n;
}
function graphic(height) {
  const width = Math.max(245, Math.min(920, $("plot").clientWidth));
  const svg = el("svg", {
    class: "graphic",
    viewBox: `0 0 ${width} ${height}`,
    role: "img",
    "aria-label": $("plot-title").textContent,
  });
  $("plot").replaceChildren(svg);
  return [svg, width];
}
function line(svg, x1, y1, x2, y2, stroke, width = 1, dash = "") {
  svg.append(
    el("line", {
      x1,
      y1,
      x2,
      y2,
      stroke,
      "stroke-width": width,
      "stroke-dasharray": dash,
    }),
  );
}
function label(
  svg,
  x,
  y,
  text,
  anchor = "start",
  color = c("--ink"),
  size = 13,
) {
  svg.append(
    el(
      "text",
      {
        x,
        y,
        "text-anchor": anchor,
        fill: color,
        "font-size": size,
        "font-family": "system-ui,sans-serif",
      },
      text,
    ),
  );
}
const fixed = (n, d = 2) => Number(n).toFixed(d);
function table(heads, rows) {
  const tbl = document.createElement("table");
  const h = tbl.createTHead().insertRow();
  for (const s of heads) {
    const th = document.createElement("th");
    th.scope = "col";
    th.textContent = s;
    h.append(th);
  }
  const b = tbl.createTBody();
  for (const row of rows) {
    const tr = b.insertRow();
    for (const s of row) tr.insertCell().textContent = s;
  }
  $("numbers").replaceChildren(tbl);
}
function bars(items) {
  const [s, w] = graphic(items.length * 35 + 20);
  const left = w < 500 ? 100 : 150,
    right = w - 46,
    max = Math.max(...items.map((x) => x[1]), 0.01);
  items.forEach(([name, val, color], i) => {
    const y = i * 35 + 22,
      len = ((right - left) * val) / max;
    label(s, left - 10, y + 4, name, "end");
    line(s, left, y, right, y, "#d6d4c9", 1);
    line(s, left, y, left + len, y, color, 7);
    label(s, left + len + 6, y + 4, fixed(val), "start", color, 12);
  });
}
function parse(text) {
  const [head, ...rest] = text.trim().split(/\r?\n/);
  const ks = head.split(",");
  return rest.map((row) =>
    Object.fromEntries(row.split(",").map((val, i) => [ks[i], val])),
  );
}
function render(rows) {
  const r = rows[0];
  const items = [
    ["Annual bridge", +r.annual_error_million, c("--other")],
    ["Q3 hold", +r.q3_hold_error_million, c("--ink")],
    ["Q3 bridge", +r.q3_bridge_error_million, c("--accent")],
  ];
  bars(items);
  table(
    ["Forecast", "Information available on", "Absolute error (million shares)"],
    items.map(([n, v], i) => [n, i ? r.q3_filed : r.annual_filed, fixed(v, 3)]),
  );
  $("take").textContent =
    `The annual filing was available on ${r.annual_filed}, and Q3 on ${r.q3_filed}. Updating the reported share balance alone ${+r.anchor_gain_million >= 0 ? "reduced" : "raised"} error by ${fixed(Math.abs(r.anchor_gain_million))} million shares. Projecting the remaining share activity reduced the Q3 hold error by a further ${fixed(r.pace_gain_million)} million.`;
}
let all;
function refresh() {
  if (!all) return;
  render(
    all.filter((row) =>
      [...document.querySelectorAll("select[data-field]")].every(
        (sel) => row[sel.dataset.field] === sel.value,
      ),
    ),
  );
}
async function start() {
  try {
    const response = await fetch("forecast-updates.csv");
    if (!response.ok) throw Error(response.status);
    all = parse(await response.text());
    refresh();
    document
      .querySelectorAll("select[data-field]")
      .forEach((s) => s.addEventListener("change", refresh));
    let width = $("plot").clientWidth;
    new ResizeObserver(() => {
      if (width !== $("plot").clientWidth) {
        width = $("plot").clientWidth;
        refresh();
      }
    }).observe($("plot"));
  } catch (e) {
    $("take").textContent =
      "The interactive output could not load. Open the source table below to inspect all scenarios.";
  }
}
start();
