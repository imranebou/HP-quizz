// Google Sheets > Extensions > Apps Script : collez ce code, puis Deploy > New deployment > Web app
// (Execute as: Me, Who has access: Anyone). Le classement repart de zéro chaque lundi (UTC) : chaque ligne porte sa semaine.
const HOUSES = ["gryffondor", "serpentard", "poufsouffle", "serdaigle", "moldu"];
const sheet = () => SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
function week() {
  const d = new Date(); d.setUTCDate(d.getUTCDate() - ((d.getUTCDay() + 6) % 7));
  return d.toISOString().slice(0, 10);   // le lundi de la semaine en cours
}
const out = o => ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);

function doPost(e) {
  const { pid, name, house, points } = JSON.parse(e.postData.contents);
  const n = Math.min(Math.max(Math.floor(+points) || 0, 0), 50), nm = String(name || "").trim().slice(0, 20);
  if (!pid || !nm || !HOUSES.includes(house) || !n) return out({ ok: false });
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const s = sheet(), w = week(), rows = s.getDataRange().getValues();
    for (let i = 0; i < rows.length; i++) {
      if (rows[i][0] === w && rows[i][1] === String(pid) && rows[i][3] === house) {
        s.getRange(i + 1, 3, 1, 3).setValues([[nm, house, rows[i][4] + n]]); return out({ ok: true });
      }
    }
    s.getRange("A:D").setNumberFormat("@");   // texte brut : sinon Sheets convertit la semaine en Date et la comparaison échoue
    s.appendRow([w, String(pid), nm, house, n]);
  } finally { lock.releaseLock(); }
  return out({ ok: true });
}

function doGet() {
  const w = week(), rows = sheet().getDataRange().getValues().filter(r => r[0] === w);
  const houses = HOUSES.map(h => ({ house: h, points: rows.filter(r => r[3] === h).reduce((a, r) => a + r[4], 0) })).sort((a, b) => b.points - a.points);
  const top = rows.map(r => ({ name: r[2], house: r[3], points: r[4] })).sort((a, b) => b.points - a.points).slice(0, 10);
  return out({ houses, top });
}
