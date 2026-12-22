/*
 * taibu_ephem.cjs · v2.2.0
 * 本地高精星历小桥：给 fourfold_engine.py 提供一次性批量七政黄经/速度，
 * 以及 lunar-javascript 的农历月日（六曜用）。纯本地 stdio，不联网。
 *
 * 依赖：在本目录执行 npm install（astronomy-engine / lunar-javascript）
 *   - astronomy-engine 2.1.19 (VSOP87 + ELP2000, MIT)
 *   - lunar-javascript
 *
 * 用法：
 *   node taibu_ephem.cjs --jd 2451545.0 --y 2000 --m 1 --d 1 --hour 12 --minute 0
 * 输出：单行 JSON；失败时 {"ok":false,"error":"..."}，退出码 2。
 */
"use strict";

const path = require("path");
const fs = require("fs");
const { createRequire } = require("module");

function arg(name, def) {
  const i = process.argv.indexOf("--" + name);
  return i >= 0 && i + 1 < process.argv.length ? process.argv[i + 1] : def;
}
function num(name, def) {
  const v = arg(name, null);
  return v === null ? def : Number(v);
}

const jd = num("jd", NaN);
const y = num("y", NaN);
const m = num("m", NaN);
const d = num("d", NaN);
const hour = num("hour", 12);
const minute = num("minute", 0);

if (!Number.isFinite(jd)) {
  console.log(JSON.stringify({ ok: false, error: "missing --jd" }));
  process.exit(2);
}

// 依赖根：优先命令行 / 环境变量，其次本脚本目录与上级目录的 node_modules。
const candidates = [
  arg("node-modules", null),
  process.env.FOURFOLD_NODE_MODULES,
  process.env.TAIBU_NODE_MODULES,
  path.join(__dirname, "node_modules"),
  path.join(__dirname, "..", "node_modules"),
].filter(Boolean);

let depRoot = null;
for (const c of candidates) {
  if (fs.existsSync(path.join(c, "astronomy-engine")) &&
      fs.existsSync(path.join(c, "lunar-javascript"))) {
    depRoot = c;
    break;
  }
}
if (!depRoot) {
  console.log(JSON.stringify({
    ok: false,
    error: "astronomy-engine/lunar-javascript not found",
    candidates,
  }));
  process.exit(2);
}

const req = createRequire(path.join(depRoot, "__taibu_ephem_resolver.cjs"));
const A = req(path.join(depRoot, "astronomy-engine"));
const L = req(path.join(depRoot, "lunar-javascript"));

const BODIES = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"];

function timeAt(jdValue) {
  // JD(UT) -> JS Date(UTC) -> Astronomy.Time
  const ms = (jdValue - 2440587.5) * 86400000.0;
  return A.MakeTime(new Date(ms));
}

function tropicalLon(body, time) {
  // GeoVector 的 aberration=true；Ecliptic 给真黄道/真春分点黄经。
  const vec = A.GeoVector(A.Body[body], time, true);
  return A.Ecliptic(vec).elon;
}

function wrapDiff(a, b) {
  return ((a - b + 540.0) % 360.0) - 180.0;
}

const t0 = timeAt(jd);
const tMinus = timeAt(jd - 0.5);
const tPlus = timeAt(jd + 0.5);

const bodies = {};
for (const b of BODIES) {
  const lon = tropicalLon(b, t0);
  const lonMinus = tropicalLon(b, tMinus);
  const lonPlus = tropicalLon(b, tPlus);
  const speed = wrapDiff(lonPlus, lonMinus) / 1.0; // deg/day, central difference
  bodies[b] = {
    lon: Number(lon.toFixed(8)),
    speed_deg_per_day: Number(speed.toFixed(8)),
    retrograde: speed < 0,
    station: Math.abs(speed) < 0.01,
  };
}

// lunar-javascript 的 Solar.fromYmdHms 默认按传入的“当地钟点”解释，不依赖 Node 时区。
let lunar = null;
try {
  if (Number.isFinite(y) && Number.isFinite(m) && Number.isFinite(d)) {
    const solar = L.Solar.fromYmdHms(y, m, d, Math.trunc(hour), Math.trunc(minute), 0);
    const lu = solar.getLunar();
    const lm = lu.getMonth(); // 闰月为负
    const ld = lu.getDay();
    lunar = {
      year: lu.getYear(),
      month: lm,
      month_abs: Math.abs(lm),
      day: ld,
      leap: lm < 0,
      month_cn: lu.getMonthInChinese(),
      day_cn: lu.getDayInChinese(),
      year_ganzhi: lu.getYearInGanZhi(),
      month_ganzhi: lu.getMonthInGanZhi(),
      day_ganzhi: lu.getDayInGanZhi(),
      rokuyo: ["先勝", "友引", "先負", "仏滅", "大安", "赤口"][(Math.abs(lm) + ld - 2) % 6],
    };
  }
} catch (e) {
  lunar = { error: String(e && e.message ? e.message : e) };
}

console.log(JSON.stringify({
  ok: true,
  engine: "astronomy-engine " + (() => {
    try { return req(path.join(depRoot, "astronomy-engine", "package.json")).version; }
    catch (_) { return "unknown"; }
  })(),
  dep_root: depRoot,
  jd,
  bodies,
  lunar,
}, null, 0));
