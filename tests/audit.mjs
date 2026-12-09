// Audit rapide des défauts classiques des sites générés par IA : accessibilité, SEO, mobile, poids. Usage : node audit.mjs
import puppeteer from "puppeteer-core";
const SITE = process.env.SITE || "http://127.0.0.1:8080/";
const b = await puppeteer.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: true });
const p = await b.newPage(); await p.setViewport({ width: 360, height: 740 });
let bytes = 0; p.on("response", async r => { try { bytes += (await r.buffer()).length; } catch {} });
await p.evaluateOnNewDocument(() => { localStorage.clear(); sessionStorage.clear(); });
await p.goto(SITE, { waitUntil: "networkidle0" });
const lum = c => { const [r, g, b] = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
const rep = async label => {
  const r = await p.evaluate(() => {
    const cv = document.createElement("canvas").getContext("2d", { willReadFrequently: true }); cv.canvas.width = cv.canvas.height = 1;
    const rgb = s => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = "#000"; cv.fillStyle = s; cv.fillRect(0, 0, 1, 1); const d = cv.getImageData(0, 0, 1, 1).data; return s === "rgba(0, 0, 0, 0)" || s === "transparent" ? [0, 0, 0, 0] : [d[0], d[1], d[2], d[3] / 255]; };   // le canvas convertit oklch() en rgb
    const bgOf = n => { for (; n; n = n.parentElement) { const c = rgb(getComputedStyle(n).backgroundColor); if (c[3] > .9) return c.slice(0, 3); } return [0, 0, 0]; };
    const out = { h1: document.querySelectorAll("h1").length, lang: document.documentElement.lang, noName: [], small: [], lowContrast: [], overflow: document.documentElement.scrollWidth > innerWidth, fonts: [] };
    document.querySelectorAll("button, a, input, summary").forEach(e => {
      if (e.offsetParent === null) return;
      const r = e.getBoundingClientRect(), name = (e.innerText || e.ariaLabel || e.getAttribute("aria-label") || e.placeholder || e.title || "").trim();
      if (!name) out.noName.push(e.outerHTML.slice(0, 60));
      if (r.height < 44 || r.width < 44) out.small.push(`${name.slice(0, 20)} ${Math.round(r.width)}x${Math.round(r.height)}`);
    });
    document.querySelectorAll("p, h1, h2, h3, span, label, button, summary, li, small").forEach(e => {
      if (!e.childNodes.length || ![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
      const cs = getComputedStyle(e), fg = rgb(cs.color), bg = bgOf(e);
      out.lowContrast.push([e.innerText.trim().slice(0, 24), fg.slice(0, 3), bg, parseFloat(cs.fontSize)]);
    });
    return out;
  });
  r.lowContrast = r.lowContrast.map(([t, f, g, s]) => { const [a, c] = [lum(f), lum(g)], k = (Math.max(a, c) + .05) / (Math.min(a, c) + .05); return [t, +k.toFixed(1), s]; }).filter(x => x[1] < 4.5);
  console.log(`\n## ${label}\nh1: ${r.h1} | lang: ${r.lang} | débordement horizontal: ${r.overflow}\nsans nom accessible: ${r.noName.length ? r.noName.join(" ; ") : "aucun"}\ncibles < 44px: ${r.small.length ? r.small.join(" ; ") : "aucune"}\ncontraste < 4.5: ${r.lowContrast.length ? r.lowContrast.map(x => `${x[0]} (${x[1]}, ${x[2]}px)`).join(" ; ") : "aucun"}`);
};
await rep("accueil (pseudo)");
await p.type("input.name", "Test"); await p.keyboard.press("Enter"); await p.waitForSelector(".house"); await rep("maisons");
for (const h of ["gryffondor", "moldu"]) { await p.click(`.house.h-${h}`); await p.waitForSelector(".fcard"); await rep("menu " + h); if (h === "gryffondor") { await p.evaluate(() => document.querySelector(".pill[title]").click()); await p.waitForSelector(".house"); } }
await p.click(".fcard"); await p.click(".btn--primary"); await p.waitForSelector(".opt"); await rep("question");
const meta = await p.evaluate(() => ({ title: document.title, desc: !!document.querySelector('meta[name=description]'), icon: !!document.querySelector('link[rel=icon]'), year: document.body.innerText.match(/20\d\d/g) }));
console.log("\nméta:", JSON.stringify(meta), "| poids total:", Math.round(bytes / 1024), "Ko");
await b.close();
