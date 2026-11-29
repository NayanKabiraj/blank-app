// Read-only probe of a public web page (owner request 29 Nov 2026): loads the page in headless Chromium, saves screenshots, the visible text,
// the links (terms / pricing / privacy / api / docs / login) and any sign-in or CAPTCHA signals. It signs in to nothing, clicks nothing that submits,
// types nothing, and spends nothing. Usage: node probe.mjs <url> <outdir>
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";

const url = process.argv[2];
const out = process.argv[3] || "probe-out";
fs.mkdirSync(out, { recursive: true });
const report = { url, started: new Date().toISOString(), requests: [], notes: [] };

const browser = await chromium.launch({ args: ["--no-sandbox"] });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
const page = await ctx.newPage();
page.on("response", (r) => { if (report.requests.length < 400) report.requests.push({ status: r.status(), url: r.url().slice(0, 200) }); });

try {
  const resp = await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.waitForLoadState("networkidle", { timeout: 30000 }).catch(() => report.notes.push("networkidle timeout (page keeps loading)"));
  report.status = resp ? resp.status() : null;
  report.finalUrl = page.url();
  report.title = await page.title();
  await page.screenshot({ path: path.join(out, "top.png") });
  await page.screenshot({ path: path.join(out, "full.png"), fullPage: true });
  const text = await page.evaluate(() => document.body.innerText);
  fs.writeFileSync(path.join(out, "page.txt"), text);
  report.textChars = text.length;
  report.links = await page.evaluate(() => [...document.querySelectorAll("a[href]")].map((a) => ({ text: a.innerText.trim().slice(0, 80), href: a.href })).slice(0, 300));
  const keep = /term|privacy|pric|plan|login|log in|sign|api|doc|develop|policy|refund|faq|contact|affiliate|commercial|license|youtube|publish|share/i;
  report.keyLinks = report.links.filter((l) => keep.test(l.text) || keep.test(l.href));
  report.signals = {
    hasPasswordField: await page.locator("input[type=password]").count(),
    hasEmailField: await page.locator("input[type=email]").count(),
    googleSignIn: /google/i.test(text) && /sign|log ?in|continue/i.test(text),
    captcha: (await page.locator("iframe[src*=recaptcha], iframe[src*=hcaptcha], iframe[src*=turnstile], .g-recaptcha, .cf-turnstile").count()) > 0,
    cookieBanner: /cookie/i.test(text),
    mentionsApi: /\bapi\b/i.test(text),
    mentionsYoutube: /youtube/i.test(text),
    mentionsCommercialUse: /commercial/i.test(text),
  };
  // follow the legal/pricing links read-only so the terms can be read in the run
  const pages = {};
  for (const l of report.keyLinks.filter((x) => /term|privacy|pric|plan|policy|refund|faq|api|doc/i.test(x.text + x.href)).slice(0, 8)) {
    if (!l.href.startsWith("http") || pages[l.href]) continue;
    try {
      const p2 = await ctx.newPage();
      await p2.goto(l.href, { waitUntil: "domcontentloaded", timeout: 45000 });
      await p2.waitForLoadState("networkidle", { timeout: 15000 }).catch(() => {});
      const name = l.href.replace(/[^a-z0-9]+/gi, "_").slice(0, 60);
      fs.writeFileSync(path.join(out, `sub_${name}.txt`), await p2.evaluate(() => document.body.innerText));
      await p2.screenshot({ path: path.join(out, `sub_${name}.png`) });
      pages[l.href] = { status: "ok", title: await p2.title(), file: `sub_${name}.txt` };
      await p2.close();
    } catch (e) { pages[l.href] = { status: "error", error: String(e).slice(0, 160) }; }
  }
  report.subpages = pages;
} catch (e) {
  report.error = String(e).slice(0, 400);
  await page.screenshot({ path: path.join(out, "error.png") }).catch(() => {});
}
// print the sentences of every saved sub page that matter for automation / commercial use / money, so they can be read in the run log
const rx = /automat|\bbot\b|scrap|crawl|\bapi\b|script|commercial|youtube|monetiz|publish|licen|ownership|you own|credit|refund|subscription|price|pricing|\$|per month|per year|cancel|ai-generated|prohibit|not allowed|may not|must not|terminate|account sharing|multiple accounts/i;
for (const f of fs.readdirSync(out).filter((n) => n.startsWith("sub_") && n.endsWith(".txt"))) {
  const lines = fs.readFileSync(path.join(out, f), "utf8").split(/\n+/).map((l) => l.trim()).filter((l) => l.length > 25 && rx.test(l));
  console.log(`\n=== ${f} (${lines.length} relevant lines) ===`);
  for (const l of lines.slice(0, 60)) console.log("- " + l.slice(0, 420));
}
report.finished = new Date().toISOString();
fs.writeFileSync(path.join(out, "report.json"), JSON.stringify(report, null, 2));
await browser.close();
console.log(JSON.stringify({ status: report.status, finalUrl: report.finalUrl, title: report.title, error: report.error, signals: report.signals, keyLinks: (report.keyLinks || []).slice(0, 40), subpages: report.subpages }, null, 2));
