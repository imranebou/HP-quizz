// Google Sheets > Extensions > Apps Script : collez ce code, puis Deploy > New deployment > Web app
// (Execute as: Me, Who has access: Anyone). Le classement repart de zéro chaque lundi (UTC) : chaque ligne porte sa semaine.
// Colonnes : semaine, id joueur, pseudo, maison, points. Après avoir modifié ce code : Deploy > Manage deployments > New version.
const HOUSES = ["gryffondor", "serpentard", "poufsouffle", "serdaigle", "moldu"];
const MAX_PER_CALL = 50, MAX_PER_WEEK = 3000;   // un joueur très actif reste bien en dessous ; au-delà, c'est un script
const BAD = /(^|[^a-z])(pute|fdp|ntm|tg)([^a-z]|$)|connard|salop|encul|merde|fuck|shit|bitch|nigg|nazi|hitler/i;   // même liste que le site
const sheet = () => SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
function week() {   // « w » devant : sans lui, Sheets transforme « 2026-12-07 » en date et les comparaisons échouent
  const d = new Date(); d.setUTCDate(d.getUTCDate() - ((d.getUTCDay() + 6) % 7));
  return "w" + d.toISOString().slice(0, 10);
}
const out = o => ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);

// Les lignes de la semaine en cours sont les dernières du Sheet : on lit par blocs depuis le bas et on s'arrête à la semaine d'avant.
function thisWeek() {
  const s = sheet(), w = week(), rows = [];
  for (let end = s.getLastRow(); end > 0; end -= 500) {
    const start = Math.max(1, end - 499), block = s.getRange(start, 1, end - start + 1, 5).getValues();
    for (let i = block.length - 1; i >= 0; i--) {
      if (block[i][0] !== w) return rows;
      rows.push({ row: start + i, pid: block[i][1], name: block[i][2], house: block[i][3], points: block[i][4] });
    }
  }
  return rows;
}

function doPost(e) {
  let b; try { b = JSON.parse(e.postData.contents); } catch (err) { return out({ ok: false }); }
  const pid = String(b.pid || ""), name = String(b.name || "").trim().replace(/\s+/g, " ").slice(0, 20);
  const n = Math.min(Math.max(Math.floor(+b.points) || 0, 0), MAX_PER_CALL);
  if (!pid || !name || /^[=+\-@]/.test(name) || BAD.test(name) || !HOUSES.includes(b.house) || !n) return out({ ok: false });
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const rows = thisWeek(), mine = rows.filter(r => r.pid === pid);
    if (mine.reduce((a, r) => a + r.points, 0) + n > MAX_PER_WEEK) return out({ ok: false });
    const same = mine.find(r => r.house === b.house);
    if (same) sheet().getRange(same.row, 3, 1, 3).setValues([[name, b.house, same.points + n]]);
    else sheet().appendRow([week(), pid, name, b.house, n]);
  } finally { lock.releaseLock(); }
  return out({ ok: true });
}

function doGet() {
  const rows = thisWeek();
  const houses = HOUSES.map(h => ({ house: h, points: rows.filter(r => r.house === h).reduce((a, r) => a + r.points, 0) })).sort((a, b) => b.points - a.points);
  const top = rows.sort((a, b) => b.points - a.points).slice(0, 10).map(r => ({ name: r.name, house: r.house, points: r.points }));
  return out({ houses, top });
}
