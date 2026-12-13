import nextTest from "./extension.js";
// Read-only study. A link encodes only a slice and a reference row.
// Public study data is independent of any notes or live workspace inputs.
const spec = {
  title: "Does the best share forecast also win in a typical year?",
  answer:
    "Across 15 Berkshire Hathaway year-ends, continuing the current pace cut mean absolute error from 30.88 to 13.19 basis points versus holding Q3 shares fixed. Median error went the other way, from 4.28 to 4.96.",
  metric: "Absolute error relative to Q3 shares (bp)",
  unit: " bp",
  digits: 2,
  method:
    "We reconstructed both share classes from 32 issuer reports. Each year from 2011 to 2025, we used only reports dated before December 1 to predict year-end shares. Current pace extends the net change since last December. Fitted pace uses only prior forecast errors to scale that change. Lower is better.",
  boundary:
    "These retrospective forecasts cover one issuer. Report dates establish document order. Public release times may differ. This study does not predict returns.",
  source: "Berkshire Hathaway annual and third-quarter reports, 2010 to 2025",
  sourceUrl: "https://www.berkshirehathaway.com/reports.html",
  tag: "15 fiscal years",
  teaser: "Berkshire’s lowest average forecast error hides a different winner by median.",
  action: "Inspect years",
  filter: "Forecast errors",
  accent: "#2a5319",
  tint: "#edf2db",
  reading:
    "Errors are absolute, in basis points relative to Q3 shares. A lower value is better. Select a fiscal year to compare the estimates against the original filings.",
  key: "fin",
  code: "https://github.com/limingrui679-design/finreplay-os/tree/main/product/validation/replication",
  views: [
    {
      name: "Mean · FY2011–25",
      rows: [
        ["Hold Q3", 30.875056, "Median 4.28 bp. Q3 balance carried forward."],
        ["Current pace", 13.192111, "Median 4.96 bp. Beat hold in 8 of 15 years."],
        ["Prior Q4 change", 31.880943, "Median 15.55 bp. Beat hold in 7 of 15 years."],
        ["Fitted pace", 14.523619, "Median 8.16 bp. Beat hold in 4 of 15 years."],
        ["Freeze B shares", 35.258395, "Median 40.63 bp. Beat hold in 6 of 15 years."],
      ],
      note: "",
    },
    {
      name: "Median · FY2011–25",
      rows: [
        ["Hold Q3", 4.280828, "Mean 30.88 bp"],
        ["Current pace", 4.964806, "Mean 13.19 bp"],
        ["Prior Q4 change", 15.549875, "Mean 31.88 bp"],
        ["Fitted pace", 8.158565, "Mean 14.52 bp"],
        ["Freeze B shares", 40.634301, "Mean 35.26 bp"],
      ],
      note: "",
    },
    {
      name: "FY 2025",
      rows: [
        ["Hold Q3", 0.0, "Predicted 1,438,223.4 Class A equivalents"],
        ["Current pace", 0.0, "Predicted 1,438,223.4 Class A equivalents"],
        ["Prior Q4 change", 4.27899673, "Predicted 1,438,838.8 Class A equivalents"],
        ["Fitted pace", 0.0, "Predicted 1,438,223.4 Class A equivalents"],
        ["Freeze B shares", 56.55878937, "Predicted 1,430,089.0 Class A equivalents"],
      ],
      note: "FY2025 actual balance 1,438,223.4 Class A equivalents. All five rules use only reports available before 2025-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 22", "https://www.berkshirehathaway.com/qtrly/3rdqtr25.pdf#page=22"],
        ["Annual report · p. 128", "https://www.berkshirehathaway.com/2025ar/2025ar.pdf#page=128"],
      ],
    },
    {
      name: "FY 2024",
      rows: [
        ["Hold Q3", 4.28082849, "Predicted 1,437,608.0 Class A equivalents"],
        ["Current pace", 13.33045237, "Predicted 1,436,307.0 Class A equivalents"],
        ["Prior Q4 change", 32.5457656, "Predicted 1,433,544.6 Class A equivalents"],
        ["Fitted pace", 13.33045237, "Predicted 1,436,307.0 Class A equivalents"],
        ["Freeze B shares", 40.63430135, "Predicted 1,432,381.8 Class A equivalents"],
      ],
      note: "FY2024 actual balance 1,438,223.4 Class A equivalents. All five rules use only reports available before 2024-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 24", "https://www.berkshirehathaway.com/qtrly/3rdqtr24.pdf#page=24"],
        ["Annual report · p. 126", "https://www.berkshirehathaway.com/2024ar/2024ar.pdf#page=126"],
      ],
    },
    {
      name: "FY 2023",
      rows: [
        ["Hold Q3", 28.10972342, "Predicted 1,445,546.1 Class A equivalents"],
        ["Current pace", 4.96480579, "Predicted 1,440,765.0 Class A equivalents"],
        ["Prior Q4 change", 15.54987461, "Predicted 1,439,234.9 Class A equivalents"],
        ["Fitted pace", 4.96480579, "Predicted 1,440,765.0 Class A equivalents"],
        ["Freeze B shares", 14.38706301, "Predicted 1,439,403.0 Class A equivalents"],
      ],
      note: "FY2023 actual balance 1,441,482.7 Class A equivalents. All five rules use only reports available before 2023-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 24", "https://www.berkshirehathaway.com/qtrly/3rdqtr23.pdf#page=24"],
        ["Annual report · p. 131", "https://www.berkshirehathaway.com/2023ar/2023ar.pdf#page=131"],
      ],
    },
    {
      name: "FY 2022",
      rows: [
        ["Hold Q3", 43.04914111, "Predicted 1,466,044.6 Class A equivalents"],
        ["Current pace", 16.87926267, "Predicted 1,462,208.0 Class A equivalents"],
        ["Prior Q4 change", 63.82208377, "Predicted 1,450,376.8 Class A equivalents"],
        ["Fitted pace", 16.87926267, "Predicted 1,462,208.0 Class A equivalents"],
        ["Freeze B shares", 0.42114496, "Predicted 1,459,671.6 Class A equivalents"],
      ],
      note: "FY2022 actual balance 1,459,733.4 Class A equivalents. All five rules use only reports available before 2022-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 22", "https://www.berkshirehathaway.com/qtrly/3rdqtr22.pdf#page=22"],
        ["Annual report · p. 121", "https://www.berkshirehathaway.com/2022ar/2022ar.pdf#page=121"],
      ],
    },
    {
      name: "FY 2021",
      rows: [
        ["Hold Q3", 104.93488769, "Predicted 1,493,097.1 Class A equivalents"],
        ["Current pace", 9.86402832, "Predicted 1,475,956.5 Class A equivalents"],
        ["Prior Q4 change", 73.72774631, "Predicted 1,466,421.1 Class A equivalents"],
        ["Fitted pace", 9.86402832, "Predicted 1,475,956.5 Class A equivalents"],
        ["Freeze B shares", 52.72078128, "Predicted 1,485,301.1 Class A equivalents"],
      ],
      note: "FY2021 actual balance 1,477,429.3 Class A equivalents. All five rules use only reports available before 2021-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 21", "https://www.berkshirehathaway.com/qtrly/3rdqtr21.pdf#page=21"],
        ["Annual report · p. 119", "https://www.berkshirehathaway.com/2021ar/2021ar.pdf#page=119"],
      ],
    },
    {
      name: "FY 2020",
      rows: [
        ["Hold Q3", 169.84244512, "Predicted 1,570,636.0 Class A equivalents"],
        ["Current pace", 53.71507587, "Predicted 1,552,396.7 Class A equivalents"],
        ["Prior Q4 change", 126.80010773, "Predicted 1,563,875.7 Class A equivalents"],
        ["Fitted pace", 53.71507587, "Predicted 1,552,396.7 Class A equivalents"],
        ["Freeze B shares", 60.76468637, "Predicted 1,553,503.9 Class A equivalents"],
      ],
      note: "FY2020 actual balance 1,543,960.0 Class A equivalents. All five rules use only reports available before 2020-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 23", "https://www.berkshirehathaway.com/qtrly/3rdqtr20.pdf#page=23"],
        ["Annual report · p. 127", "https://www.berkshirehathaway.com/2020ar/2020ar.pdf#page=127"],
      ],
    },
    {
      name: "FY 2019",
      rows: [
        ["Hold Q3", 41.43108284, "Predicted 1,631,718.1 Class A equivalents"],
        ["Current pace", 22.40710097, "Predicted 1,628,613.9 Class A equivalents"],
        ["Prior Q4 change", 33.21976238, "Predicted 1,630,378.2 Class A equivalents"],
        ["Fitted pace", 41.43108284, "Predicted 1,631,718.1 Class A equivalents"],
        ["Freeze B shares", 0.56236341, "Predicted 1,624,865.9 Class A equivalents"],
      ],
      note: "FY2019 actual balance 1,624,957.7 Class A equivalents. All five rules use only reports available before 2019-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 24", "https://www.berkshirehathaway.com/qtrly/3rdqtr19.pdf#page=24"],
        ["Annual report · p. 123", "https://www.berkshirehathaway.com/2019ar/2019ar.pdf#page=123"],
      ],
    },
    {
      name: "FY 2018",
      rows: [
        ["Hold Q3", 8.1585648, "Predicted 1,642,269.2 Class A equivalents"],
        ["Current pace", 2.87034213, "Predicted 1,641,400.8 Class A equivalents"],
        ["Prior Q4 change", 8.94978301, "Predicted 1,642,399.2 Class A equivalents"],
        ["Fitted pace", 8.1585648, "Predicted 1,642,269.2 Class A equivalents"],
        ["Freeze B shares", 26.87961481, "Predicted 1,636,515.0 Class A equivalents"],
      ],
      note: "FY2018 actual balance 1,640,929.4 Class A equivalents. All five rules use only reports available before 2018-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 24", "https://www.berkshirehathaway.com/qtrly/3rdqtr18.pdf#page=24"],
        ["Annual report · p. 120", "https://www.berkshirehathaway.com/2018ar/2018ar.pdf#page=120"],
      ],
    },
    {
      name: "FY 2017",
      rows: [
        ["Hold Q3", 0.79004097, "Predicted 1,644,716.4 Class A equivalents"],
        ["Current pace", 0.02054663, "Predicted 1,644,849.7 Class A equivalents"],
        ["Prior Q4 change", 0.96960587, "Predicted 1,645,005.8 Class A equivalents"],
        ["Fitted pace", 0.79004097, "Predicted 1,644,716.4 Class A equivalents"],
        ["Freeze B shares", 45.24024892, "Predicted 1,637,405.6 Class A equivalents"],
      ],
      note: "FY2017 actual balance 1,644,846.3 Class A equivalents. All five rules use only reports available before 2017-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 22", "https://www.berkshirehathaway.com/qtrly/3rdqtr17.pdf#page=22"],
        ["Annual report · p. 127", "https://www.berkshirehathaway.com/2017ar/2017ar.pdf#page=127"],
      ],
    },
    {
      name: "FY 2016",
      rows: [
        ["Hold Q3", 1.76038004, "Predicted 1,644,031.4 Class A equivalents"],
        ["Current pace", 0.45708246, "Predicted 1,644,245.6 Class A equivalents"],
        ["Prior Q4 change", 1.52923279, "Predicted 1,644,069.4 Class A equivalents"],
        ["Fitted pace", 1.76038004, "Predicted 1,644,031.4 Class A equivalents"],
        ["Freeze B shares", 47.97435619, "Predicted 1,636,433.6 Class A equivalents"],
      ],
      note: "FY2016 actual balance 1,644,320.8 Class A equivalents. All five rules use only reports available before 2016-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 22", "https://www.berkshirehathaway.com/qtrly/3rdqtr16.pdf#page=22"],
        ["Annual report · p. 71", "https://www.berkshirehathaway.com/2016ar/2016ar.pdf#page=71"],
      ],
    },
    {
      name: "FY 2015",
      rows: [
        ["Hold Q3", 0.23124236, "Predicted 1,643,355.2 Class A equivalents"],
        ["Current pace", 0.68314162, "Predicted 1,643,505.5 Class A equivalents"],
        ["Prior Q4 change", 0.34597916, "Predicted 1,643,450.1 Class A equivalents"],
        ["Fitted pace", 0.23124236, "Predicted 1,643,355.2 Class A equivalents"],
        ["Freeze B shares", 31.11008567, "Predicted 1,638,280.7 Class A equivalents"],
      ],
      note: "FY2015 actual balance 1,643,393.2 Class A equivalents. All five rules use only reports available before 2015-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 22", "https://www.berkshirehathaway.com/qtrly/3rdqtr15.pdf#page=22"],
        ["Annual report · p. 67", "https://www.berkshirehathaway.com/2015ar/2015ar.pdf#page=67"],
      ],
    },
    {
      name: "FY 2014",
      rows: [
        ["Hold Q3", 0.57741152, "Predicted 1,642,814.5 Class A equivalents"],
        ["Current pace", 2.91512284, "Predicted 1,642,430.4 Class A equivalents"],
        ["Prior Q4 change", 0.13279243, "Predicted 1,642,931.1 Class A equivalents"],
        ["Fitted pace", 0.57741152, "Predicted 1,642,814.5 Class A equivalents"],
        ["Freeze B shares", 51.02179881, "Predicted 1,634,527.4 Class A equivalents"],
      ],
      note: "FY2014 actual balance 1,642,909.3 Class A equivalents. All five rules use only reports available before 2014-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 20", "https://www.berkshirehathaway.com/qtrly/3rdqtr14.pdf#page=20"],
        ["Annual report · p. 79", "https://www.berkshirehathaway.com/2014ar/2014ar.pdf#page=79"],
      ],
    },
    {
      name: "FY 2013",
      rows: [
        ["Hold Q3", 0.70976201, "Predicted 1,643,837.4 Class A equivalents"],
        ["Current pace", 1.11906267, "Predicted 1,644,138.0 Class A equivalents"],
        ["Prior Q4 change", 58.15075551, "Predicted 1,634,395.0 Class A equivalents"],
        ["Fitted pace", 0.70976201, "Predicted 1,643,837.4 Class A equivalents"],
        ["Freeze B shares", 62.95569818, "Predicted 1,633,605.2 Class A equivalents"],
      ],
      note: "FY2013 actual balance 1,643,954.1 Class A equivalents. All five rules use only reports available before 2013-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 21", "https://www.berkshirehathaway.com/qtrly/3rdqtr13.pdf#page=21"],
        ["Annual report · p. 59", "https://www.berkshirehathaway.com/2013ar/2013ar.pdf#page=59"],
      ],
    },
    {
      name: "FY 2012",
      rows: [
        ["Hold Q3", 57.14376504, "Predicted 1,652,387.7 Class A equivalents"],
        ["Current pace", 60.35724137, "Predicted 1,652,918.7 Class A equivalents"],
        ["Prior Q4 change", 55.03877072, "Predicted 1,652,039.9 Class A equivalents"],
        ["Fitted pace", 57.14376504, "Predicted 1,652,387.7 Class A equivalents"],
        ["Freeze B shares", 23.61970455, "Predicted 1,646,848.2 Class A equivalents"],
      ],
      note: "FY2012 actual balance 1,642,945.3 Class A equivalents. All five rules use only reports available before 2012-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 20", "https://www.berkshirehathaway.com/qtrly/3rdqtr12.pdf#page=20"],
        ["Annual report · p. 58", "https://www.berkshirehathaway.com/2012ar/2012ar.pdf#page=58"],
      ],
    },
    {
      name: "FY 2011",
      rows: [
        ["Hold Q3", 2.10656699, "Predicted 1,651,154.1 Class A equivalents"],
        ["Current pace", 8.29840467, "Predicted 1,652,176.4 Class A equivalents"],
        ["Prior Q4 change", 3.15288969, "Predicted 1,651,326.8 Class A equivalents"],
        ["Fitted pace", 8.29840467, "Predicted 1,652,176.4 Class A equivalents"],
        ["Freeze B shares", 14.02529548, "Predicted 1,648,490.5 Class A equivalents"],
      ],
      note: "FY2011 actual balance 1,650,806.3 Class A equivalents. All five rules use only reports available before 2011-12-01. Lower error is better.",
      filings: [
        ["Q3 filing · p. 17", "https://www.berkshirehathaway.com/qtrly/3rdqtr11.pdf#page=17"],
        ["Annual report · p. 56", "https://www.berkshirehathaway.com/2011ar/2011ar.pdf#page=56"],
      ],
    },
  ],
};
const guide = {
  label: "What happens without the biggest years?",
  actions: [
    [0, 0, "Mean error"],
    [1, 0, "Median error"],
    [7, 0, "FY 2020"],
    [6, 0, "FY 2021"],
  ],
  data: {
    1: {
      tests: 15,
      pace_wins: 15,
      minimum_gap_bp: 10.6512,
      years_removed_at_minimum: [2020],
      maximum_gap_bp: 19.592414,
    },
    2: {
      tests: 105,
      pace_wins: 105,
      minimum_gap_bp: 4.15738,
      years_removed_at_minimum: [2020, 2021],
      maximum_gap_bp: 21.575818,
    },
    3: {
      tests: 455,
      pace_wins: 455,
      minimum_gap_bp: 2.323005,
      years_removed_at_minimum: [2020, 2021, 2022],
      maximum_gap_bp: 23.641592,
    },
    4: {
      tests: 1365,
      pace_wins: 1365,
      minimum_gap_bp: 0.430104,
      years_removed_at_minimum: [2020, 2021, 2022, 2023],
      maximum_gap_bp: 26.003347,
    },
    5: {
      tests: 3003,
      pace_wins: 3001,
      minimum_gap_bp: -1.429283,
      years_removed_at_minimum: [2019, 2020, 2021, 2022, 2023],
      maximum_gap_bp: 28.648872,
    },
  },
  groups: [],
};

function explorer(spec, guide, route) {
  let digits = spec.digits;
  const enc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
    );
  const num = (v, d = digits) =>
    v
      .toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })
      .replace(/^-/, "−");
  const signed = (x) => (x > 0 ? "+" : "") + num(x) + (unit === "%" ? " pp" : unit);
  let unit = spec.unit,
    metric = spec.metric;
  const value = (v) => num(v) + unit;
  const dom = (root, q) => root.querySelector(q);
  const viewUrl = (a, b) => {
    const u = new URL(location.pathname, location.origin);
    u.searchParams.set(route, a + "." + b);
    return u;
  };
  function chart(rows, reference, width, standalone = false, slice = "") {
    const narrow = width < 600,
      left = narrow ? 9 : Math.max(182, Math.min(245, width * 0.26));
    const right = narrow ? width - 10 : width - 108;
    const W = right - left;
    const spans = rows.some((r) => r[3]);
    const values = rows.flatMap((r) => [r[1], ...(r[3] || [])]);
    const lo = Math.min(0, ...values),
      hi = Math.max(0, ...values);
    const x = (v) => left + (W * (v - lo)) / (hi - lo || 1);
    const zero = x(0);
    const stack =
      narrow && rows.some(([label, n]) => (label.length + value(n).length) * 7.7 + 25 > width);
    const step = stack ? 95 : narrow ? 78 : 59,
      header = standalone ? 115 : 0;
    const H = header + step * rows.length + 29 + (standalone ? 70 : 0);
    const ink = "#122635",
      accent = spec.accent;
    const text = (x, y, s, sz, weight = 500, anchor = "start", color = ink) =>
      `<text x="${x}" y="${y}" font-size="${sz}" font-weight="${weight}" text-anchor="${anchor}" fill="${color}">${enc(s)}</text>`;
    const line = (a, b, c, d, color, stroke = 1, dash = "") =>
      `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${color}" stroke-width="${stroke}" stroke-dasharray="${dash}"/>`;
    const pieces = [
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${H}" width="${width}" height="${H}" role="img" aria-label="${enc(metric + ". " + slice + ". " + rows.map((r) => r[0] + " " + value(r[1]) + (r[3] ? " interval " + r[3].map((v) => num(v)).join(" to ") : "")).join(". "))}" font-family="Arial, sans-serif"><rect width="100%" height="100%" fill="white"/>`,
    ];
    if (standalone)
      pieces.push(
        text(12, 32, spec.title, 23, 700),
        text(12, 63, metric + "   /   " + slice, 17, 600),
        text(
          12,
          90,
          (spans ? "Whiskers show 95% intervals. " : "") +
            "Diamond marks the reference. Bars start at zero.",
          15,
        ),
      );
    rows.forEach((row, i) => {
      const [name, v, , ci] = row;
      const top = header + i * step,
        y = top + (stack ? 64 : narrow ? 47 : 29),
        at = x(v);
      const col = i === reference ? ink : accent;
      if (i === reference)
        pieces.push(
          `<rect x="0" y="${top + 2}" width="100%" height="${step - 4}" rx="6" fill="#edf3f6"/>`,
        );
      const ty = narrow ? top + 23 : y + 5;
      pieces.push(
        text(9, ty, name, narrow ? 13 : 14, i === reference ? 700 : 500),
        text(width - 9, stack ? ty + 18 : ty, value(v), narrow ? 13 : 15, 700, "end", col),
        line(left, y, right, y, "#ced9dd", 2),
        line(zero, y - 15, zero, y + 15, "#5d6c76", 1.1),
        line(zero, y, at, y, col, ci ? 7 : 11),
      );
      if (ci)
        pieces.push(
          line(x(ci[0]), y, x(ci[1]), y, ink, 1.7),
          ...ci.map((v) => line(x(v), y - 7, x(v), y + 7, ink, 1.8)),
        );
      pieces.push(
        i === reference
          ? `<path d="M${at} ${y - 8} l8 8 -8 8 -8 -8Z" stroke="white" stroke-width="1.5" fill="${col}"/>`
          : `<circle cx="${at}" cy="${y}" r="5.8" stroke="white" stroke-width="1.6" fill="${col}"/>`,
      );
    });
    const lowEnd = H - (standalone ? 70 : 0);
    const ticks = [
      [lo, left, "start"],
      [hi, right, "end"],
    ];
    if (lo < 0 && hi > 0 && Math.min(zero - left, right - zero) > 80)
      ticks.push([0, zero, "middle"]);
    for (const [v, at, a] of ticks)
      pieces.push(text(at, lowEnd - 8, num(v, v === 0 ? 0 : digits), 12, 600, a, "#485866"));
    if (standalone)
      pieces.push(text(12, lowEnd + 24, spec.source, 15), text(12, lowEnd + 49, spec.code, 14));
    return pieces.join("") + "</svg>";
  }
  function download(name, type, data) {
    const u = URL.createObjectURL(new Blob([data], { type })),
      a = document.createElement("a");
    a.href = u;
    a.download = spec.key + (route === "test" ? "-test-" : "-") + name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(u), 2000);
  }
  function mount(origin, idx = 0, ref = 0) {
    if (document.querySelector("dialog[open]")) return;
    const d = document.createElement("dialog");
    d.id = "replica";
    d.dataset.studyRoute = route;
    d.setAttribute("aria-labelledby", "replica-title");
    d.style.setProperty("--rp", spec.accent);
    document.body.append(d);
    const options = (labels) =>
      labels.map((v, i) => `<option value="${i}">${enc(v)}</option>`).join("");
    const viewOptions = guide.groups.length
      ? guide.groups
          .map(
            ([label, from, to]) =>
              `<optgroup label="${enc(label)}">${spec.views
                .slice(from, to)
                .map((v, n) => `<option value="${n + from}">${enc(v.name)}</option>`)
                .join("")}</optgroup>`,
          )
          .join("")
      : options(spec.views.map((v) => v.name));
    d.innerHTML = `<div class="rp-head"><span>${enc(spec.tag)}</span><button type="button" data-rp="close" autofocus>Close <span aria-hidden="true">×</span></button></div>
 <div class="rp-body">
 <h2 id="replica-title">${enc(spec.title)}</h2><p class="rp-find">${enc(spec.answer)}</p>
 <div class="rp-jumps" role="group" aria-label="${enc(guide.label)}">
 <strong>${enc(guide.label)}</strong>
 ${guide.actions.map(([, , name], i) => `<button type="button" data-jump="${i}">${enc(name)}</button>`).join("")}</div>
 <div class="rp-tools">
 <label ${spec.views.length < 2 ? "hidden" : ""}>${enc(spec.filter)}<select data-rp="slice">${viewOptions}</select></label>
 <label>Compare against<select data-rp="ref"></select></label>
 <button data-rp="reset" type="button">Reset comparison</button>
 </div>
 <div class="rp-cue" role="status" aria-atomic="true"><strong></strong><span></span></div>
 <div class="rp-results">
 <section aria-labelledby="rp-caption"><h3 id="rp-caption">${enc(spec.metric)}</h3>
 <p class="rp-key"></p>
 <div data-rp="plot"></div><p class="rp-reading"></p><div class="rp-filings rp-links"></div></section>
 <section aria-labelledby="rp-caption2"><h3 id="rp-caption2">Difference from <span data-rp="base"></span></h3>
 <div data-rp="list"></div></section></div>
 <div class="rp-controls">
 <button type="button" data-rp="share">Copy comparison link</button>
 <button type="button" data-rp="image">Save chart (SVG)</button>
 <button type="button" data-rp="csv">Download CSV</button></div>
 <p role="status" class="rp-msg"></p>
 <div class="rp-context"><div><h3>How we tested it</h3><p>${enc(spec.method)}</p></div>
 <div><h3>Reading the result</h3><p>${enc(spec.boundary)}</p></div></div>
 <div class="rp-links"><a target="_blank" rel="noopener noreferrer" href="${enc(spec.sourceUrl)}">${enc(spec.source)} ↗</a>
 <a target="_blank" rel="noopener noreferrer" href="${enc(spec.code)}">Reproduce on GitHub ↗</a>
 <a href="${enc(new URL(route === "test" ? "extension.json" : "replication.json", import.meta.url).href)}" download="${spec.key}-results.json">Full results (JSON)</a></div></div>`;
    if (!guide.actions.length) {
      dom(d, ".rp-jumps").hidden = true;
      dom(d, ".rp-cue").hidden = true;
    }
    const el = (n) => dom(d, '[data-rp="' + n + '"]');
    const select = el("slice"),
      pick = el("ref"),
      plot = el("plot"),
      note = dom(d, ".rp-msg");
    let cur, rows;
    const draw = () => {
      if (plot.clientWidth > 0)
        plot.innerHTML = chart(rows, ref, plot.clientWidth, false, cur.name);
    };
    function describePair() {
      if (route === "test") return [cur.name, cur.note];

      if (idx >= 2) {
        const delta = rows[0][1] - rows[1][1];
        return [
          cur.name + " · current pace vs holding Q3",
          (delta === 0
            ? "The two forecasts tied."
            : "Current pace " +
              (delta > 0 ? "cut" : "raised") +
              " absolute error by " +
              num(Math.abs(delta), 2) +
              " bp.") +
            " Check the Q3 and annual reports below. Each share count uses Class A equivalents.",
        ];
      }
      const one = guide.data["1"],
        four = guide.data["4"],
        five = guide.data["5"];
      return idx === 0
        ? [
            "Does one year drive the average?",
            "Current pace kept its lead in every single-year omission. It was smallest without FY" +
              one.years_removed_at_minimum[0] +
              " (" +
              num(one.minimum_gap_bp, 2) +
              " bp). It also led in all " +
              num(four.tests, 0) +
              " ways of removing four years.",
          ]
        : [
            "A different answer for a typical year",
            "Holding Q3 had the lower median error. The mean ranking flipped in only " +
              num(five.tests - five.pace_wins, 0) +
              " of " +
              num(five.tests, 0) +
              " five-year omissions. The biggest reversal came from dropping FY2019–23. These overlapping tests reuse the same 15 years.",
          ];
    }
    const jumps = [...d.querySelectorAll("[data-jump]")];
    jumps.forEach(
      (b, i) =>
        (b.onclick = () => {
          const [slice, base] = guide.actions[i];
          update(slice, base);
        }),
    );
    function update(index, choice) {
      idx = index;
      cur = spec.views[idx];
      digits = cur.digits ?? spec.digits;
      rows = cur.rows;
      metric = cur.metric || spec.metric;
      unit = cur.unit ?? spec.unit;
      dom(d, "#rp-caption").textContent = metric;
      dom(d, ".rp-filings").innerHTML = (cur.filings || [])
        .map(
          ([name, url]) =>
            `<a href="${enc(url)}" target="_blank" rel="noopener noreferrer">${enc(name)} ↗</a>`,
        )
        .join(" ");

      ref = choice >= 0 && choice < rows.length ? choice : 0;
      select.value = String(idx);
      pick.innerHTML = options(rows.map((r) => r[0]));
      pick.value = String(ref);
      const [label, base] = rows[ref];
      const [headline, reading] = describePair();
      dom(d, ".rp-cue strong").textContent = headline;
      dom(d, ".rp-cue span").textContent = reading;
      jumps.forEach((b, i) => {
        const [slice, base] = guide.actions[i];
        b.setAttribute("aria-pressed", String(idx === slice && ref === base));
      });
      el("base").textContent = label;
      el("list").innerHTML = rows
        .map(
          ([name, v, hint], i) =>
            `<div class="rp-pair"><div><strong>${enc(name)}</strong><b>${i === ref ? "Reference" : enc(signed(v - base))}</b></div><span>${enc(hint)}</span></div>`,
        )
        .join("");
      dom(d, ".rp-key").textContent =
        cur.name +
        " · ◆ Reference" +
        (rows.some((r) => r[3]) ? " · Whiskers show 95% intervals" : "");
      dom(d, ".rp-reading").textContent = cur.note || spec.reading;
      note.textContent = "";
      draw();
      const u = new URL(location.href);
      u.searchParams.set(route, idx + "." + ref);
      history.replaceState(history.state, "", u);
      if (idx || ref) note.textContent = "Showing " + cur.name + " compared with " + label + ".";
    }
    function exportRows() {
      const csv = [
        [
          "Slice",
          "Measure",
          "Group",
          "Value",
          "Low 95%",
          "High 95%",
          "Reference",
          "Difference",
          "Difference unit",
          "Details",
          "Source",
        ],
        ...rows.map(([name, v, detail, ci]) => [
          cur.name,
          metric,
          name,
          v,
          ci?.[0],
          ci?.[1],
          rows[ref][0],
          +(v - rows[ref][1]).toFixed(9),
          unit === "%" ? "pp" : unit.trim(),
          detail,
          spec.sourceUrl,
        ]),
      ];
      return (
        csv
          .map((row) => row.map((v) => '"' + String(v ?? "").replaceAll('"', '""') + '"').join(","))
          .join("\r\n") + "\r\n"
      );
    }
    const prior = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    d.showModal();
    update(idx, ref);
    const observer = new ResizeObserver(draw);
    observer.observe(plot);
    select.onchange = () => update(Number(select.value), ref);
    pick.onchange = () => update(idx, Number(pick.value));
    el("reset").onclick = () => {
      update(0, 0);
      note.textContent = "Original comparison restored.";
    };
    el("close").onclick = () => d.close();
    d.onclose = () => {
      observer.disconnect();
      d.remove();
      document.body.style.overflow = prior;
      const u = new URL(location.href);
      u.searchParams.delete(route);
      history.replaceState(history.state, "", u);
      if (origin?.isConnected) origin.focus({ preventScroll: true });
    };
    el("share").onclick = async () => {
      const link = viewUrl(idx, ref).href;
      try {
        await navigator.clipboard.writeText(link);
        note.textContent = "Comparison link copied. Includes only this slice and reference.";
      } catch {
        note.textContent = "Copy this link · " + link;
      }
    };
    el("csv").onclick = () => {
      download("comparison.csv", "text/csv;charset=utf-8", exportRows());
      note.textContent = "Saved the comparison and its source.";
    };
    el("image").onclick = () => {
      download(
        "comparison.svg",
        "image/svg+xml;charset=utf-8",
        chart(rows, ref, 1160, true, cur.name),
      );
      note.textContent = "Saved the chart with labels and source.";
    };
  }

  return mount;
}
const emptyGuide = { groups: [], actions: [], label: "" };
function start() {
  const host = document.querySelector("#follow-up");
  if (!host || host.childElementCount) return;
  const latest = { ...nextTest, accent: spec.accent };
  host.style.setProperty("--rp", spec.accent);
  host.style.setProperty("--rp-bg", spec.tint);
  const group = document.createElement("div");
  group.className = "checks";
  group.setAttribute("role", "region");
  group.setAttribute("aria-label", "Explore the evidence");
  const tagline = document.createElement("span");
  tagline.className = "rp-tag";
  tagline.textContent = latest.tag;
  const claim = document.createElement("span");
  claim.className = "rp-topic";
  claim.textContent = latest.teaser;
  group.append(tagline, claim);
  const actions = document.createElement("div");
  actions.className = "check-actions";
  group.append(actions);
  host.append(group);
  function link(key, route, description, config) {
    const open = explorer(description, config, route);
    const button = document.createElement("button");
    button.type = "button";
    button.dataset[key] = "open";
    button.setAttribute("aria-haspopup", "dialog");
    button.textContent = description.action;
    button.title = description.title;
    button.onclick = () => open(button);
    actions.append(button);
    return () => {
      const m = new URL(location.href).searchParams.get(route)?.match(/^(\d{1,3})\.(\d{1,3})$/);
      if (!m || !description.views[Number(m[1])]?.rows[Number(m[2])]) return false;
      open(button, Number(m[1]), Number(m[2]));
      return true;
    };
  }
  const current = link("new", "test", latest, emptyGuide);
  const earlier = link("rp", "replica", spec, guide);
  function enter() {
    if (new URL(location.href).searchParams.has("study")) return;
    if (!current()) earlier();
  }
  if (document.readyState === "complete") enter();
  else window.addEventListener("load", enter, { once: true });
}
start();
