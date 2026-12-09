import fs from "fs";
const rowsDB = [];   // le « Sheet »
const sheetMock = { getLastRow: () => rowsDB.length, getRange: (r, c, nr, nc) => ({ getValues: () => rowsDB.slice(r - 1, r - 1 + nr).map(x => x.slice(c - 1, c - 1 + nc)), setValues: v => { v[0].forEach((x, k) => rowsDB[r - 1][c - 1 + k] = x); } }), appendRow: r => rowsDB.push(r) };
globalThis.SpreadsheetApp = { getActiveSpreadsheet: () => ({ getSheets: () => [sheetMock] }) };
globalThis.LockService = { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) };
globalThis.ContentService = { createTextOutput: s => ({ s, setMimeType() { return JSON.parse(s); } }), MimeType: { JSON: 1 } };
eval(fs.readFileSync("" + new URL("../sheets.gs", import.meta.url).pathname + "", "utf8") + ";globalThis.G={doPost,doGet,week}");
const post = o => G.doPost({ postData: { contents: JSON.stringify(o) } });
const ok = (c, m) => { if (!c) { console.error("ÉCHEC", m); process.exit(1); } };
rowsDB.push(["w2020-01-06", "old", "Ancien", "moldu", 999]);   // une vieille semaine ne doit pas compter
ok(post({ pid: "a", name: "Ana", house: "moldu", points: 10 }).ok, "ajout");
post({ pid: "a", name: "Ana", house: "moldu", points: 20 }); post({ pid: "b", name: "Bob", house: "serdaigle", points: 20 });
ok(rowsDB.length === 3, "cumul sur la même ligne, pas une ligne par réponse (" + rowsDB.length + ")");
const g = G.doGet(); ok(g.top[0].name === "Ana" && g.top[0].points === 30, "top"); ok(g.houses.find(h => h.house === "moldu").points === 30, "maison moldu sans l'ancienne semaine");
ok(g.houses.length === 5, "5 maisons");
ok(!post({ pid: "c", name: "=IMPORTDATA(1)", house: "moldu", points: 5 }).ok, "formule refusée");
ok(!post({ pid: "c", name: "fuck", house: "moldu", points: 5 }).ok, "gros mot refusé");
ok(post({ pid: "a", name: "Ana", house: "moldu", points: 9999 }).ok && rowsDB[1][4] === 80, "plafond par appel 50");
for (let k = 0; k < 70; k++) post({ pid: "a", name: "Ana", house: "moldu", points: 50 });
ok(rowsDB[1][4] <= 3000, "plafond hebdo " + rowsDB[1][4]);
console.log("sheets.gs ok :", rowsDB.length, "lignes, total Ana =", rowsDB[1][4]);
