// Captures d'écran mobile et bureau des écrans clés, pour les regarder. Usage : node shots.mjs <dossier>
import puppeteer from "puppeteer-core";
const out = process.argv[2], SITE = "http://127.0.0.1:8080/";
const b = await puppeteer.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: true });
for (const [tag, w, h] of [["m", 390, 844], ["d", 1280, 800]]) {
  const p = await b.newPage(); await p.setViewport({ width: w, height: h });
  await p.evaluateOnNewDocument(() => { localStorage.clear(); sessionStorage.clear(); localStorage.lang = "fr"; });
  await p.goto(SITE); await p.waitForSelector("input.name"); await p.screenshot({ path: `${out}/${tag}1-name.png` });
  await p.type("input.name", "Hermine"); await p.keyboard.press("Enter");
  await p.waitForSelector(".house"); await p.screenshot({ path: `${out}/${tag}2-houses.png` });
  await p.click(".house.h-serdaigle"); await p.waitForSelector(".fcard"); await p.screenshot({ path: `${out}/${tag}3-menu.png` });
  await p.click(".fcard"); await p.click(".btn--primary"); await p.waitForSelector(".opt");
  await p.keyboard.press("1"); await new Promise(r => setTimeout(r, 600)); await p.screenshot({ path: `${out}/${tag}4-question.png` });
  await p.close();
}
await b.close();
