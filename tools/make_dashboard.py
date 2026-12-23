#!/usr/bin/env python3
"""Render docs/index.html from data/silverfox_campaign.json (single self-contained page).

Usage:
    python tools/make_dashboard.py
    python tools/make_dashboard.py --check
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(ROOT, "data", "silverfox_campaign.json")
OUT_FILE = os.path.join(ROOT, "docs", "index.html")

TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SilverFox / ValleyRAT — campaign dataset</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font: 14px/1.5 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
         background: #0f1117; color: #d7dce6; }
  header { padding: 28px 32px 20px; border-bottom: 1px solid #232833;
           background: linear-gradient(180deg, #151a24, #0f1117); }
  h1 { margin: 0 0 6px; font-size: 22px; font-weight: 650; letter-spacing: .2px; }
  .sub { color: #8b94a7; font-size: 13px; }
  .stats { display: flex; gap: 12px; margin-top: 16px; flex-wrap: wrap; }
  .stat { background: #171c27; border: 1px solid #252c3a; border-radius: 10px;
          padding: 10px 14px; min-width: 110px; }
  .stat b { display: block; font-size: 20px; color: #e8edf7; }
  .stat span { color: #8b94a7; font-size: 12px; }
  main { padding: 24px 32px 60px; max-width: 1200px; }
  h2 { font-size: 15px; margin: 30px 0 10px; color: #aeb8cc; text-transform: uppercase;
       letter-spacing: .8px; }
  .tools { display: flex; gap: 10px; margin-bottom: 10px; flex-wrap: wrap; align-items: center; }
  input[type=search] { flex: 1 1 260px; padding: 8px 10px; border-radius: 8px;
        border: 1px solid #2a3242; background: #121722; color: #d7dce6; }
  select { padding: 8px 10px; border-radius: 8px; border: 1px solid #2a3242;
           background: #121722; color: #d7dce6; }
  .count { color: #8b94a7; font-size: 12px; }
  table { border-collapse: collapse; width: 100%; font-size: 13px; }
  th, td { text-align: left; padding: 7px 9px; border-bottom: 1px solid #1e2430;
           vertical-align: top; }
  th { color: #8b94a7; font-weight: 500; position: sticky; top: 0; background: #0f1117; }
  td.mono { font-family: ui-monospace, Consolas, monospace; word-break: break-all; }
  .type { display: inline-block; padding: 1px 7px; border-radius: 999px; font-size: 11px;
          background: #1c2433; color: #9fb4d8; white-space: nowrap; }
  .ttp-tactic { margin: 18px 0 6px; color: #e0b26a; font-size: 13px; font-weight: 600; }
  .tech { display: flex; gap: 10px; padding: 6px 0; border-bottom: 1px solid #1b212c; }
  .tid { font-family: ui-monospace, Consolas, monospace; color: #7fd1b0; min-width: 86px; }
  .tech small { color: #8590a6; display: block; }
  .chain { list-style: none; padding: 0; margin: 0; }
  .chain li { border-left: 2px solid #2a3648; padding: 4px 0 14px 16px; margin-left: 4px; }
  .chain .stg { color: #e0b26a; font-size: 11px; letter-spacing: .6px; text-transform: uppercase; }
  .chain .nm { color: #e8edf7; }
  .chain .dt { color: #8b94a7; font-size: 12.5px; }
  .chain code { color: #6fb3e0; font-size: 11.5px; word-break: break-all; }
  footer { color: #6c7689; font-size: 12px; margin-top: 40px; line-height: 1.7; }
  a { color: #6fb3e0; }
</style>
</head>
<body>
<header>
  <h1 id="title"></h1>
  <div class="sub" id="sub"></div>
  <div class="stats" id="stats"></div>
</header>
<main>
  <h2>IOCs</h2>
  <div class="tools">
    <input id="q" type="search" placeholder="search value / name / note…">
    <select id="t"><option value="">all types</option></select>
    <span class="count" id="cnt"></span>
  </div>
  <table>
    <thead><tr><th style="width:110px">type</th><th>value</th><th>name / note</th></tr></thead>
    <tbody id="iocs"></tbody>
  </table>

  <h2>ATT&amp;CK TTPs</h2>
  <div id="ttps"></div>

  <h2>Delivery chain</h2>
  <ul class="chain" id="chain"></ul>

  <h2>Encoding constants</h2>
  <table><tbody id="enc"></tbody></table>

  <footer id="foot"></footer>
</main>
<script>
const DATA = __DATA__;
const esc = s => String(s == null ? '' : s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
document.getElementById('title').textContent = DATA.family + ' — campaign dataset';
document.getElementById('sub').textContent =
  'schema ' + DATA.schema_version + ' · generated ' + DATA.generated +
  ' · sources: ' + DATA.sources.length + ' analysis documents';

const stats = [
  ['IOCs', DATA.iocs.length],
  ['TTPs', DATA.ttps.length],
  ['chain stages', DATA.chain.length],
  ['encoding constants', DATA.encoding_constants.length],
];
document.getElementById('stats').innerHTML = stats.map(
  ([k, v]) => `<div class="stat"><b>${esc(v)}</b><span>${esc(k)}</span></div>`).join('');

const types = [...new Set(DATA.iocs.map(i => i.type))].sort();
const sel = document.getElementById('t');
types.forEach(x => { const o = document.createElement('option'); o.value = o.textContent = x; sel.appendChild(o); });

const rows = DATA.iocs;
const tbody = document.getElementById('iocs');
const cnt = document.getElementById('cnt');
function render() {
  const q = document.getElementById('q').value.trim().toLowerCase();
  const ty = sel.value;
  const hit = rows.filter(i => (!ty || i.type === ty) &&
    (!q || (i.value + ' ' + (i.name || '') + ' ' + (i.note || '')).toLowerCase().includes(q)));
  cnt.textContent = hit.length + ' / ' + rows.length;
  tbody.innerHTML = hit.map(i => `<tr>
      <td><span class="type">${esc(i.type)}</span></td>
      <td class="mono">${esc(i.value)}</td>
      <td>${esc(i.name || '')}${i.name ? ' — ' : ''}${esc(i.note || '')}${i.size ? ' · ' + esc(i.size) + ' B' : ''}</td>
    </tr>`).join('');
}
document.getElementById('q').addEventListener('input', render);
sel.addEventListener('change', render);
render();

const byTactic = {};
DATA.ttps.forEach(t => { (byTactic[t.tactic] = byTactic[t.tactic] || []).push(t); });
document.getElementById('ttps').innerHTML = Object.entries(byTactic).map(([tac, list]) =>
  `<div class="ttp-tactic">${esc(tac)}</div>` + list.map(t =>
    `<div class="tech"><span class="tid">${esc(t.technique_id)}</span><span>${esc(t.technique)}` +
    `<small>${esc(t.evidence)}</small></span></div>`).join('')).join('');

document.getElementById('chain').innerHTML = DATA.chain.map(s =>
  `<li><div class="stg">${esc(s.stage)}</div><div class="nm">${esc(s.name)}</div>` +
  `<div class="dt">${esc(s.detail)}</div>` +
  (s.sha256 ? `<code>${esc(s.sha256)}</code>` : '') + '</li>').join('');

document.getElementById('enc').innerHTML = DATA.encoding_constants.map(e =>
  `<tr><td style="width:130px"><span class="type">${esc(e.name)}</span></td><td>${esc(e.description)}</td></tr>`).join('');

document.getElementById('foot').innerHTML =
  'Defensive dataset only. No sample is included or downloadable; no victim IP is published. ' +
  'Source: SilverFox / ValleyRAT analysis (2026-12).';
</script>
</body>
</html>
"""


def main():
    doc = json.loads(open(DATA_FILE, "r", encoding="utf-8").read())
    html = TEMPLATE.replace("__DATA__", json.dumps(doc, ensure_ascii=False))
    if "--check" in sys.argv:
        cur = open(OUT_FILE, "r", encoding="utf-8").read() if os.path.exists(OUT_FILE) else None
        if cur != html:
            print("out of date: docs/index.html")
            sys.exit(1)
        print("check: OK")
        return
    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote docs/index.html", len(html), "chars")


if __name__ == "__main__":
    main()
