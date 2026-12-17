# -*- coding: utf-8 -*-
"""
全量 22 张批量总控脚本 (batch_run_all.py)
- 自动跳过已完成的 ZIP（C013_0007_0015 与 ev203b01）
- 逐张执行 V5 纯语义原生 2K 透明并发拆层 + V3 原画像素锁定 + 审计图 + 独立 ZIP
- 实时落盘 batch_summary.json，全部结束后生成 BATCH_REPORT.md
"""
import os
import json
import time
import traceback
from batch_nb3_engine import process_single_image

ROOT = os.path.abspath(os.environ.get("PUPPET_BATCH_WORK", "Batch_Puppet_Projects"))
SRC_DIR = os.path.join(ROOT, "source")
SUMMARY_PATH = os.path.join(ROOT, "batch_summary.json")

files = sorted([os.path.join(SRC_DIR, f) for f in os.listdir(SRC_DIR) if f.lower().endswith(".png")])
print(f"Found {len(files)} source images in {SRC_DIR}", flush=True)

results = []
t_all = time.time()

for idx, fp in enumerate(files, 1):
    stem = os.path.splitext(os.path.basename(fp))[0]
    zip_p = os.path.join(ROOT, f"{stem}_Puppet_Project.zip")
    json_p = os.path.join(ROOT, f"{stem}_Puppet_Project", "layers.json")

    if os.path.exists(zip_p) and os.path.getsize(zip_p) > 200_000 and os.path.exists(json_p):
        with open(json_p, "r", encoding="utf-8") as f:
            meta = json.load(f)
        proj_m = meta.get("project", {})
        qv = proj_m.get("quality_verification", {})
        mae = proj_m.get("white_bg_mae", qv.get("white_bg_mae", 0.0))
        psnr = proj_m.get("white_bg_psnr_db", qv.get("white_bg_psnr_db", 0.0))
        cnt = proj_m.get("base_layer_count", len(meta.get("layers", [])))
        mb = os.path.getsize(zip_p) / (1024 * 1024)
        print(f"[{idx:02d}/{len(files)}] [SKIP DONE] {stem} | layers={cnt}, MAE={mae}, PSNR={psnr}dB, ZIP={mb:.2f}MB", flush=True)
        results.append({"index": idx, "stem": stem, "status": "ok", "layers": cnt, "mae": mae, "psnr": psnr, "zip_mb": round(mb, 2)})
        continue

    print(f"\n[{idx:02d}/{len(files)}] >>> START {stem} <<<", flush=True)
    t0 = time.time()
    try:
        process_single_image(fp, ROOT)
        with open(json_p, "r", encoding="utf-8") as f:
            meta = json.load(f)
        proj_m = meta.get("project", {})
        mae = proj_m.get("white_bg_mae", 0.0)
        psnr = proj_m.get("white_bg_psnr_db", 0.0)
        cnt = proj_m.get("base_layer_count", len(meta.get("layers", [])))
        mb = os.path.getsize(zip_p) / (1024 * 1024)
        results.append({
            "index": idx, "stem": stem, "status": "ok",
            "layers": cnt, "mae": mae, "psnr": psnr, "zip_mb": round(mb, 2),
            "elapsed_s": round(time.time() - t0, 1)
        })
    except Exception as e:
        print(f"[{idx:02d}/{len(files)}] [FAILED] {stem}: {e}", flush=True)
        traceback.print_exc()
        results.append({"index": idx, "stem": stem, "status": "failed", "error": str(e)})

    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

# 生成最终 Markdown 汇总报告
ok_cnt = sum(1 for r in results if r["status"] == "ok")
md_lines = [
    f"# 2D Puppet Animation 22 张全量批量拆层汇总报告",
    "",
    f"- **总计处理**：{len(results)} 张 | **成功**：{ok_cnt} 张 | **失败**：{len(results) - ok_cnt} 张 | **总耗时**：{(time.time() - t_all)/60:.1f} 分钟",
    f"- **输出根目录**：`{ROOT}`",
    "",
    "| # | 原图名称 | 状态 | 基础层数 | 白底 MAE | 白底 PSNR | ZIP 大小 |",
    "| :-: | :--- | :-: | :-: | :-: | :-: | :-: |",
]
for r in results:
    if r["status"] == "ok":
        md_lines.append(f"| {r['index']:02d} | `{r['stem']}.png` | OK | {r['layers']} | {r['mae']:.2f} | {r['psnr']:.2f} dB | {r['zip_mb']:.2f} MB |")
    else:
        md_lines.append(f"| {r['index']:02d} | `{r['stem']}.png` | FAILED | - | - | - | {r.get('error', '')[:40]} |")

report_path = os.path.join(ROOT, "BATCH_REPORT.md")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines) + "\n")

print(f"\n========== ALL BATCH COMPLETE: {ok_cnt}/{len(results)} OK! Report: {report_path} ==========", flush=True)
