/* Kör: node --test (Node 18 eller senare, inga beroenden) */
const test = require("node:test");
const assert = require("node:assert");
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const ROT = path.join(__dirname, "..");
const { KOMMUNER, hamtaOversikt, ligaRader } = require("../src/kommuner.js");
const { kommuner } = JSON.parse(fs.readFileSync(path.join(ROT, "data/oversikt.json"), "utf8"));

test("oversikten hamtas med ett enda anrop, inte ett per kommun", async () => {
  const anrop = [];
  global.fetch = async (url) => { anrop.push(url); return { ok: true, json: async () => ({ kommuner }) }; };
  assert.deepStrictEqual(await hamtaOversikt(), kommuner);
  assert.deepStrictEqual(anrop, ["data/oversikt.json"]);
});

test("utan natet eller filen blir oversikten tom i stallet for att sidan kraschar", async () => {
  global.fetch = async () => { throw new Error("nere"); };
  assert.deepStrictEqual(await hamtaOversikt(), {});
  global.fetch = async () => ({ ok: false });
  assert.deepStrictEqual(await hamtaOversikt(), {});
});

test("oversikt.json stammer med datafilerna", () => {
  execFileSync("python3", ["scripts/oversikt.py", "--kontroll"], { cwd: ROT });
  for (const k of KOMMUNER) {
    assert.strictEqual(k.id in kommuner, fs.existsSync(path.join(ROT, "data", k.id + ".json")), k.id);
  }
});

test("ligan har flest akuta fel forst, sedan flest fel, och tal en kommun utan sidor", () => {
  const rader = ligaRader({ sjobo: { fel: 5, akuta: 2, sidor: 2 }, eslov: { fel: 9, akuta: 0, sidor: 3 },
    bjuv: { fel: 0, akuta: 0, sidor: 0 }, lund: { fel: 7, akuta: 2, sidor: 7 } });
  assert.deepStrictEqual(rader.map((r) => [r.k.id, r.snitt]), [["lund", 1], ["sjobo", 2.5], ["eslov", 3], ["bjuv", 0]]);
});
