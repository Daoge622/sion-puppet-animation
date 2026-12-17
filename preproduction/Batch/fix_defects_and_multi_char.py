# -*- coding: utf-8 -*-
"""
专项修复与双人构图深度多拆脚本 (fix_defects_and_multi_char.py)
1. 修复 06. ev081b02.png（补齐男主完整脸部/眼睛/头发/披风外套）
2. 修复 07. ev085a02_open.png（补齐头顶发冠缺口）
3. 深度多拆 4 张双人图（ev131c01 公主抱、ev125a01 站立牵手、ev055a51 拥抱、ev109b04 前景伸手），
   将男主角与女主角彻底分离为两套独立可动层级，并严格校验“零透明空洞”！
"""
import os
import json
import math
import shutil
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
import cv2
import numpy as np
from PIL import Image, ImageDraw

from batch_nb3_engine import (
    pick_aspect_ratio, fetch_nb3_layer, align_rgba_to_orig, split_disconnected_components
)

SRC_ROOT = os.path.abspath(os.environ.get("PUPPET_BATCH_WORK", "Batch_Puppet_Projects"))
DST_ROOT = os.path.abspath(os.environ.get("PUPPET_OUTPUT", "export"))

def run_custom_layers(stem, layer_tasks, expr_tasks=None):
    """
    通用高定制纯语义多拆函数：
    layer_tasks: list of (id, rel_path, z_order, category, parent, cache_key, prompt)
    expr_tasks:  list of (id, rel_path, z_order, cache_key, prompt)
    """
    expr_tasks = expr_tasks or []
    proj = os.path.join(SRC_ROOT, f"{stem}_Puppet_Project")
    orig_dst = os.path.join(proj, "original", "original.png")

    # 清理旧 layers/，保留 work/ 中已有缓存
    for sub in ["layers", "expressions"]:
        p = os.path.join(proj, sub)
        if os.path.exists(p): shutil.rmtree(p)
    for sub in ["layers/hair", "layers/body", "layers/clothing", "layers/face", "layers/eyes",
                "layers/char_boy", "layers/char_girl", "expressions/blink", "preview", "work"]:
        os.makedirs(os.path.join(proj, sub), exist_ok=True)

    orig_rgba = np.array(Image.open(orig_dst).convert("RGBA"))
    H, W = orig_rgba.shape[:2]
    orig_a = orig_rgba[:, :, 3].astype(np.float32) / 255.0
    orig_white = (orig_rgba[:, :, :3].astype(np.float32) * orig_a[:, :, None] + 255.0 * (1.0 - orig_a[:, :, None])).astype(np.uint8)
    orig_gray_half = cv2.resize(cv2.cvtColor(orig_white, cv2.COLOR_RGB2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    ar = pick_aspect_ratio(W, H)
    print(f"\n========== Specialized Fix/Multi-Char: {stem} ({W}x{H}, {len(layer_tasks)} tasks) ==========", flush=True)

    # 并发调用中转站 Nano Banana 3
    all_calls = {}
    for lid, rel, z, cat, par, ckey, prompt in layer_tasks:
        all_calls[ckey] = prompt
    for eid, rel, z, ckey, prompt in expr_tasks:
        all_calls[ckey] = prompt

    raw_imgs = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {}
        for ckey, prompt in all_calls.items():
            cp = os.path.join(proj, "work", f"nb3_v6_{ckey}.png")
            # 如果 v5 旧缓存存在且 ckey 与旧名一致，直接复用
            old_cp = os.path.join(proj, "work", f"nb3_raw_{ckey}.png")
            use_cp = old_cp if (os.path.exists(old_cp) and os.path.getsize(old_cp) > 10_000 and not ckey.startswith(("boy_", "girl_", "fix_"))) else cp
            futs[ex.submit(fetch_nb3_layer, orig_dst, use_cp, prompt, ar, "medium")] = ckey
        for fut in as_completed(futs):
            k = futs[fut]
            try:
                raw_imgs[k] = fut.result()
            except Exception as e:
                print(f"  [ERR] {k}: {e}", flush=True)

    aligned = {k: align_rgba_to_orig(im, orig_gray_half, W, H) for k, im in raw_imgs.items() if im is not None}

    final_layers = []
    for lid, rel, z, cat, par, ckey, _ in layer_tasks:
        if ckey not in aligned: continue
        arr = aligned[ckey]
        if (arr[:, :, 3] > 20).sum() < 200: continue
        # 若为双眼双眉组合层，自动按连通域细拆左右眼（眼白/虹膜/眼睑）+ 双眉
        if lid.endswith("_eyes_brows"):
            prefix = lid.replace("_eyes_brows", "")
            parts = split_disconnected_components(arr, min_area=120, max_parts=6)
            by_area = sorted(parts, key=lambda x: x[3], reverse=True)
            eye_parts = sorted(by_area[:2], key=lambda x: x[1])
            brow_parts = sorted(by_area[2:], key=lambda x: x[1])
            for idx_e, (earr, cx_e, cy_e, area) in enumerate(eye_parts):
                side = "R" if idx_e == 0 else "L"
                ys, xs = np.where(earr[:, :, 3] > 20)
                if len(xs) < 60: continue
                ew, eh = xs.max() - xs.min(), ys.max() - ys.min()
                ea = earr[:, :, 3].astype(np.float32) / 255.0
                luma_e = 0.299 * earr[:, :, 0] + 0.587 * earr[:, :, 1] + 0.114 * earr[:, :, 2]

                w_rgb = np.full((H, W, 3), 246, dtype=np.uint8)
                real_w = (luma_e > 190) & (ea > 0.3)
                w_rgb[real_w] = earr[real_w, :3]
                w_m = cv2.GaussianBlur(cv2.erode((ea > 0.4).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (3, 3), 0.8)
                w_rgba = np.dstack([w_rgb, np.clip(w_m * 255, 0, 255).astype(np.uint8)])
                w_rgba[w_rgba[:, :, 3] == 0, :3] = 0
                final_layers.append([f"{prefix}_eye_{side}_white", f"layers/eyes/{prefix}_eye_{side}_white.png", z, "eyes", par, w_rgba])

                iris_m = np.zeros((H, W), dtype=np.float32)
                cv2.ellipse(iris_m, (int(cx_e), int(cy_e + eh * 0.05)), (max(6, int(ew * 0.36)), max(6, int(eh * 0.40))), 0, 0, 360, 1.0, -1)
                iris_a = cv2.GaussianBlur(iris_m, (5, 5), 1.0) * ea
                iris_rgba = np.dstack([earr[:, :, :3], np.clip(iris_a * 255, 0, 255).astype(np.uint8)])
                iris_rgba[iris_rgba[:, :, 3] == 0, :3] = 0
                final_layers.append([f"{prefix}_eye_{side}_iris", f"layers/eyes/{prefix}_eye_{side}_iris.png", z + 1, "eyes", f"{prefix}_eye_{side}_white", iris_rgba])

                iris_core = cv2.erode((iris_m > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
                lids_a = ea * np.clip((165.0 - luma_e) / 65.0, 0.0, 1.0) * (1.0 - 0.75 * cv2.GaussianBlur(iris_core, (5, 5), 1.0))
                lids_rgba = np.dstack([earr[:, :, :3], np.clip(lids_a * 255, 0, 255).astype(np.uint8)])
                lids_rgba[lids_rgba[:, :, 3] == 0, :3] = 0
                final_layers.append([f"{prefix}_eye_{side}_lids", f"layers/eyes/{prefix}_eye_{side}_lids.png", z + 2, "eyes", par, lids_rgba])
            for idx_b, (barr, cx_b, cy_b, area) in enumerate(brow_parts[:2]):
                side = "R" if idx_b == 0 else "L"
                final_layers.append([f"{prefix}_eyebrow_{side}", f"layers/face/{prefix}_eyebrow_{side}.png", z + 3, "face", par, barr])
        else:
            final_layers.append([lid, rel, z, cat, par, arr])

    # 表情层
    saved_exprs = []
    for eid, rel, z, ckey, _ in expr_tasks:
        if ckey not in aligned: continue
        ew = aligned[ckey]
        diff_e = np.linalg.norm(ew[:, :, :3].astype(np.float32) - orig_rgba[:, :, :3].astype(np.float32), axis=2)
        chg = ((diff_e > 22.0) & (orig_a > 0.8)).astype(np.uint8)
        chg = cv2.morphologyEx(chg, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        dil = cv2.dilate(chg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
        em = np.maximum(chg.astype(np.float32), cv2.GaussianBlur(dil.astype(np.float32), (17, 17), 5.0))
        eo = np.dstack([ew[:, :, :3], np.clip(em * 255.0, 0, 255).astype(np.uint8)])
        eo[eo[:, :, 3] == 0, :3] = 0
        if (eo[:, :, 3] > 10).sum() > 200:
            Image.fromarray(eo, "RGBA").save(os.path.join(proj, rel))
            saved_exprs.append({"id": eid, "file": rel, "z_order": z})

    # V3 自顶向下原画可见像素精确锁定
    final_layers.sort(key=lambda x: x[2], reverse=True)
    covered = np.zeros((H, W), dtype=np.float32)
    for item in final_layers:
        lid, rel, z, cat, parent, arr = item
        a = arr[:, :, 3].astype(np.float32) / 255.0
        vis_lock = np.clip((1.0 - covered) * np.clip((a - 0.15) / 0.35, 0.0, 1.0) * np.clip((orig_a - 0.2) / 0.4, 0.0, 1.0), 0.0, 1.0)
        vis_lock = cv2.GaussianBlur(vis_lock, (5, 5), 1.0)
        out_rgb = (orig_rgba[:, :, :3].astype(np.float32) * vis_lock[:, :, None] +
                   arr[:, :, :3].astype(np.float32) * (1.0 - vis_lock[:, :, None])).astype(np.uint8)
        out_a = np.where(covered < 0.2, np.minimum(a, orig_a), a)
        out_rgba = np.dstack([out_rgb, np.clip(np.round(out_a * 255.0), 0, 255).astype(np.uint8)])
        out_rgba[out_rgba[:, :, 3] == 0, :3] = 0
        item[5] = out_rgba
        covered = np.clip(covered + (1.0 - covered) * out_a, 0.0, 1.0)

    # 强制“零透明洞”检查与精准自动补漏：
    # 如果仍有原图实体区未被覆盖 (orig_a > 0.5 且 covered < 0.35)，将其归并入最匹配的相邻语义层或独立补漏层，绝不留黑洞！
    hole_mask = ((orig_a > 0.5) & (covered < 0.35)).astype(np.uint8)
    nl_h, lbl_h, st_h, _ = cv2.connectedComponentsWithStats(hole_mask)
    hole_clean = np.zeros_like(hole_mask)
    hole_px = 0
    for i in range(1, nl_h):
        if st_h[i, cv2.CC_STAT_AREA] > 600:
            hole_clean[lbl_h == i] = 1
            hole_px += st_h[i, cv2.CC_STAT_AREA]
    if hole_px > 600:
        print(f"  [HOLE GUARD] Auto-patching remaining {hole_px} missing foreground px cleanly from original!", flush=True)
        hc_dil = cv2.dilate(hole_clean, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        hc_f = cv2.GaussianBlur(hc_dil.astype(np.float32), (5, 5), 1.0) * orig_a
        patch_rgba = np.dstack([orig_rgba[:, :, :3], np.clip(np.round(hc_f * 255.0), 0, 255).astype(np.uint8)])
        patch_rgba[patch_rgba[:, :, 3] == 0, :3] = 0
        # 放于底层 z=4 作为无洞安全底座
        final_layers.append(["base_detail_patch", "layers/body/base_detail_patch.png", 4, "body", "root", patch_rgba])

    # 保存所有最终图层并重组
    final_layers.sort(key=lambda x: x[2])
    recomp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for item in final_layers:
        full_p = os.path.join(proj, item[1])
        os.makedirs(os.path.dirname(full_p), exist_ok=True)
        Image.fromarray(item[5], "RGBA").save(full_p)
        recomp = Image.alpha_composite(recomp, Image.fromarray(item[5], "RGBA"))
    recomp.save(os.path.join(proj, "preview", "recomposed.png"))

    orig_pil = Image.open(orig_dst).convert("RGBA")
    ow = np.array(Image.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 255)), orig_pil).convert("RGB")).astype(np.float32)
    rw = np.array(Image.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 255)), recomp).convert("RGB")).astype(np.float32)
    diff = np.abs(ow - rw)
    mae = float(diff.mean())
    psnr = 20.0 * math.log10(255.0 / math.sqrt(max(float((diff ** 2).mean()), 1e-8)))
    rem_holes = int(((orig_a > 0.5) & (np.array(recomp)[:, :, 3] < 80)).sum())
    print(f"  [V6 Audit {stem}] BaseLayers={len(final_layers)} | White MAE={mae:.2f} | PSNR={psnr:.2f}dB | RemainingHolePx={rem_holes}", flush=True)

    # comparison.png
    dw, dh = 640, int(640 * H / W)
    dv = np.clip(diff.mean(axis=2) * 5.0, 0, 255).astype(np.uint8)
    heat = np.dstack([dv, np.clip(dv.astype(np.int32)*2-180, 0, 255).astype(np.uint8), (255-dv)//3])
    comp = Image.new("RGB", (dw * 3, dh + 36), (24, 26, 32))
    comp.paste(Image.fromarray(ow.astype(np.uint8)).resize((dw, dh), Image.Resampling.LANCZOS), (0, 36))
    comp.paste(Image.fromarray(rw.astype(np.uint8)).resize((dw, dh), Image.Resampling.LANCZOS), (dw, 36))
    comp.paste(Image.fromarray(heat).resize((dw, dh), Image.Resampling.LANCZOS), (dw * 2, 36))
    cd = ImageDraw.Draw(comp)
    cd.text((12, 10), f"Original ({W}x{H})", fill=(255, 255, 255))
    cd.text((dw + 12, 10), f"V6 Fixed ({len(final_layers)} Layers) | PSNR={psnr:.2f}dB, MAE={mae:.2f}", fill=(120, 255, 160))
    cd.text((dw * 2 + 12, 10), f"5x Diff | Holes={rem_holes}px", fill=(255, 210, 130))
    comp.save(os.path.join(proj, "preview", "comparison.png"))

    # layer_overview.png
    items_all = [(f"z={x[2]:02d} {x[0]}", Image.fromarray(x[5], "RGBA")) for x in final_layers]
    for e in saved_exprs:
        items_all.append((f"EXPR {e['id']}", Image.open(os.path.join(proj, e["file"])).convert("RGBA")))
    cols = 4
    rows = math.ceil(len(items_all) / cols)
    tw, th = 340, int(340 * H / W)
    ov = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + 26) + 38), (22, 24, 28))
    od = ImageDraw.Draw(ov)
    od.text((12, 10), f"{stem} - V6 Fixed & Multi-Char Overview ({len(final_layers)} Base + {len(saved_exprs)} Expr)", fill=(240, 240, 245))
    bg_cell = Image.new("RGBA", (tw, th), (20, 62, 74, 255))
    for idx, (lbl, im_l) in enumerate(items_all):
        r, c = idx // cols, idx % cols
        ox, oy = 10 + c * (tw + 10), 38 + 22 + r * (th + 26)
        ov.paste(Image.alpha_composite(bg_cell, im_l.resize((tw, th), Image.Resampling.LANCZOS)).convert("RGB"), (ox, oy))
        od.text((ox + 2, oy - 16), lbl, fill=(160, 245, 200) if not lbl.startswith("EXPR") else (255, 220, 140))
    ov.save(os.path.join(proj, "preview", "layer_overview.png"))

    # layers.json & ZIP
    layers_meta = []
    for lid, rel, z, cat, par, arr in final_layers:
        ys, xs = np.where(arr[:, :, 3] > 10)
        if len(xs) == 0: continue
        layers_meta.append({
            "id": lid, "file": rel.replace("layers/", ""), "category": cat, "parent": par, "z_order": z,
            "position": {"x": 0, "y": 0}, "size": {"width": W, "height": H},
            "content_bbox": {"x_min": int(xs.min()), "y_min": int(ys.min()), "x_max": int(xs.max()), "y_max": int(ys.max())},
            "pivot": {"x": int((xs.min() + xs.max()) // 2), "y": int(ys.min() + (ys.max() - ys.min()) * 0.2)},
            "suggested_bones": 6 if cat in ("hair", "clothing") else 2,
            "mesh_density": "high", "deformation": "flexible_mesh",
            "physics": "spring_damper" if cat in ("hair", "clothing") else "none"
        })
    with open(os.path.join(proj, "layers.json"), "w", encoding="utf-8") as f:
        json.dump({
            "project": {"name": f"{stem}_puppet_v6", "canvas_width": W, "canvas_height": H,
                        "base_layer_count": len(layers_meta), "white_bg_mae": round(mae, 2), "white_bg_psnr_db": round(psnr, 2),
                        "remaining_hole_px": rem_holes},
            "layers": layers_meta, "expressions": saved_exprs
        }, f, ensure_ascii=False, indent=2)

    zip_p = os.path.join(SRC_ROOT, f"{stem}_Puppet_Project.zip")
    with zipfile.ZipFile(zip_p, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for r, ds, fs in os.walk(proj):
            ds[:] = [d for d in ds if d != "work"]
            for fn in sorted(fs):
                ap = os.path.join(r, fn)
                zf.write(ap, os.path.relpath(ap, SRC_ROOT))

    # 同步到 D 盘
    shutil.copy2(zip_p, os.path.join(DST_ROOT, f"{stem}_Puppet_Project.zip"))
    ddir = os.path.join(DST_ROOT, f"{stem}_Puppet_Project")
    if os.path.exists(ddir): shutil.rmtree(ddir)
    shutil.copytree(proj, ddir, ignore=shutil.ignore_patterns("work"))
    print(f"  [SYNCED TO D:] {stem} -> {len(layers_meta)} layers, PSNR={psnr:.2f}dB, ZIP={os.path.getsize(zip_p)/(1024*1024):.2f}MB", flush=True)


# =========================================================================
# 1. 修复 06. ev081b02 (男角色缺脸 + 完整披风外套/衬衫/手持卡牌/独立头脸五官)
# =========================================================================
run_custom_layers("ev081b02", [
    ("coat_back", "layers/clothing/coat_back.png", 10, "clothing", "body_torso", "fix_coat_back",
     "Extract ONLY the dark green coat draped over the male character's shoulders (the back and hanging coat panels) on a fully transparent background. Keep exact composition, scale, and position — DO NOT re-center or crop."),
    ("body_torso", "layers/body/body_torso.png", 20, "body", "root", "fix_body_torso",
     "Extract ONLY the male character's white shirt, dark pants, neck, and torso (excluding the head, hair, right arm holding the card, and outer draped green coat) on a fully transparent background. Keep exact composition, scale, and position."),
    ("arm_R_and_card", "layers/clothing/arm_R_and_card.png", 26, "clothing", "body_torso", "fix_arm_card",
     "Extract ONLY the male character's raised right arm, white sleeve, right hand, and the small glowing cyan/green card held in his fingers on a fully transparent background. Keep exact composition, scale, and position."),
    ("coat_front_flaps", "layers/clothing/coat_front_flaps.png", 32, "clothing", "body_torso", "fix_coat_front",
     "Extract ONLY the front lapels and hanging sleeves of the dark green jacket draped over the male character's shoulders on a fully transparent background. Keep exact composition, scale, and position."),
    ("hair_back", "layers/hair/hair_back.png", 38, "hair", "head_base", "fix_hair_back",
     "Extract ONLY the male character's back brown hair behind his head and neck on a fully transparent background. Keep exact composition, scale, and position."),
    ("head_base", "layers/face/head_base.png", 44, "face", "body_torso", "fix_head_face",
     "Extract ONLY the male character's complete head, face skin, jawline, ears, nose, mouth, eyes, and eyebrows on a fully transparent background. Keep the EXACT facial features, skin tone, expression, scale, and position — DO NOT re-center or crop. Remove all brown hair and clothes, seamlessly inpainting the forehead under the bangs."),
    ("hair_front", "layers/hair/hair_front.png", 58, "hair", "head_base", "fix_hair_front",
     "Extract ONLY the male character's front brown bangs and top hair strands on a fully transparent background. Do NOT include any facial skin, eyes, or clothes. Keep exact composition, scale, and position."),
])

# =========================================================================
# 2. 修复 07. ev085a02_open (补齐头顶发冠黑洞 + 大蓝蝴蝶结/马尾/精细双眼)
# =========================================================================
run_custom_layers("ev085a02_open", [
    ("hair_ponytail_back", "layers/hair/hair_ponytail_back.png", 10, "hair", "head_base", "hair_back",
     "Extract ONLY the character's white/silver ponytail and back hair on a fully transparent background. Keep exact composition, scale, and position."),
    ("ribbon_hair_bow", "layers/clothing/ribbon_hair_bow.png", 16, "clothing", "head_base", "fix_hair_bow",
     "Extract ONLY the large dark blue hair ribbon bow tied at the back of the girl's head on a fully transparent background. Keep exact composition, scale, and position."),
    ("body_and_uniform", "layers/body/body_and_uniform.png", 22, "body", "root", "body_clothes",
     "Extract ONLY the girl's neck, shoulders, and purple/white school uniform on a fully transparent background. Remove hair and chest bow. Keep exact composition, scale, and position."),
    ("cloth_chest_bow", "layers/clothing/cloth_chest_bow.png", 32, "clothing", "body_and_uniform", "fix_chest_bow",
     "Extract ONLY the dark blue bow tie on the girl's chest collar on a fully transparent background. Keep exact composition, scale, and position."),
    ("head_base", "layers/face/head_base.png", 42, "face", "body_and_uniform", "head_face_no_eyes",
     "Extract ONLY the girl's head, face skin, cheeks, nose, mouth, and ear with eyes removed and cleanly inpainted on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_eyes_brows", "layers/eyes/girl_eyes_brows.png", 45, "eyes", "head_base", "eyes_and_brows",
     "Extract ONLY the girl's two red eyes and eyebrows on a fully transparent background. Remove all skin and hair. Keep exact composition, scale, and position."),
    ("hair_top_crown_and_bangs", "layers/hair/hair_top_crown_and_bangs.png", 56, "hair", "head_base", "fix_crown_bangs",
     "Extract ONLY the girl's COMPLETE top hair crown, head dome white hair, and front forehead bangs as one continuous hair mass (make sure the entire rounded top of the head hair is 100% solid and complete with NO transparent hole on the forehead/crown!) on a fully transparent background. Do NOT include eyes, face, or blue ribbon. Keep exact composition, scale, and position."),
    ("hair_side_strands", "layers/hair/hair_side_strands.png", 64, "hair", "head_base", "hair_side_strands",
     "Extract ONLY the girl's long left and right front-hanging cheek/side hair strands on a fully transparent background. Keep exact composition, scale, and position."),
], expr_tasks=[
    ("eyes_half", "expressions/blink/eyes_half.png", 50, "expr_half", "Edit ONLY the girl's eyes to half-closed on a fully transparent background."),
    ("eyes_closed", "expressions/blink/eyes_closed.png", 50, "expr_closed", "Edit ONLY the girl's eyes to fully closed on a fully transparent background."),
])

# =========================================================================
# 3. 双人专项多拆：13. ev131c01 (公主抱双人：男主独立全身/脸/发/前景手臂 + 女主完整拆层)
# =========================================================================
run_custom_layers("ev131c01", [
    ("boy_body_torso", "layers/char_boy/boy_body_torso.png", 8, "body", "root", "boy_body",
     "Extract ONLY the male character's torso, blue shirt, pants, and back supporting arm (excluding his head, hair, front forearm hugging the girl, and completely removing the girl) on a fully transparent background. Seamlessly inpaint the boy's chest behind the girl. Keep exact composition, scale, and position."),
    ("boy_head_and_face", "layers/char_boy/boy_head_and_face.png", 14, "face", "boy_body_torso", "boy_head",
     "Extract ONLY the male character's COMPLETE head, side-profile face, skin, ear, eye, nose, mouth, and neck on a fully transparent background (exclude his dark blue hair and exclude the girl). Keep exact composition, scale, and position."),
    ("boy_hair", "layers/char_boy/boy_hair.png", 18, "hair", "boy_head_and_face", "boy_hair",
     "Extract ONLY the male character's dark blue hair on a fully transparent background (exclude his face, body, and the girl). Keep exact composition, scale, and position."),
    ("girl_hair_back", "layers/char_girl/girl_hair_back.png", 24, "hair", "girl_head_base", "girl_hair_back",
     "Extract ONLY the girl's long flowing silver-white back hair trailing to the left on a fully transparent background (completely remove the boy and the girl's body/face). Keep exact composition, scale, and position."),
    ("girl_body_dress", "layers/char_girl/girl_body_dress.png", 30, "body", "root", "girl_body",
     "Extract ONLY the girl's body, pink cardigan, white inner dress, and legs (remove the boy, the boy's hugging forearm, and the girl's head/hair; seamlessly inpaint the girl's pink dress occluded by the boy's arm) on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_skirt_flow", "layers/char_girl/girl_skirt_flow.png", 34, "clothing", "girl_body_dress", "girl_skirt",
     "Extract ONLY the girl's flowing white lower skirt on the left side on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_head_base", "layers/char_girl/girl_head_base.png", 42, "face", "girl_body_dress", "girl_head",
     "Extract ONLY the girl's head, face skin, ears, nose, and mouth with eyes removed and cleanly inpainted on a fully transparent background (remove hair and boy). Keep exact composition, scale, and position."),
    ("girl_eyes_brows", "layers/char_girl/girl_eyes_brows.png", 45, "eyes", "girl_head_base", "girl_eyes",
     "Extract ONLY the girl's two eyes and eyebrows on a fully transparent background. Remove all skin, hair, and boy. Keep exact composition, scale, and position."),
    ("girl_hair_front", "layers/char_girl/girl_hair_front.png", 54, "hair", "girl_head_base", "girl_hair_front",
     "Extract ONLY the girl's silver-white front bangs and cheek-framing side hair strands on a fully transparent background (no eyes, no face, no boy). Keep exact composition, scale, and position."),
    ("boy_arm_front_hug", "layers/char_boy/boy_arm_front_hug.png", 64, "clothing", "boy_body_torso", "boy_arm_front",
     "Extract ONLY the male character's foreground blue-sleeved right arm and hand wrapping in front of the girl's waist/chest on a fully transparent background (remove everything else). Keep exact composition, scale, and position."),
], expr_tasks=[
    ("girl_eyes_closed", "expressions/blink/eyes_closed.png", 50, "expr_closed", "Edit ONLY the girl's eyes to gently closed on a fully transparent background."),
])

# =========================================================================
# 4. 双人专项多拆：11. ev125a01 (双人站立牵手：男主全身独立分层 + 女主全身独立分层)
# =========================================================================
run_custom_layers("ev125a01", [
    ("boy_body_full", "layers/char_boy/boy_body_full.png", 10, "body", "root", "boy_body",
     "Extract ONLY the standing male character's full body, white shirt, gray pants, shoes, and arms on a fully transparent background (completely remove the girl and his head/hair; seamlessly inpaint any part of the boy occluded by the girl). Keep exact composition, scale, and position."),
    ("boy_head_and_hair", "layers/char_boy/boy_head_and_hair.png", 16, "face", "boy_body_full", "boy_head_hair",
     "Extract ONLY the standing male character's complete head, face, and dark hair on a fully transparent background (remove his body and the girl). Keep exact composition, scale, and position."),
    ("girl_hair_back", "layers/char_girl/girl_hair_back.png", 24, "hair", "girl_head_face", "girl_hair_back",
     "Extract ONLY the standing girl's long flowing silver-white back hair on a fully transparent background (remove the boy and the girl's body/face). Keep exact composition, scale, and position."),
    ("girl_legs_shoes", "layers/char_girl/girl_legs_shoes.png", 28, "body", "root", "girl_legs",
     "Extract ONLY the standing girl's legs and shoes below her skirt on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_body_dress", "layers/char_girl/girl_body_dress.png", 34, "clothing", "root", "girl_dress",
     "Extract ONLY the standing girl's pink cardigan, white skirt/dress, torso, and arms on a fully transparent background (remove the boy, girl's head/hair, and legs). Keep exact composition, scale, and position."),
    ("girl_head_face", "layers/char_girl/girl_head_face.png", 44, "face", "girl_body_dress", "girl_head",
     "Extract ONLY the standing girl's complete head, face, and facial features (without front hair or boy) on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_hair_front", "layers/char_girl/girl_hair_front.png", 56, "hair", "girl_head_face", "girl_hair_front",
     "Extract ONLY the standing girl's front silver-white bangs and side hair strands on a fully transparent background. Keep exact composition, scale, and position."),
])

# =========================================================================
# 5. 双人专项多拆：04. ev055a51 (双人拥抱特写：女主完整精细拆层 + 前景男主头部/头发 + 女主双臂)
# =========================================================================
run_custom_layers("ev055a51", [
    ("girl_hair_back", "layers/char_girl/girl_hair_back.png", 10, "hair", "girl_head_base", "hair_back",
     "Extract ONLY the silver-haired girl's back hair on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_body_uniform", "layers/char_girl/girl_body_uniform.png", 20, "body", "root", "girl_uniform",
     "Extract ONLY the silver-haired girl's white/red-trim school uniform torso, collar, shoulders, and neck on a fully transparent background (remove her head, hair, hands/arms in front, and remove the dark-haired boy's head at the bottom; seamlessly inpaint her chest behind the boy). Keep exact composition, scale, and position."),
    ("girl_head_base", "layers/char_girl/girl_head_base.png", 32, "face", "girl_body_uniform", "girl_head_face",
     "Extract ONLY the silver-haired girl's complete head, face, smiling mouth, blush, and closed eyes on a fully transparent background (remove all hair, uniform, and the boy at bottom; seamlessly inpaint the forehead under bangs). Keep exact composition, scale, and position."),
    ("girl_hair_sides", "layers/char_girl/girl_hair_sides.png", 42, "hair", "girl_head_base", "hair_side_strands",
     "Extract ONLY the silver-haired girl's left and right cheek-framing side hair strands on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_hair_front", "layers/char_girl/girl_hair_front.png", 48, "hair", "girl_head_base", "hair_front",
     "Extract ONLY the silver-haired girl's front bangs and top hair crown on a fully transparent background (no eyes, no face). Keep exact composition, scale, and position."),
    ("boy_head_hair_fg", "layers/char_boy/boy_head_hair_fg.png", 58, "hair", "root", "boy_head_fg",
     "Extract ONLY the dark-haired male character's head and brown/black hair resting at the bottom foreground (exclude the girl's hands resting on his head and exclude the girl) on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_hands_arms_fg", "layers/char_girl/girl_hands_arms_fg.png", 68, "body", "girl_body_uniform", "girl_hands_fg",
     "Extract ONLY the silver-haired girl's foreground arms and hands gently hugging/resting on top of the boy's dark hair at the bottom on a fully transparent background. Keep exact composition, scale, and position."),
])

# =========================================================================
# 6. 双人专项多拆：08. ev109b04 (前景男主伸出手臂/手掌独立2层 + 远景少女完整拆层)
# =========================================================================
run_custom_layers("ev109b04", [
    ("girl_hair_back", "layers/char_girl/girl_hair_back.png", 10, "hair", "girl_head_base", "hair_back",
     "Extract ONLY the girl's flowing back hair on the right side on a fully transparent background (remove the foreground left arm). Keep exact composition, scale, and position."),
    ("girl_body_dress", "layers/char_girl/girl_body_dress.png", 20, "body", "root", "body_clothes",
     "Extract ONLY the girl's body, pink cardigan, white dress, and hands on the right side on a fully transparent background (remove hair, head, and foreground left arm). Keep exact composition, scale, and position."),
    ("girl_skirt_flow", "layers/char_girl/girl_skirt_flow.png", 24, "clothing", "girl_body_dress", "cloth_skirt_outer",
     "Extract ONLY the girl's flowing white lower skirt on the right side on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_head_base", "layers/char_girl/girl_head_base.png", 36, "face", "girl_body_dress", "head_face_no_eyes",
     "Extract ONLY the girl's head and face skin with eyes removed on the right side on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_eyes_brows", "layers/char_girl/girl_eyes_brows.png", 40, "eyes", "girl_head_base", "eyes_and_brows",
     "Extract ONLY the girl's two eyes and eyebrows on the right side on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_hair_sides", "layers/char_girl/girl_hair_sides.png", 48, "hair", "girl_head_base", "hair_side_strands",
     "Extract ONLY the girl's side hair strands on the right side on a fully transparent background. Keep exact composition, scale, and position."),
    ("girl_hair_front", "layers/char_girl/girl_hair_front.png", 54, "hair", "girl_head_base", "hair_front",
     "Extract ONLY the girl's front bangs and top hair on the right side on a fully transparent background. Keep exact composition, scale, and position."),
    ("boy_fg_arm_sleeve", "layers/char_boy/boy_fg_arm_sleeve.png", 66, "clothing", "root", "boy_fg_arm",
     "Extract ONLY the large foreground male character's blue-sleeved outstretched arm and torso edge on the left side (excluding his hand) on a fully transparent background. Keep exact composition, scale, and position."),
    ("boy_fg_hand", "layers/char_boy/boy_fg_hand.png", 72, "body", "boy_fg_arm_sleeve", "boy_fg_hand",
     "Extract ONLY the large foreground male character's outstretched hand/fingers reaching toward the right on a fully transparent background. Keep exact composition, scale, and position."),
], expr_tasks=[
    ("girl_eyes_closed", "expressions/blink/eyes_closed.png", 45, "expr_closed", "Edit ONLY the girl's eyes on the right side to gently closed on a fully transparent background."),
])

print("\n========== ALL 6 SPECIALIZED FIXES & MULTI-CHAR UPGRADES COMPLETE! ==========", flush=True)
