# -*- coding: utf-8 -*-
"""
纯确定性后处理：扫描全部 52 套工程中的 expressions/blink/*.png，
将眨眼替换层严格约束在【原双眼外扩 26px 柔和蒙版 ∩ (脸部外扩 10px 蒙版)】内，
彻底消除表情层带入头发/服饰外溢像素的问题，并同步更新预览图与 ZIP 包。
"""
import os
import math
import json
import zipfile
import shutil
import cv2
import numpy as np
from PIL import Image, ImageDraw

DST_ROOT = os.path.abspath(os.environ.get("PUPPET_OUTPUT", "export"))
WORK_ROOT = os.path.abspath(os.environ.get("PUPPET_BATCH_WORK", "Batch_Puppet_Projects"))

def build_eye_face_mask(proj_dir, H, W):
    """基于工程自身的眼部层和脸部层构造精准眼部允许区域蒙版"""
    eye_mask = np.zeros((H, W), dtype=np.uint8)
    eyes_dir = os.path.join(proj_dir, "layers", "eyes")
    if os.path.isdir(eyes_dir):
        for fn in os.listdir(eyes_dir):
            if fn.endswith(".png"):
                arr = np.array(Image.open(os.path.join(eyes_dir, fn)).convert("RGBA"))
                if arr.shape[:2] == (H, W):
                    eye_mask |= (arr[:, :, 3] > 20).astype(np.uint8)

    face_mask = np.zeros((H, W), dtype=np.uint8)
    for rel in [
        os.path.join("layers", "face", "head_base.png"),
        os.path.join("layers", "char_girl", "girl_head_base.png"),
    ]:
        fp = os.path.join(proj_dir, rel)
        if os.path.exists(fp):
            arr = np.array(Image.open(fp).convert("RGBA"))
            if arr.shape[:2] == (H, W):
                face_mask |= (arr[:, :, 3] > 20).astype(np.uint8)

    if eye_mask.sum() > 80:
        # 眼部外扩：按画布尺度自适应（1024 宽度约 28px，更高分辨率按比例放大）
        rad = max(24, int(round(max(W, H) * 0.028)))
        k = rad * 2 + 1
        dil = cv2.dilate(eye_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        if face_mask.sum() > 200:
            face_dil = cv2.dilate(face_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
            dil = dil & face_dil
        return cv2.GaussianBlur(dil.astype(np.float32), (17, 17), 4.5)
    elif face_mask.sum() > 200:
        dil = cv2.dilate(face_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        return cv2.GaussianBlur(dil.astype(np.float32), (17, 17), 4.5)
    return None

def rebuild_layer_overview(proj_dir, stem):
    jp = os.path.join(proj_dir, "layers.json")
    if not os.path.exists(jp):
        return
    meta = json.load(open(jp, encoding="utf-8"))
    W = meta["project"]["canvas_width"]
    H = meta["project"]["canvas_height"]
    items_all = []
    for l in sorted(meta["layers"], key=lambda x: x["z_order"]):
        fp = os.path.join(proj_dir, "layers", l["file"])
        if os.path.exists(fp):
            items_all.append((f"z={l['z_order']:02d} {l['id']}", Image.open(fp).convert("RGBA")))
    exprs = meta.get("expressions", [])
    for e in exprs:
        fp = os.path.join(proj_dir, e["file"])
        if os.path.exists(fp):
            items_all.append((f"EXPR {e['id']}", Image.open(fp).convert("RGBA")))
    if not items_all:
        return
    cols = 4
    rows = max(1, math.ceil(len(items_all) / cols))
    tw, th = 320, max(120, int(320 * H / W))
    ov = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + 26) + 38), (22, 24, 28))
    od = ImageDraw.Draw(ov)
    od.text((12, 10), f"{stem} ({len(meta['layers'])} Base + {len(exprs)} Expr)", fill=(240, 240, 245))
    bg_cell = Image.new("RGBA", (tw, th), (20, 62, 74, 255))
    for idx, (lbl, im_l) in enumerate(items_all):
        r, c = idx // cols, idx % cols
        ox, oy = 10 + c * (tw + 10), 38 + 22 + r * (th + 26)
        ov.paste(Image.alpha_composite(bg_cell, im_l.resize((tw, th), Image.Resampling.LANCZOS)).convert("RGB"), (ox, oy))
        od.text((ox + 2, oy - 16), lbl, fill=(160, 245, 200) if not lbl.startswith("EXPR") else (255, 220, 140))
    ov.save(os.path.join(proj_dir, "preview", "layer_overview.png"))

def main():
    fixed_projects = []
    for name in sorted(os.listdir(DST_ROOT)):
        if not name.endswith("_Puppet_Project"):
            continue
        proj_dir = os.path.join(DST_ROOT, name)
        if not os.path.isdir(proj_dir):
            continue
        blink_dir = os.path.join(proj_dir, "expressions", "blink")
        if not os.path.isdir(blink_dir):
            continue
        stem = name[:-len("_Puppet_Project")]
        changed = False
        for fn in sorted(os.listdir(blink_dir)):
            if not fn.endswith(".png"):
                continue
            ep = os.path.join(blink_dir, fn)
            arr = np.array(Image.open(ep).convert("RGBA"))
            H, W = arr.shape[:2]
            allow = build_eye_face_mask(proj_dir, H, W)
            if allow is None:
                continue
            orig_nonzero = int((arr[:, :, 3] > 10).sum())
            new_a = np.clip(np.round(arr[:, :, 3].astype(np.float32) * allow), 0, 255).astype(np.uint8)
            new_a[new_a < 10] = 0
            removed = int(((arr[:, :, 3] > 10) & (new_a <= 10)).sum())
            # 只有确实存在明显外溢（移除 > 300 像素且占原面积 > 10%）才写回
            if removed > 300 and orig_nonzero > 0 and (removed / float(orig_nonzero)) > 0.10:
                arr[:, :, 3] = new_a
                arr[arr[:, :, 3] == 0, :3] = 0
                Image.fromarray(arr, "RGBA").save(ep)
                # 若 WORK_ROOT 有同名工程也同步更新
                w_ep = os.path.join(WORK_ROOT, name, "expressions", "blink", fn)
                if os.path.exists(os.path.dirname(w_ep)):
                    Image.fromarray(arr, "RGBA").save(w_ep)
                print(f"[CLEANED] {stem}/{fn}: removed {removed} overflow px ({removed*100.0/orig_nonzero:.1f}%)")
                changed = True

        if changed:
            rebuild_layer_overview(proj_dir, stem)
            w_ov = os.path.join(WORK_ROOT, name, "preview", "layer_overview.png")
            if os.path.exists(os.path.dirname(w_ov)):
                shutil.copy2(os.path.join(proj_dir, "preview", "layer_overview.png"), w_ov)
            # 重打该工程 ZIP 包
            zip_p = os.path.join(DST_ROOT, f"{name}.zip")
            with zipfile.ZipFile(zip_p, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
                for r, ds, fs in os.walk(proj_dir):
                    ds[:] = [d for d in ds if d != "work"]
                    for fn in sorted(fs):
                        ap = os.path.join(r, fn)
                        zf.write(ap, os.path.relpath(ap, DST_ROOT))
            fixed_projects.append(stem)

    print(f"\n共净化并重新打包 {len(fixed_projects)} 套工程的眨眼表情层: {fixed_projects}")

if __name__ == "__main__":
    main()
