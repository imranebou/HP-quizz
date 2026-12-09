import puppeteer from "puppeteer-core";
const out = process.argv[2];
const b = await puppeteer.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: true });
for (const [tag, house] of [["serp", "serpentard"], ["moldu", "moldu"]]) {
  const p = await b.newPage(); await p.setViewport({ width: 1280, height: 800 });
  await p.evaluateOnNewDocument(() => { localStorage.clear(); sessionStorage.clear(); localStorage.lang = "fr"; });
  await p.goto("http://127.0.0.1:8080/"); await p.waitForSelector("input.name"); await p.type("input.name", "Hermine"); await p.keyboard.press("Enter");
  await p.waitForSelector(".house"); await p.click(`.house.h-${house}`); await p.waitForSelector(".fcard"); await p.screenshot({ path: `${out}/${tag}-menu.png` });
  await p.click(".fcard"); await p.click(".btn--primary");
  for (let n = 0; n < 10; n++) { await p.waitForSelector(".opt:not([disabled])"); await p.keyboard.press(String(await p.evaluate(() => qs[i].answer + 1))); await p.waitForSelector(".card .btn--primary:not([hidden])"); if (n === 4) await p.screenshot({ path: `${out}/${tag}-question.png` }); await p.evaluate(() => document.querySelector(".card .btn--primary").click()); }
  await new Promise(r => setTimeout(r, 1500)); await p.screenshot({ path: `${out}/${tag}-fin.png` }); await p.close();
}
await b.close();
