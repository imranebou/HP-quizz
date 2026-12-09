// Joue un quiz complet dans Chrome sans interface : pseudo, maison, film, 10 questions (bonnes et mauvaises réponses), écran de fin.
// Usage : npm test  (le site doit tourner sur SITE, 127.0.0.1:8080 par défaut ; CHROME pour un autre chemin)
import puppeteer from "puppeteer-core";
const SITE = process.env.SITE || "http://127.0.0.1:8080/";
const CHROME = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const errors = [], browser = await puppeteer.launch({ executablePath: CHROME, headless: true });
const fail = m => { console.error("ÉCHEC :", m, errors.length ? "\nErreurs page :\n" + errors.join("\n") : ""); process.exit(1); };
try {
  for (const [lang, blocked] of [["fr", false], ["en", false], ["fr", true]]) {   // le dernier cas : stockage du navigateur bloqué
    const page = await browser.newPage(); await page.setViewport({ width: 390, height: 800 });
    page.on("pageerror", e => errors.push(e.message)); page.on("console", m => m.type() === "error" && errors.push(m.text()));
    await page.evaluateOnNewDocument((l, off) => {
      if (off) for (const k of ["localStorage", "sessionStorage"]) Object.defineProperty(window, k, { get() { throw new DOMException("blocked", "SecurityError"); } });
      else { localStorage.clear(); sessionStorage.clear(); localStorage.lang = l; }
    }, lang, blocked);
    await page.goto(SITE); 
    await page.waitForSelector("input.name"); await page.type("input.name", "Testeur"); await page.keyboard.press("Enter");
    await page.waitForSelector(".house"); await page.click(".house.h-gryffondor");
    await page.waitForSelector(".fcard"); await page.click(".fcard");
    await page.click(".btn--primary");
    for (let n = 0; n < 10; n++) {
      await page.waitForSelector(".opt:not([disabled])");
      const right = n % 2 === 0;   // une fois sur deux, la bonne réponse
      const k = await page.evaluate(r => r ? qs[i].answer : (qs[i].answer + 1) % 4, right);
      if (right) await page.keyboard.press(String(k + 1)); else await page.evaluate(k => document.querySelectorAll(".opt")[k].click(), k);   // bonnes réponses au clavier
      await page.waitForFunction(() => !document.querySelector(".btn--primary[hidden]") || document.querySelector(".end, .score"), { timeout: 3000 })
        .catch(() => fail(`question ${n + 1} (${lang}) : le bouton Suivant n'apparaît pas`));
      await page.evaluate(() => document.querySelector(".card .btn--primary").click());
    }
    const txt = await page.evaluate(() => document.body.innerText);
    if (!/\d+ ?\/ ?10|points/.test(txt)) fail(`écran de fin absent (${lang})`);
    if (!/record|personal best/i.test(txt)) fail(`le record n'apparaît pas à la fin (${lang})`);
    console.log(`ok ${lang}${blocked ? " (stockage bloqué)" : ""} : 10 questions, fin de partie atteinte`);
    await page.close();
  }
  if (errors.length) fail("erreurs JavaScript dans la console");
} finally { await browser.close(); }
