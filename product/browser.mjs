import checkStudy, { coldStart } from "./validation/browser.mjs";
import { chromium } from "playwright";
import fs from "node:fs";
import crypto from "node:crypto";
import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";

process.chdir(fileURLToPath(new URL(".", import.meta.url)));
fs.mkdirSync(".artifacts", { recursive: true });
const root = fileURLToPath(new URL("../web/", import.meta.url));
const site = {
  slug: "finreplay-evidence",
  live: "https://finreplay-evidence.limingrui2.chatgpt.site",
  code: "https://github.com/limingrui679-design/finreplay-os/tree/main/web",
  guide: "https://github.com/limingrui679-design/finreplay-os/tree/main/product",
};
const base = (process.env.PRODUCT_URL || "http://127.0.0.1:4801").replace(/\/$/, "");
const live = base === site.live;
const read = (f) => JSON.parse(fs.readFileSync(root + "app/" + f + ".json", "utf8"));
const sha = (b) => crypto.createHash("sha256").update(b).digest("hex");
const result = { site: site.slug, origin: base, viewports: {}, files: {}, errors: [] };
const errors = result.errors;
const viewports = [320, 390, 768, 1024, 1440];
const render = (p) =>
  p.evaluate(
    () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))),
  );
const seen = async (p, w, where) => {
  const width = await p.evaluate(() =>
    Math.max(document.documentElement.scrollWidth, document.body.scrollWidth),
  );
  assert(width <= w + 1, where + " overflow " + w + " -> " + width);
};

async function files(p) {
  const manifest = JSON.parse(fs.readFileSync(root + "public/studies/release.json", "utf8"));
  const names = Object.keys(manifest.assets).map((x) => x.slice("public".length));
  names.unshift("/studies/release.json");
  for (let k = 0; k < names.length; k += 4)
    await Promise.all(
      names.slice(k, k + 4).map(async (name) => {
        const r = await p.request.get(base + name, { timeout: 45000, maxRetries: 2 });
        assert.equal(r.status(), 200, name);
        const digest = sha(await r.body());
        assert.equal(digest, sha(fs.readFileSync(root + "public" + name)), name);
        result.files[name] = digest;
        await r.dispose();
      }),
    );
}
async function fin(p, w, m) {
  const studies = read("share-study");
  for (const row of studies) {
    await p.getByLabel("Test another year").selectOption(row.year);
    await render(p);
    const expected = [studies, studies.filter((x) => x.year !== row.year)].flatMap((list) =>
      [2, 3].map((col) => (list.reduce((s, x) => s + x.errors[col], 0) / list.length).toFixed(3)),
    );
    assert.deepEqual(await p.locator("[data-mae]").allTextContents(), expected);
  }
  m.omissions = studies.length;
  const data = read("share-study"),
    val = (k) => p.locator("[data-stat=" + k + "]").textContent();
  const fmt = (x) =>
    x.toLocaleString("en-US", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
  for (let j = 0; j < data.length; j++) {
    const r = data[j];
    if (j === 0 || j === 4) await p.locator('[data-year="' + r.year + '"]').click();
    else await p.getByLabel("Fiscal year", { exact: true }).selectOption(String(j));
    await render(p);
    assert.equal(await val("pace"), fmt(r.errors[2]) + "m");
    assert.equal(await val("season"), fmt(r.errors[3]) + "m");
    assert.equal(await val("actual"), fmt(r.actual) + " m");
    const cells = p.locator(".fr-table > div").filter({ has: p.locator("b") });
    assert.equal(await cells.count(), 4);
    for (let k = 0; k < 4; k++) {
      assert.deepEqual(await cells.nth(k).locator("span").allTextContents(), [
        fmt(r.estimate[k]),
        fmt(r.errors[k]),
      ]);
      assert.equal(
        await cells.nth(k).evaluate((e) => e.classList.contains("fr-best")),
        r.errors[k] === Math.min(...r.errors),
      );
    }
    assert.deepEqual(await p.locator(".fr-timeline a").evaluateAll((a) => a.map((c) => c.href)), [
      r.annual.url,
      r.q.url,
      r.closed.url,
    ]);
  }
  m.fiscalYears = data.length;
  m.filings = data.length * 3;
  await p.locator(".fr-expand").click();
  const cases = p.locator(".scenario:visible");
  assert.equal(await cases.count(), 30);
  const links = await cases.evaluateAll((xs) => xs.map((x) => x.href));
  assert.equal(new Set(links).size, 30);
  await p.locator(".search-label input").fill("SVB");
  await render(p);
  const n = await cases.count();
  assert(n > 0 && n < 30, "SVB " + n);
  m.cases = 30;
  m.search = n;
  await seen(p, w, "filtered");
  if (w === 1440) {
    const paths = [...links, base + "/docs", base + "/capabilities"];
    for (let k = 0; k < paths.length; k += 4)
      await Promise.all(
        paths.slice(k, k + 4).map(async (url) => {
          const r = await p.request.get(url);
          assert.equal(r.status(), 200, url);
          const text = await r.text();
          assert(/<h1[ >]/.test(text) && !/<title>404:/.test(text), url);
        }),
      );
    m.routes = paths.length;
  }
  await cases.first().click();
  await p.waitForURL("**/replays/*");
  await p.locator("h1:visible").first().waitFor();
  await seen(p, w, "replay");
}
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    // Isolate network traffic for each public viewport. Keep build checks parallel.
    const visit = async (w) => {
      const p = await browser.newPage({
        viewport: { width: w, height: w < 500 ? 860 : 960 },
        acceptDownloads: true,
      });
      p.setDefaultTimeout(30000);
      p.on("pageerror", (e) => errors.push([w, "exception", e.message.slice(0, 130)]));
      p.on("response", (r) => {
        if (r.url().startsWith(base) && r.status() >= 400)
          errors.push([w, r.status(), r.url().slice(0, 140)]);
      });
      try {
        const nav = await p.goto(base + "/", { waitUntil: "networkidle", timeout: 40000 });
        assert.equal(nav.status(), 200);
        await p.locator("h1:visible").first().waitFor();
        const m = (result.viewports[w] = {
          heading: await p.locator("h1:visible").first().innerText(),
        });
        await seen(p, w, "home");
        for (const name of ["Filter scenarios by family"]) {
          assert.equal(await p.getByRole("group", { name, exact: true }).count(), 1);
        }
        const source = p.locator('[data-repo="code"]');
        assert(await source.isVisible(), "Source link is hidden");
        for (const [id, url] of Object.entries({
          code: site.code,
          guide: site.guide,
          manifest: "/studies/release.json",
        })) {
          assert.equal(await p.locator('[data-repo="' + id + '"]').getAttribute("href"), url);
        }
        m.links = 3;
        if (w === 390 || w === 1440) {
          await p.evaluate(() => document.fonts.ready);
          await render(p);
          await p.screenshot({
            path: ".artifacts/" + (live ? "live" : "local") + "-" + w + ".png",
            animations: "disabled",
          });
        }
        if (w === 1024) await files(p);
        if (w === 390 || w === 1440) {
          m.validation = await checkStudy(p, true);
          await p.evaluate(() => window.scrollTo(0, 0));
        }
        if (w === 390 || w === 1440) await fin(p, w, m);
      } catch (e) {
        errors.push([w, e.stack.slice(0, 670)]);
      } finally {
        await p.close();
      }
    };
    if (live) {
      for (const w of viewports) await visit(w);
    } else {
      await Promise.all(viewports.map(visit));
    }
    if (!live) result.coldStart = await coldStart(browser, base);
  } finally {
    await browser.close();
  }
  result.verified = !errors.length;
  fs.writeFileSync(
    ".artifacts/" + (live ? "live" : "local") + ".json",
    JSON.stringify(result, null, 2),
  );
  console.log(
    site.slug,
    result.verified,
    Object.keys(result.files).length,
    "hashes",
    Object.keys(result.viewports),
    JSON.stringify(errors).slice(0, 1500),
  );
  process.exitCode = errors.length ? 1 : 0;
})();
