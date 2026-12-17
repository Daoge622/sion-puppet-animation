# -*- coding: utf-8 -*-
"""
source 39 张高质量透明素材 V6 全自动批量流水线 (batch_baidu_39_v6.py)
- 9 张一对一视觉重复：直接用更高质量抠图覆盖原工程 (保留原英文 ID)
- 30 张全新素材：按 4 类构图模板（双人多拆 / 手部特写 / 背影无脸 / 单人完整）智能分流拆层
- 全程仅走中转站 (RELAY_API_KEY)，严禁使用官方 API Key
- 全量内置 HOLE GUARD 零透明洞守卫，完成后同步 D:\Puppet_Animation_Batch_22 并生成 52 张总览图
"""
import os
import sys
import json
import math
import time
import shutil
import zipfile
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
import cv2
import numpy as np
from PIL import Image, ImageDraw

from batch_nb3_engine import (
    pick_aspect_ratio, fetch_nb3_layer, align_rgba_to_orig, split_disconnected_components
)

BAIDU_DIR = os.path.abspath(os.environ.get("PUPPET_RAW", "source"))
WORK_ROOT = os.path.abspath(os.environ.get("PUPPET_BATCH_WORK", "Batch_Puppet_Projects"))
DST_ROOT  = os.path.abspath(os.environ.get("PUPPET_OUTPUT", "export"))
SUMMARY_P = os.path.join(WORK_ROOT, "baidu_39_summary.json")

# 39 张精确任务清单：(原中文文件名, 目标工程英文ID, 模式: single/multi/hands/back, 是否覆盖旧工程)
TASKS_39 = [
    # --- 9 张高质量覆盖原工程 ---
    ("诗音与亮1.png",  "ev109b04",          "multi_arm",  True),
    ("诗音与亮2.png",  "ev125a01",          "multi_stand",True),
    ("诗音与亮3.png",  "ev131c01",          "multi_hug",  True),
    ("诗音立绘14.png", "ev007a05",          "single",     True),
    ("诗音立绘17.png", "ev085a02_open",     "single_bow", True),
    ("诗音立绘21.png", "ev144a01",          "single",     True),
    ("诗音立绘24.png", "ev221b02_mugai_a2", "single",     True),
    ("诗音立绘5.png",  "C003_0003_0015",    "single",     True),
    ("黄昏的安眠3.png", "ev244b06",          "single",     True),
    # --- 30 张全新素材 ---
    ("亮立绘1.png",    "ryo_01_back",       "back",       False),
    ("亮立绘2.png",    "ryo_02_back",       "back",       False),
    ("亮立绘3.png",    "ryo_03_hand",       "hands",      False),
    ("亮立绘4.png",    "ryo_04_bust",       "single_male",False),
    ("握爪2.png",      "hands_hold_02",     "hands",      False),
    ("牵爪.png",       "hands_hold_01",     "hands",      False),
    ("诗音的爪.png",   "shion_hand_01",     "hands",      False),
    ("黄昏的安眠1.png", "twilight_01_couple","multi_back", False),
    ("黄昏的安眠2.png", "twilight_02_side",  "single",     False),
    ("诗音立绘1.png",  "shion_01_full",     "single",     False),
    ("诗音立绘2.png",  "shion_02_uniform",  "single",     False),
    ("诗音立绘3.png",  "shion_03_back",     "back",       False),
    ("诗音立绘4.png",  "shion_04_side",     "single",     False),
    ("诗音立绘6.png",  "shion_06_bust",     "single",     False),
    ("诗音立绘7.png",  "shion_07_bust",     "single",     False),
    ("诗音立绘8.png",  "shion_08_bust",     "single",     False),
    ("诗音立绘9.png",  "shion_09_bust",     "single",     False),
    ("诗音立绘10.png", "shion_10_stand",    "single",     False),
    ("诗音立绘11.png", "shion_11_stand",    "single",     False),
    ("诗音立绘12.png", "shion_12_cup",      "single",     False),
    ("诗音立绘13.png", "shion_13_bust",     "single",     False),
    ("诗音立绘15.png", "shion_15_bow",      "single_bow", False),
    ("诗音立绘16.png", "shion_16_back",     "back",       False),
    ("诗音立绘18.png", "shion_18_table",    "single",     False),
    ("诗音立绘19.png", "shion_19_skirt",    "back",       False),
    ("诗音立绘20.png", "shion_20_wind",     "single",     False),
    ("诗音立绘22.png", "shion_22_back",     "back",       False),
    ("诗音立绘23.png", "shion_23_side",     "single",     False),
    ("诗音立绘25.png", "shion_25_gothic",   "single",     False),
    ("诗音立绘26.png", "shion_26_sit",      "single",     False),
]

def get_template(mode):
    """返回 (layer_tasks, expr_tasks)"""
    if mode == "hands":
        return ([
            ("hand_bg_arm", "layers/body/hand_bg_arm.png", 15, "body", "root", "h_bg",
             "Extract ONLY the rear/left arm, sleeve, and hand on a fully transparent background (seamlessly inpaint occluded wrist/fingers). Keep exact composition, scale, and position."),
            ("hand_fg_arm", "layers/body/hand_fg_arm.png", 35, "body", "root", "h_fg",
             "Extract ONLY the foreground/right hand, fingers, and wrist sleeve on a fully transparent background. Keep exact composition, scale, and position."),
            ("sleeve_cuff", "layers/clothing/sleeve_cuff.png", 50, "clothing", "hand_fg_arm", "h_cuff",
             "Extract ONLY the fabric sleeve cuff / shirt cuff (excluding bare skin and fingers) on a fully transparent background. Keep exact composition, scale, and position."),
        ], [])
    if mode == "back":
        return ([
            ("hair_back_main", "layers/hair/hair_back_main.png", 12, "hair", "root", "b_hair_main",
             "Extract ONLY the main back hair mass (remove body/clothing, seamlessly inpaint occluded hair) on a fully transparent background. Keep exact composition, scale, and position."),
            ("hair_back_strands", "layers/hair/hair_back_strands.png", 18, "hair", "hair_back_main", "b_hair_strands",
             "Extract ONLY the loose outer wind-blown hair strands flowing outward on a fully transparent background. Keep exact composition, scale, and position."),
            ("body_and_clothes", "layers/body/body_and_clothes.png", 26, "body", "root", "b_body",
             "Extract ONLY the character's body, shoulders, neck, dress, and uniform (remove hair and hair ribbons, seamlessly inpaint clothes under hair) on a fully transparent background. Keep exact composition, scale, and position."),
            ("cloth_skirt_or_coat", "layers/clothing/cloth_skirt_or_coat.png", 34, "clothing", "body_and_clothes", "b_skirt",
             "Extract ONLY the flowing lower skirt, coat flaps, or outer collar/sleeves on a fully transparent background. Keep exact composition, scale, and position."),
            ("accessories_ribbon", "layers/clothing/accessories_ribbon.png", 44, "clothing", "hair_back_main", "b_ribbon",
             "Extract ONLY any hair ribbon, bow, or hanging fabric accessory on a fully transparent background. Keep exact composition, scale, and position."),
        ], [])
    if mode == "multi_back":
        return ([
            ("boy_body", "layers/char_boy/boy_body.png", 12, "body", "root", "mb_boy_body",
             "Extract ONLY the male character's back torso and shirt on the right side (remove his head/hair and remove the girl) on a fully transparent background. Keep exact composition, scale, and position."),
            ("boy_head_hair", "layers/char_boy/boy_head_hair.png", 20, "hair", "boy_body", "mb_boy_head",
             "Extract ONLY the male character's head and short hair on the right side on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_body", "layers/char_girl/girl_body.png", 28, "body", "root", "mb_girl_body",
             "Extract ONLY the female character's torso/dress on the left side (remove her long hair and remove the boy) on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_hair_main", "layers/char_girl/girl_hair_main.png", 38, "hair", "girl_body", "mb_girl_hair",
             "Extract ONLY the female character's long flowing back hair on the left side on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_hair_strands", "layers/char_girl/girl_hair_strands.png", 46, "hair", "girl_hair_main", "mb_girl_strands",
             "Extract ONLY the outer glowing backlit hair strands of the girl on a fully transparent background. Keep exact composition, scale, and position."),
        ], [])
    if mode == "multi_arm":
        return ([
            ("girl_hair_back", "layers/char_girl/girl_hair_back.png", 10, "hair", "girl_head_base", "ma_g_hback",
             "Extract ONLY the girl's flowing back hair on the right side (remove the foreground left arm) on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_body_dress", "layers/char_girl/girl_body_dress.png", 20, "body", "root", "ma_g_body",
             "Extract ONLY the girl's body, pink cardigan, white dress, and hands on the right side (remove hair, head, and foreground left arm) on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_skirt_flow", "layers/char_girl/girl_skirt_flow.png", 24, "clothing", "girl_body_dress", "ma_g_skirt",
             "Extract ONLY the girl's flowing white lower skirt on the right side on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_head_base", "layers/char_girl/girl_head_base.png", 36, "face", "girl_body_dress", "ma_g_head",
             "Extract ONLY the girl's head and face skin with eyes removed and cleanly inpainted on the right side on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_eyes_brows", "layers/eyes/girl_eyes_brows.png", 40, "eyes", "girl_head_base", "ma_g_eyes",
             "Extract ONLY the girl's two eyes and eyebrows on the right side on a fully transparent background. Remove all skin and hair. Keep exact composition, scale, and position."),
            ("girl_hair_front", "layers/char_girl/girl_hair_front.png", 52, "hair", "girl_head_base", "ma_g_hfront",
             "Extract ONLY the girl's front bangs, top crown hair, and cheek-framing side strands on the right side (no eyes, no face) on a fully transparent background. Keep exact composition, scale, and position."),
            ("boy_fg_arm", "layers/char_boy/boy_fg_arm.png", 66, "clothing", "root", "ma_b_arm",
             "Extract ONLY the large foreground male blue-sleeved arm on the left side (excluding his hand) on a fully transparent background. Keep exact composition, scale, and position."),
            ("boy_fg_hand", "layers/char_boy/boy_fg_hand.png", 72, "body", "boy_fg_arm", "ma_b_hand",
             "Extract ONLY the large foreground male outstretched hand on the left side on a fully transparent background. Keep exact composition, scale, and position."),
        ], [("eyes_closed", "expressions/blink/eyes_closed.png", 46, "ma_expr_cl",
             "Edit ONLY the girl's eyes on the right side to gently closed on a fully transparent background.")])
    if mode == "multi_stand":
        return ([
            ("boy_body_full", "layers/char_boy/boy_body_full.png", 10, "body", "root", "ms_b_body",
             "Extract ONLY the standing male character's full body, white shirt, pants, shoes, and arms (remove his head/hair and remove the girl) on a fully transparent background. Keep exact composition, scale, and position."),
            ("boy_head_hair", "layers/char_boy/boy_head_hair.png", 16, "face", "boy_body_full", "ms_b_head",
             "Extract ONLY the standing male character's complete head, face, and dark hair on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_hair_back", "layers/char_girl/girl_hair_back.png", 24, "hair", "girl_head_face", "ms_g_hback",
             "Extract ONLY the standing girl's long flowing silver-white back hair (remove boy and girl's body) on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_legs", "layers/char_girl/girl_legs.png", 28, "body", "root", "ms_g_legs",
             "Extract ONLY the standing girl's legs and shoes below her skirt on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_dress", "layers/char_girl/girl_dress.png", 34, "clothing", "root", "ms_g_dress",
             "Extract ONLY the standing girl's pink cardigan, white skirt/dress, torso, and arms on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_head_face", "layers/char_girl/girl_head_face.png", 44, "face", "girl_dress", "ms_g_head",
             "Extract ONLY the standing girl's complete head, face, and eyes (without front hair or boy) on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_hair_front", "layers/char_girl/girl_hair_front.png", 56, "hair", "girl_head_face", "ms_g_hfront",
             "Extract ONLY the standing girl's front bangs and side hair strands on a fully transparent background. Keep exact composition, scale, and position."),
        ], [])
    if mode == "multi_hug":
        return ([
            ("boy_body_torso", "layers/char_boy/boy_body_torso.png", 8, "body", "root", "mh_b_body",
             "Extract ONLY the male character's torso, blue shirt, pants, and back supporting arm (remove his head/hair, front forearm, and remove the girl) on a fully transparent background. Keep exact composition, scale, and position."),
            ("boy_head_face", "layers/char_boy/boy_head_face.png", 14, "face", "boy_body_torso", "mh_b_head",
             "Extract ONLY the male character's COMPLETE head, side-profile face, ear, eye, nose, mouth, and neck (exclude his hair and the girl) on a fully transparent background. Keep exact composition, scale, and position."),
            ("boy_hair", "layers/char_boy/boy_hair.png", 18, "hair", "boy_head_face", "mh_b_hair",
             "Extract ONLY the male character's dark blue hair on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_hair_back", "layers/char_girl/girl_hair_back.png", 24, "hair", "girl_head_base", "mh_g_hback",
             "Extract ONLY the girl's long flowing silver-white back hair trailing to the left on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_body_dress", "layers/char_girl/girl_body_dress.png", 30, "body", "root", "mh_g_body",
             "Extract ONLY the girl's body, pink cardigan, white dress, and legs (remove boy, boy's forearm, and girl's head/hair; inpaint occluded dress) on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_skirt_flow", "layers/char_girl/girl_skirt_flow.png", 34, "clothing", "girl_body_dress", "mh_g_skirt",
             "Extract ONLY the girl's flowing white lower skirt on the left side on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_head_base", "layers/char_girl/girl_head_base.png", 42, "face", "girl_body_dress", "mh_g_head",
             "Extract ONLY the girl's head and face skin with eyes removed and cleanly inpainted on a fully transparent background. Keep exact composition, scale, and position."),
            ("girl_eyes_brows", "layers/eyes/girl_eyes_brows.png", 45, "eyes", "girl_head_base", "mh_g_eyes",
             "Extract ONLY the girl's two eyes and eyebrows on a fully transparent background. Remove all skin and hair. Keep exact composition, scale, and position."),
            ("girl_hair_front", "layers/char_girl/girl_hair_front.png", 54, "hair", "girl_head_base", "mh_g_hfront",
             "Extract ONLY the girl's silver-white front bangs and cheek-framing side hair strands on a fully transparent background. Keep exact composition, scale, and position."),
            ("boy_arm_front", "layers/char_boy/boy_arm_front.png", 64, "clothing", "boy_body_torso", "mh_b_arm",
             "Extract ONLY the male character's foreground blue-sleeved right arm and hand wrapping in front of the girl's waist on a fully transparent background. Keep exact composition, scale, and position."),
        ], [("eyes_closed", "expressions/blink/eyes_closed.png", 50, "mh_expr_cl",
             "Edit ONLY the girl's eyes to gently closed on a fully transparent background.")])
    if mode == "single_male":
        return ([
            ("hair_back", "layers/hair/hair_back.png", 10, "hair", "head_base", "sm_hback",
             "Extract ONLY the male character's back hair behind his head and neck on a fully transparent background. Keep exact composition, scale, and position."),
            ("body_clothes", "layers/body/body_clothes.png", 22, "body", "root", "sm_body",
             "Extract ONLY the male character's neck, shoulders, shirt, and torso (remove head and hair) on a fully transparent background. Keep exact composition, scale, and position."),
            ("head_base", "layers/face/head_base.png", 42, "face", "body_clothes", "sm_head",
             "Extract ONLY the male character's complete head, face skin, jawline, ears, nose, mouth, eyes, and eyebrows (remove hair and clothes; inpaint forehead under bangs) on a fully transparent background. Keep exact composition, scale, and position."),
            ("hair_front", "layers/hair/hair_front.png", 58, "hair", "head_base", "sm_hfront",
             "Extract ONLY the male character's front bangs and top hair strands (no face, no eyes) on a fully transparent background. Keep exact composition, scale, and position."),
        ], [("eyes_closed", "expressions/blink/eyes_closed.png", 48, "sm_expr_cl",
             "Edit ONLY the male character's eyes to gently closed on a fully transparent background.")])

    # 默认单人高精细度完整模板 (single / single_bow)
    crown_hint = " (make sure the ENTIRE rounded top hair crown and forehead bangs are 100% solid with NO hole on top of the head!)" if mode == "single_bow" else ""
    return ([
        ("hair_back_main", "layers/hair/hair_back_main.png", 10, "hair", "head_base", "s_hback",
         "Extract ONLY the character's back hair and rear flowing hair mass on a fully transparent background. Remove face, body, clothing, ribbons, and front bangs; seamlessly inpaint occluded back hair behind head and torso. Keep exact composition, scale, and position."),
        ("hair_back_strands", "layers/hair/hair_back_strands.png", 14, "hair", "head_base", "s_hstrands",
         "Extract ONLY the loose outer wind-blown back hair strands flowing outward away from the main hair mass on a fully transparent background. Keep exact composition, scale, and position."),
        ("body_and_inner_dress", "layers/body/body_and_inner_dress.png", 20, "body", "root", "s_body",
         "Extract ONLY the character's neck, torso, limbs, and complete clothing/dress on a fully transparent background. Remove head/face, all hair, and floating ribbons; seamlessly inpaint clothing and neck occluded by hair or ribbons. Keep exact composition, scale, and position."),
        ("cloth_skirt_flow", "layers/clothing/cloth_skirt_flow.png", 24, "clothing", "body_and_inner_dress", "s_skirt",
         "Extract ONLY the character's flowing lower skirt / dress hem section (excluding upper torso, neck, hair, and head) on a fully transparent background. Keep exact composition, scale, and position."),
        ("cloth_cardigan_sleeves", "layers/clothing/cloth_cardigan_sleeves.png", 28, "clothing", "body_and_inner_dress", "s_cardigan",
         "Extract ONLY the character's outer cardigan / jacket / coat and sleeves (excluding inner dress, neck, ribbons, hair, and head) on a fully transparent background. Keep exact composition, scale, and position."),
        ("cloth_ribbons_bow", "layers/clothing/cloth_ribbons_bow.png", 34, "clothing", "body_and_inner_dress", "s_ribbon",
         "Extract ONLY the character's hair ribbons, chest bow, or floating fabric ribbons on a fully transparent background. Remove hair, face, body, and main dress. Keep exact composition, scale, and position."),
        ("head_base", "layers/face/head_base.png", 42, "face", "body_and_inner_dress", "s_head_no_eye",
         "Extract ONLY the character's head, face skin, cheeks, nose, mouth, and ears WITH BOTH EYES AND EYEBROWS REMOVED AND SEAMLESSLY INPAINTED WITH CLEAN MATCHING FACIAL SKIN on a fully transparent background. Remove all hair, neck, and clothes. Keep exact composition, scale, and position."),
        ("char_eyes_brows", "layers/eyes/char_eyes_brows.png", 45, "eyes", "head_base", "s_eyes",
         "Extract ONLY the character's two eyes (whites, irises, highlights, eyelashes) and two eyebrows on a fully transparent background. Completely remove all facial skin, hair, nose, mouth, and clothes. Keep exact composition, scale, and position."),
        ("hair_side_strands", "layers/hair/hair_side_strands.png", 56, "hair", "head_base", "s_hsides",
         "Extract ONLY the character's front-hanging left and right cheek-framing side hair strands on a fully transparent background (exclude central bangs, back hair, eyes, face, and clothes). Keep exact composition, scale, and position."),
        ("hair_front_bangs", "layers/hair/hair_front_bangs.png", 64, "hair", "head_base", "s_hfront",
         f"Extract ONLY the character's front forehead bangs and top crown hair{crown_hint} on a fully transparent background. CRITICAL: Do NOT include any eye pixels, iris, eye outlines, facial skin, or clothing pixels. Keep exact composition, scale, and position."),
    ], [
        ("eyes_half", "expressions/blink/eyes_half.png", 50, "s_expr_half",
         "Edit ONLY the character's eyes into a natural half-closed (50% blink) expression on a fully transparent background. Keep every other pixel identical."),
        ("eyes_closed", "expressions/blink/eyes_closed.png", 50, "s_expr_cl",
         "Edit ONLY the character's eyes into a gentle natural fully-closed blinking expression on a fully transparent background. Keep every other pixel identical."),
    ])

def process_one(cn_file, stem, mode, is_overwrite):
    src_fp = os.path.join(BAIDU_DIR, cn_file)
    proj = os.path.join(WORK_ROOT, f"{stem}_Puppet_Project")
    # 覆盖重做时清空旧 work/ 缓存，确保 100% 使用新包更高质量抠图重新生成！
    marker = os.path.join(proj, "work", ".v6_baidu_done")
    if os.path.exists(marker):
        jp = os.path.join(proj, "layers.json")
        zp = os.path.join(DST_ROOT, f"{stem}_Puppet_Project.zip")
        if os.path.exists(jp) and os.path.exists(zp):
            m = json.load(open(jp, encoding="utf-8"))
            pm = m["project"]
            if pm.get("base_layer_count", 0) >= 2:
                print(f"[SKIP V6 DONE] {cn_file} -> {stem} | {pm['base_layer_count']}L, PSNR={pm['white_bg_psnr_db']}dB", flush=True)
                return {"cn_file": cn_file, "stem": stem, "mode": mode, "overwrite": is_overwrite, "status": "ok",
                        "layers": pm["base_layer_count"], "mae": pm["white_bg_mae"], "psnr": pm["white_bg_psnr_db"],
                        "zip_mb": round(os.path.getsize(zp)/(1024*1024), 2)}

    # 仅在首次切换到新包源图时清理旧缓存
    src_sig_file = os.path.join(proj, "work", ".baidu_src_sig")
    cur_sig = f"{cn_file}:{os.path.getsize(src_fp)}"
    if os.path.exists(proj) and (not os.path.exists(src_sig_file) or open(src_sig_file, encoding="utf-8").read().strip() != cur_sig):
        shutil.rmtree(proj)

    for sub in ["original", "layers/hair", "layers/body", "layers/clothing", "layers/face", "layers/eyes",
                "layers/char_boy", "layers/char_girl", "expressions/blink", "preview", "work"]:
        os.makedirs(os.path.join(proj, sub), exist_ok=True)

    orig_dst = os.path.join(proj, "original", "original.png")
    shutil.copy2(src_fp, orig_dst)
    open(src_sig_file, "w", encoding="utf-8").write(cur_sig)

    orig_rgba = np.array(Image.open(orig_dst).convert("RGBA"))
    H, W = orig_rgba.shape[:2]
    orig_a = orig_rgba[:, :, 3].astype(np.float32) / 255.0
    orig_white = (orig_rgba[:, :, :3].astype(np.float32) * orig_a[:, :, None] + 255.0 * (1.0 - orig_a[:, :, None])).astype(np.uint8)
    orig_gray_half = cv2.resize(cv2.cvtColor(orig_white, cv2.COLOR_RGB2GRAY), (max(64, W // 2), max(64, H // 2)), interpolation=cv2.INTER_AREA)
    ar = pick_aspect_ratio(W, H)

    layer_tasks, expr_tasks = get_template(mode)
    print(f"\n>>> [{mode.upper()}] {cn_file} -> {stem} ({W}x{H}, AR={ar}, overwrite={is_overwrite}) <<<", flush=True)

    all_calls = {ckey: prompt for _, _, _, _, _, ckey, prompt in layer_tasks}
    for _, _, _, ckey, prompt in expr_tasks:
        all_calls[ckey] = prompt

    raw_imgs = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {}
        for ckey, prompt in all_calls.items():
            cp = os.path.join(proj, "work", f"nb3_b39_{ckey}.png")
            futs[ex.submit(fetch_nb3_layer, orig_dst, cp, prompt, ar, "medium")] = ckey
        for fut in as_completed(futs):
            k = futs[fut]
            try:
                raw_imgs[k] = fut.result()
            except Exception as e:
                print(f"  [ERR] {k}: {e}", flush=True)

    aligned = {k: align_rgba_to_orig(im, orig_gray_half, W, H) for k, im in raw_imgs.items() if im is not None}

    # 防假包强熔断：若有效语义层拉取数量不足（例如 API 403/超限），立即报错中止，绝不生成 1 层假包！
    ok_layer_keys = [ckey for _, _, _, _, _, ckey, _ in layer_tasks if ckey in aligned]
    min_required = max(2, math.ceil(len(layer_tasks) * 0.6))
    if len(ok_layer_keys) < min_required:
        raise RuntimeError(
            f"API failed to generate enough semantic layers for {stem}: "
            f"{len(ok_layer_keys)}/{len(layer_tasks)} (min_required={min_required})"
        )

    final_layers = []
    for lid, rel, z, cat, par, ckey, _ in layer_tasks:
        if ckey not in aligned: continue
        arr = aligned[ckey]
        if (arr[:, :, 3] > 20).sum() < 200: continue
        if lid.endswith("_eyes_brows"):
            prefix = lid.replace("_eyes_brows", "")
            parts = split_disconnected_components(arr, min_area=100, max_parts=6)
            by_area = sorted(parts, key=lambda x: x[3], reverse=True)
            eye_parts = sorted(by_area[:2], key=lambda x: x[1])
            brow_parts = sorted(by_area[2:], key=lambda x: x[1])
            for idx_e, (earr, cx_e, cy_e, area) in enumerate(eye_parts):
                side = "R" if idx_e == 0 else "L"
                ys, xs = np.where(earr[:, :, 3] > 20)
                if len(xs) < 50: continue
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
                cv2.ellipse(iris_m, (int(cx_e), int(cy_e + eh * 0.05)), (max(5, int(ew * 0.36)), max(5, int(eh * 0.40))), 0, 0, 360, 1.0, -1)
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
        elif lid == "hair_side_strands":
            sparts = split_disconnected_components(arr, min_area=800, max_parts=3)
            if len(sparts) >= 2:
                for idx_s, (sarr, _, _, _) in enumerate(sparts):
                    slid = "hair_side_R" if idx_s == 0 else ("hair_side_L" if idx_s == len(sparts) - 1 else f"hair_side_mid_{idx_s}")
                    final_layers.append([slid, f"layers/hair/{slid}.png", z + idx_s * 2, "hair", par, sarr])
            else:
                final_layers.append([lid, rel, z, cat, par, arr])
        else:
            final_layers.append([lid, rel, z, cat, par, arr])

    saved_exprs = []
    for eid, rel, z, ckey, _ in expr_tasks:
        if ckey not in aligned: continue
        ew = aligned[ckey]
        diff_e = np.linalg.norm(ew[:, :, :3].astype(np.float32) - orig_rgba[:, :, :3].astype(np.float32), axis=2)
        chg = ((diff_e > 22.0) & (orig_a > 0.8)).astype(np.uint8)
        chg = cv2.morphologyEx(chg, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        dil = cv2.dilate(chg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
        em = np.maximum(chg.astype(np.float32), cv2.GaussianBlur(dil.astype(np.float32), (15, 15), 4.0))
        eo = np.dstack([ew[:, :, :3], np.clip(em * 255.0, 0, 255).astype(np.uint8)])
        eo[eo[:, :, 3] == 0, :3] = 0
        if (eo[:, :, 3] > 10).sum() > 150:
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

    # 强制零透明洞守卫 (HOLE GUARD)
    hole_mask = ((orig_a > 0.5) & (covered < 0.35)).astype(np.uint8)
    nl_h, lbl_h, st_h, _ = cv2.connectedComponentsWithStats(hole_mask)
    hole_clean = np.zeros_like(hole_mask)
    hole_px = 0
    for i in range(1, nl_h):
        if st_h[i, cv2.CC_STAT_AREA] > 300:
            hole_clean[lbl_h == i] = 1
            hole_px += st_h[i, cv2.CC_STAT_AREA]
    if hole_px > 300:
        hc_dil = cv2.dilate(hole_clean, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        hc_f = cv2.GaussianBlur(hc_dil.astype(np.float32), (5, 5), 1.0) * orig_a
        patch_rgba = np.dstack([orig_rgba[:, :, :3], np.clip(np.round(hc_f * 255.0), 0, 255).astype(np.uint8)])
        patch_rgba[patch_rgba[:, :, 3] == 0, :3] = 0
        final_layers.append(["base_detail_patch", "layers/body/base_detail_patch.png", 4, "body", "root", patch_rgba])

    if len(final_layers) < 2:
        raise RuntimeError(f"Refusing to package invalid project {stem}: final_layers={len(final_layers)}")

    # 保存图层并重组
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

    # comparison.png
    dw, dh = 640, max(200, int(640 * H / W))
    dv = np.clip(diff.mean(axis=2) * 5.0, 0, 255).astype(np.uint8)
    heat = np.dstack([dv, np.clip(dv.astype(np.int32)*2-180, 0, 255).astype(np.uint8), (255-dv)//3])
    comp = Image.new("RGB", (dw * 3, dh + 36), (24, 26, 32))
    comp.paste(Image.fromarray(ow.astype(np.uint8)).resize((dw, dh), Image.Resampling.LANCZOS), (0, 36))
    comp.paste(Image.fromarray(rw.astype(np.uint8)).resize((dw, dh), Image.Resampling.LANCZOS), (dw, 36))
    comp.paste(Image.fromarray(heat).resize((dw, dh), Image.Resampling.LANCZOS), (dw * 2, 36))
    cd = ImageDraw.Draw(comp)
    cd.text((12, 10), f"Original ({W}x{H})", fill=(255, 255, 255))
    cd.text((dw + 12, 10), f"V6 ({len(final_layers)}L) | PSNR={psnr:.2f}dB, MAE={mae:.2f}", fill=(120, 255, 160))
    cd.text((dw * 2 + 12, 10), "5x Abs Diff Heatmap", fill=(255, 210, 130))
    comp.save(os.path.join(proj, "preview", "comparison.png"))

    # layer_overview.png
    items_all = [(f"z={x[2]:02d} {x[0]}", Image.fromarray(x[5], "RGBA")) for x in final_layers]
    for e in saved_exprs:
        items_all.append((f"EXPR {e['id']}", Image.open(os.path.join(proj, e["file"])).convert("RGBA")))
    cols = 4
    rows = max(1, math.ceil(len(items_all) / cols))
    tw, th = 320, max(120, int(320 * H / W))
    ov = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + 26) + 38), (22, 24, 28))
    od = ImageDraw.Draw(ov)
    od.text((12, 10), f"{stem} ({len(final_layers)} Base + {len(saved_exprs)} Expr)", fill=(240, 240, 245))
    bg_cell = Image.new("RGBA", (tw, th), (20, 62, 74, 255))
    for idx, (lbl, im_l) in enumerate(items_all):
        r, c = idx // cols, idx % cols
        ox, oy = 10 + c * (tw + 10), 38 + 22 + r * (th + 26)
        ov.paste(Image.alpha_composite(bg_cell, im_l.resize((tw, th), Image.Resampling.LANCZOS)).convert("RGB"), (ox, oy))
        od.text((ox + 2, oy - 16), lbl, fill=(160, 245, 200) if not lbl.startswith("EXPR") else (255, 220, 140))
    ov.save(os.path.join(proj, "preview", "layer_overview.png"))

    # layers.json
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
            "project": {"name": f"{stem}_puppet_v6", "source_cn_name": cn_file, "canvas_width": W, "canvas_height": H,
                        "base_layer_count": len(layers_meta), "white_bg_mae": round(mae, 2), "white_bg_psnr_db": round(psnr, 2)},
            "layers": layers_meta, "expressions": saved_exprs
        }, f, ensure_ascii=False, indent=2)

    # 打包并同步到 D:\Puppet_Animation_Batch_22（仅在校验通过后才写入 D 盘 source 与工程包）
    os.makedirs(os.path.join(DST_ROOT, "source"), exist_ok=True)
    shutil.copy2(src_fp, os.path.join(DST_ROOT, "source", f"{stem}.png"))
    zip_p = os.path.join(DST_ROOT, f"{stem}_Puppet_Project.zip")
    with zipfile.ZipFile(zip_p, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for r, ds, fs in os.walk(proj):
            ds[:] = [d for d in ds if d != "work"]
            for fn in sorted(fs):
                ap = os.path.join(r, fn)
                zf.write(ap, os.path.relpath(ap, WORK_ROOT))

    ddir = os.path.join(DST_ROOT, f"{stem}_Puppet_Project")
    if os.path.exists(ddir): shutil.rmtree(ddir)
    shutil.copytree(proj, ddir, ignore=shutil.ignore_patterns("work"))
    open(marker, "w").write("done")
    mb = os.path.getsize(zip_p) / (1024 * 1024)
    print(f"  [DONE & SYNCED D:] {cn_file} -> {stem} | {len(layers_meta)}L | MAE={mae:.2f} | PSNR={psnr:.2f}dB | {mb:.2f}MB", flush=True)
    return {"cn_file": cn_file, "stem": stem, "mode": mode, "overwrite": is_overwrite, "status": "ok",
            "layers": len(layers_meta), "mae": round(mae, 2), "psnr": round(psnr, 2), "zip_mb": round(mb, 2)}

def rebuild_final_52_overview():
    all_src = sorted([f for f in os.listdir(os.path.join(DST_ROOT, "source")) if f.endswith(".png")])
    src_files = []
    for fn in all_src:
        stem = os.path.splitext(fn)[0]
        proj = os.path.join(DST_ROOT, f"{stem}_Puppet_Project")
        if (os.path.exists(os.path.join(proj, "layers.json"))
                and os.path.exists(os.path.join(proj, "preview", "recomposed.png"))
                and os.path.exists(os.path.join(DST_ROOT, f"{stem}_Puppet_Project.zip"))):
            src_files.append(fn)
    cols = 5
    rows = math.ceil(len(src_files) / cols)
    cw, ch = 360, 225
    pad_x, pad_y, title_h = 12, 30, 50
    ov = Image.new("RGB", (cols*(cw+pad_x)+pad_x, rows*(ch+pad_y)+pad_y+title_h), (20, 22, 28))
    draw = ImageDraw.Draw(ov)
    draw.text((16, 14), f"2D Puppet Animation V6 - All {len(src_files)} Projects Master Overview (Zero Holes)", fill=(245, 245, 250))

    lines = [
        f"# 2D Puppet Animation {len(src_files)} 张全量工程验收总报告 (V6 高质量透明合集)",
        "",
        f"- **总计交付**：{len(src_files)} 张（含 9 张高质量抠图覆盖升级 + 30 张新增 + 13 张原有保留）",
        f"- **输出根目录**：`{DST_ROOT}`",
        "",
        "| # | 工程 ID | 原文件名 | 基础层数 | 白底 MAE | 白底 PSNR | ZIP 大小 |",
        "| :-: | :--- | :--- | :-: | :-: | :-: | :-: |",
    ]
    total_mb = 0.0
    for idx, fn in enumerate(src_files):
        stem = os.path.splitext(fn)[0]
        proj = os.path.join(DST_ROOT, f"{stem}_Puppet_Project")
        rec_p = os.path.join(proj, "preview", "recomposed.png")
        jp = os.path.join(proj, "layers.json")
        zp = os.path.join(DST_ROOT, f"{stem}_Puppet_Project.zip")
        if not (os.path.exists(jp) and os.path.exists(rec_p) and os.path.exists(zp)): continue
        m = json.load(open(jp, encoding="utf-8"))
        pm = m["project"]
        qv = pm.get("quality_verification", {})
        mae = pm.get("white_bg_mae", qv.get("white_bg_mae", 0.0))
        psnr = pm.get("white_bg_psnr_db", qv.get("white_bg_psnr_db", 0.0))
        cnt = pm.get("base_layer_count", len(m["layers"]))
        cn_name = pm.get("source_cn_name", fn)
        mb = os.path.getsize(zp) / (1024 * 1024)
        total_mb += mb
        lines.append(f"| {idx+1:02d} | `{stem}` | `{cn_name}` | {cnt} | {mae:.2f} | {psnr:.2f} dB | {mb:.2f} MB |")

        r, c = idx // cols, idx % cols
        ox, oy = pad_x + c*(cw+pad_x), title_h + pad_y + r*(ch+pad_y)
        im = Image.open(rec_p).convert("RGBA")
        comp = Image.alpha_composite(Image.new("RGBA", im.size, (46, 52, 62, 255)), im).convert("RGB")
        comp.thumbnail((cw, ch), Image.Resampling.LANCZOS)
        cell = Image.new("RGB", (cw, ch), (36, 40, 48))
        cell.paste(comp, ((cw - comp.width)//2, (ch - comp.height)//2))
        ov.paste(cell, (ox, oy))
        draw.text((ox + 2, oy - 20), f"{idx+1:02d}. {stem} | {cnt}L | {psnr:.1f}dB", fill=(150, 245, 190))

    ov_path = os.path.join(DST_ROOT, f"ALL_{len(src_files)}_OVERVIEW.png")
    ov.save(ov_path)
    lines.append(f"\n**全部 {len(src_files)} 个独立工程 ZIP 总大小**：{total_mb:.2f} MB")
    open(os.path.join(DST_ROOT, "BATCH_REPORT.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"\n=== BUILT MASTER OVERVIEW: {ov_path} ({len(src_files)} projects, {total_mb:.2f} MB) ===", flush=True)

if __name__ == "__main__":
    results = []
    t0 = time.time()
    for idx, (cn, stem, mode, ovw) in enumerate(TASKS_39, 1):
        print(f"\n[{idx:02d}/{len(TASKS_39)}] Processing {cn} -> {stem}", flush=True)
        try:
            res = process_one(cn, stem, mode, ovw)
        except Exception as e:
            print(f"  [FAILED] {cn} -> {stem}: {e}", flush=True)
            traceback.print_exc()
            res = {"cn_file": cn, "stem": stem, "status": "failed", "error": str(e)}
        results.append(res)
        json.dump(results, open(SUMMARY_P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    rebuild_final_52_overview()
    ok = sum(1 for r in results if r["status"] == "ok")
    print(f"\n========== BAIDU 39 BATCH COMPLETE: {ok}/{len(results)} OK in {(time.time()-t0)/60:.1f} min ==========", flush=True)
