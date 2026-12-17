# -*- coding: utf-8 -*-
"""将已通过原生 image-generator 生成的 11 张底图导入 work/ 缓存，并校验 39 张任务的待跑清单"""
import os
import json
from PIL import Image
from batch_nb3_engine import chromakey_green_to_rgba
from batch_baidu_39_v6 import BAIDU_DIR, WORK_ROOT, DST_ROOT, TASKS_39

BRAIN_DIR = os.path.abspath(os.environ.get("PUPPET_NATIVE_DIR", "native-input"))

IMPORTS = [
    # (cn_file, stem, ckey, artifact_jpg, is_green_bg)
    ("诗音立绘4.png", "shion_04_side", "s_hback",       "s_hback_1797428890771.jpg",          True),
    ("诗音立绘4.png", "shion_04_side", "s_body",        "s_body_1797428914780.jpg",           True),
    ("诗音立绘4.png", "shion_04_side", "s_head_no_eye", "s_head_no_eye_v2_1797428968379.jpg", True),
    ("诗音立绘4.png", "shion_04_side", "s_eyes",        "s_eyes_1797428978929.jpg",           True),
    ("诗音立绘4.png", "shion_04_side", "s_hfront",      "s_hfront_1797428994122.jpg",         True),
    ("诗音立绘4.png", "shion_04_side", "s_expr_cl",     "s_expr_cl_1797429012045.jpg",        False),
    ("诗音立绘2.png", "shion_02_uniform", "s_hback",       "s_hback_v2_1797428887452.jpg",    True),
    ("诗音立绘2.png", "shion_02_uniform", "s_body",        "s_body_1797428910606.jpg",        True),
    ("诗音立绘2.png", "shion_02_uniform", "s_head_no_eye", "s_head_no_eye_1797428992601.jpg", True),
    ("诗音立绘2.png", "shion_02_uniform", "s_eyes",        "s_eyes_1797429010170.jpg",        True),
    ("诗音立绘3.png", "shion_03_back",    "b_hair_main",   "b_hair_main_1797428863169.jpg",   True),
]

def main():
    imported = 0
    for cn_file, stem, ckey, jpg_name, is_green in IMPORTS:
        src_fp = os.path.join(BAIDU_DIR, cn_file)
        art_fp = os.path.join(BRAIN_DIR, jpg_name)
        if not os.path.exists(art_fp):
            print(f"[MISS ARTIFACT] {art_fp}")
            continue
        proj = os.path.join(WORK_ROOT, f"{stem}_Puppet_Project")
        work_dir = os.path.join(proj, "work")
        os.makedirs(work_dir, exist_ok=True)
        # 写入匹配签名，确保 process_one 保留缓存不被 rmtree
        sig_fp = os.path.join(work_dir, ".baidu_src_sig")
        cur_sig = f"{cn_file}:{os.path.getsize(src_fp)}"
        with open(sig_fp, "w", encoding="utf-8") as f:
            f.write(cur_sig)
        # 如果误残留 .v6_baidu_done 标记则清除（这三张均未完成）
        done_fp = os.path.join(work_dir, ".v6_baidu_done")
        if os.path.exists(done_fp):
            os.remove(done_fp)

        pil_im = Image.open(art_fp)
        out_im = chromakey_green_to_rgba(pil_im) if is_green else pil_im.convert("RGBA")
        out_fp = os.path.join(work_dir, f"nb3_b39_{ckey}.png")
        out_im.save(out_fp)
        imported += 1
        print(f"[IMPORTED] {stem} / {ckey} <- {jpg_name} ({out_im.size}, green_key={is_green}, {os.path.getsize(out_fp)//1024} KB)")

    print(f"\n共导入 {imported}/{len(IMPORTS)} 张原生缓存图。")
    print("\n--- 39 张任务当前状态盘点 ---")
    done_cnt = 0
    todo = []
    for idx, (cn, stem, mode, ovw) in enumerate(TASKS_39, 1):
        proj = os.path.join(WORK_ROOT, f"{stem}_Puppet_Project")
        marker = os.path.join(proj, "work", ".v6_baidu_done")
        jp = os.path.join(proj, "layers.json")
        zp = os.path.join(DST_ROOT, f"{stem}_Puppet_Project.zip")
        ok = False
        layers = 0
        if os.path.exists(marker) and os.path.exists(jp) and os.path.exists(zp):
            pm = json.load(open(jp, encoding="utf-8"))["project"]
            layers = pm.get("base_layer_count", 0)
            if layers >= 2:
                ok = True
        if ok:
            done_cnt += 1
        else:
            # 统计已命中缓存数
            wdir = os.path.join(proj, "work")
            cached = len([f for f in os.listdir(wdir) if f.startswith("nb3_b39_") and f.endswith(".png")]) if os.path.exists(wdir) else 0
            todo.append((idx, cn, stem, mode, cached))
    print(f"已完成有效工程: {done_cnt}/39，待处理: {len(todo)} 张")
    for idx, cn, stem, mode, cached in todo:
        print(f"  [{idx:02d}] {cn} -> {stem} ({mode}) | cached={cached}")

if __name__ == "__main__":
    main()
