#!/usr/bin/env node
/** Render metrolab results as a standalone HTML page. */
import { readFileSync, writeFileSync } from "node:fs";

type Row = { noise: number; expected: number; detected: number; center_mean_px: number; center_p95_px: number; center_max_px: number; size_mean_px: number; size_mean_mm: number };
type Result = { scale_mm_per_px: number; rows: Row[]; checks: Record<string, boolean> };

const args = process.argv.slice(2);
const value = (name: string, fallback: string): string => {
  const index = args.indexOf(`--${name}`);
  return index >= 0 && args[index + 1] ? args[index + 1] : fallback;
};
const result: Result = JSON.parse(readFileSync(value("result", "results.json"), "utf8"));
const out = value("out", "report.html");

const rows = result.rows
  .map(
    (row) =>
      `<tr><td>${row.noise.toFixed(0)}</td><td>${row.detected}/${row.expected}</td>` +
      `<td>${row.center_mean_px.toFixed(3)}</td><td>${row.center_p95_px.toFixed(3)}</td>` +
      `<td>${row.center_max_px.toFixed(3)}</td><td>${row.size_mean_px.toFixed(3)}</td>` +
      `<td>${row.size_mean_mm.toFixed(4)}</td></tr>`,
  )
  .join("");

writeFileSync(
  out,
  `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>metrolab</title>
<style>
 body{margin:0;background:#0b1020;color:#e6ecf6;font:15px/1.6 ui-sans-serif,system-ui,sans-serif}
 header{padding:28px 24px;border-bottom:1px solid #26314a}
 h1{margin:0 0 6px;font-size:20px}.sub{color:#8fa0b8;font-size:13px}
 main{padding:22px 24px;max-width:1000px}
 table{border-collapse:collapse;width:100%;margin-bottom:20px}
 th,td{padding:8px 10px;border-bottom:1px solid #26314a;text-align:left}
 th{color:#8fa0b8;font-weight:500}
 img{max-width:100%;border-radius:10px;border:1px solid #26314a}
</style></head><body>
<header><h1>metrolab</h1>
<div class="sub">Synthetic targets · ${result.scale_mm_per_px} mm per pixel · crosshair = detected centre</div></header>
<main>
<table><thead><tr><th>noise</th><th>detected</th><th>centre mean px</th><th>p95</th><th>max</th><th>size mean px</th><th>size mean mm</th></tr></thead><tbody>${rows}</tbody></table>
<img src="media/overlay.png" alt="detected centres">
</main></body></html>
`,
  "utf8",
);
console.log(`wrote ${out}`);
