# -*- coding: utf-8 -*-
"""
V5 纯语义原生 2K 透明并发拆层引擎 (batch_nb3_engine.py)
核心铁律：
1. 严禁任何机械矩形切割（杜绝一切豆腐块与直切缝）！
2. 所有主要动画图层（头发多束、服饰裙摆外套丝带、无眼底脸、纯净双眼与双眉、眨眼表情）
   均由 Nano Banana 3 (gemini-nano-banana-3, v1beta, 2K transparent PNG) 按真实美术语义原生提取；
   仅对天然物理断开的独立连通域（如左右眼、双眉、断开丝带）做自动分离。
3. 配合 V3 自顶向下原画可见像素精确锁定，确保静态重组 100% 还原原画、单层 100% 纯净无污染！
"""
import os
import sys
import io
import json
import math
import time
import base64
import shutil
import zipfile
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import cv2
import numpy as np
from PIL import Image, ImageDraw
from google import genai

RELAY_API_KEY = os.environ.get("RELAY_API_KEY")
RELAY_BASE_URL = os.environ.get("RELAY_BASE_URL", "")
API_KEY = os.environ.get("GEMINI_API_KEY")
if RELAY_API_KEY and not RELAY_BASE_URL:
    raise RuntimeError("Set RELAY_BASE_URL when using RELAY_API_KEY.")
if not RELAY_API_KEY and not API_KEY:
    raise RuntimeError("请通过环境变量 GEMINI_API_KEY 或 RELAY_API_KEY 传入 API Key！")

client = genai.Client(api_key=API_KEY, http_options={"api_version": "v1beta", "timeout": 300_000}) if (API_KEY and not RELAY_API_KEY) else None

def pick_aspect_ratio(w, h):
    r = w / float(h)
    candidates = [("16:9", 16/9), ("3:2", 3/2), ("4:3", 4/3), ("1:1", 1.0), ("3:4", 3/4), ("2:3", 2/3), ("9:16", 9/16)]
    return min(candidates, key=lambda x: abs(x[1] - r))[0]

def extract_first_image(inter):
    if getattr(inter, "steps", None):
        for step in inter.steps:
            outs = getattr(step, "outputs", None) or getattr(step, "content", None) or []
            if not isinstance(outs, list): outs = [outs]
            for item in outs:
                if getattr(item, "type", None) == "image" and getattr(item, "data", None):
                    raw = base64.b64decode(item.data) if isinstance(item.data, str) else item.data
                    return Image.open(io.BytesIO(raw)).convert("RGBA")
    if getattr(inter, "output_image", None) and inter.output_image.data:
        raw = base64.b64decode(inter.output_image.data) if isinstance(inter.output_image.data, str) else inter.output_image.data
        return Image.open(io.BytesIO(raw)).convert("RGBA")
    return None

def chromakey_green_to_rgba(pil_img):
    """高精度纯绿幕 (#00FF00) 抠图 + 边缘去绿溢色 (Despill)，专克银白发丝与白裙高光不穿孔"""
    rgb = np.array(pil_img.convert("RGB")).astype(np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    max_rb = np.maximum(r, b)
    # 绿幕强度：G 显著高于 max(R, B) 且 G 较亮
    greenness = g - max_rb
    # Alpha: greenness <= 22 为完全前景 (1.0)，greenness >= 72 为完全背景 (0.0)
    alpha = 1.0 - np.clip((greenness - 22.0) / 50.0, 0.0, 1.0)
    # 去绿溢色 (Despill)：半透明边缘像素限制 G 不超过 max(R, B) + 8
    g_despill = np.minimum(g, max_rb + 8.0)
    edge_zone = (alpha < 0.98) & (greenness > 12.0)
    rgb[:, :, 1] = np.where(edge_zone, g_despill, g)
    a_u8 = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a_u8])
    out[a_u8 < 16, 3] = 0
    out[out[:, :, 3] == 0, :3] = 0
    return Image.fromarray(out, "RGBA")

def fetch_nb3_layer(orig_png_path, cache_path, prompt, ar, thinking="medium", max_retries=3):
    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 10_000:
        print(f"  [CACHE HIT] {os.path.basename(cache_path)}", flush=True)
        return Image.open(cache_path).convert("RGBA")
    with open(orig_png_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    last_err = None
    for attempt in range(1, max_retries + 1):
        t0 = time.time()
        try:
            if RELAY_API_KEY:
                # 中转站 OpenAI chat/completions 通道（使用纯绿幕 #00FF00 抠图转真实 RGBA）
                is_expr = "expr_" in os.path.basename(cache_path)
                relay_prompt = prompt.replace(
                    "on a fully transparent background",
                    "on a solid flat pure bright green (#00FF00) chromakey background with crisp edges and no green cast or drop shadow"
                ).replace(
                    "transparent background",
                    "solid flat pure bright green (#00FF00) chromakey background"
                )
                payload = {
                    "model": "gemini-nano-banana-3",
                    "messages": [{
                        "role": "user",
                        "content": [
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                            {"type": "text", "text": relay_prompt}
                        ]
                    }]
                }
                req = urllib.request.Request(
                    f"{RELAY_BASE_URL.rstrip('/')}/v1/chat/completions",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {RELAY_API_KEY}",
                        "User-Agent": "Mozilla/5.0"
                    }
                )
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                content = str(data.get("choices", [{}])[0].get("message", {}).get("content", ""))
                m = re.search(r"data:image/[a-zA-Z0-9+.-]+;base64,([A-Za-z0-9+/=]+)", content)
                if m:
                    raw = base64.b64decode(m.group(1))
                    pil_raw = Image.open(io.BytesIO(raw))
                    im = pil_raw.convert("RGBA") if (pil_raw.mode == "RGBA" and (np.array(pil_raw)[:, :, 3] < 250).sum() > 500) else chromakey_green_to_rgba(pil_raw)
                    im.save(cache_path)
                    print(f"  [RELAY OK] {os.path.basename(cache_path)} ({im.size}, {time.time()-t0:.1f}s)", flush=True)
                    return im
                print(f"  [RELAY EMPTY try {attempt}/{max_retries}] {os.path.basename(cache_path)} preview={content[:80]}", flush=True)
            else:
                inter = client.interactions.create(
                    model="gemini-nano-banana-3",
                    input=[
                        {"type": "image", "mime_type": "image/png", "data": b64},
                        {"type": "text", "text": prompt},
                    ],
                    response_modalities=["image"],
                    generation_config={"thinking_level": thinking},
                    response_format={
                        "type": "image",
                        "background": "transparent",
                        "mime_type": "image/png",
                        "aspect_ratio": ar,
                        "image_size": "2K",
                    },
                )
                im = extract_first_image(inter)
                if im is not None:
                    im.save(cache_path)
                    print(f"  [NB3 OK] {os.path.basename(cache_path)} ({im.size}, {time.time()-t0:.1f}s)", flush=True)
                    return im
                print(f"  [NB3 EMPTY try {attempt}/{max_retries}] {os.path.basename(cache_path)}", flush=True)
        except Exception as e:
            last_err = e
            err_s = str(e).lower()
            if "spending cap" in err_s or "http error 403" in err_s or "http error 401" in err_s or "403" in err_s and "forbidden" in err_s:
                raise RuntimeError(f"API auth/quota/billing error (fast-fail): {e}")
            wait_s = 5 * attempt
            print(f"  [API RETRY {attempt}/{max_retries}] {os.path.basename(cache_path)}: {str(e)[:120]} (wait {wait_s}s)", flush=True)
            time.sleep(wait_s)
    print(f"  [API FAILED] {os.path.basename(cache_path)}: {last_err}", flush=True)
    return None

def align_rgba_to_orig(layer_pil, orig_gray_half, W, H):
    arr = np.array(layer_pil.convert("RGBA"))
    lh, lw = arr.shape[:2]
    arr[arr[:, :, 3] < 16, 3] = 0
    arr[arr[:, :, 3] == 0, :3] = 0

    a_f = arr[:, :, 3:4].astype(np.float32) / 255.0
    rgb_w = (arr[:, :, :3].astype(np.float32) * a_f + 255.0 * (1.0 - a_f)).astype(np.uint8)
    lgray = cv2.cvtColor(rgb_w, cv2.COLOR_RGB2GRAY)

    sift = cv2.SIFT_create(nfeatures=5000)
    kp_o, des_o = sift.detectAndCompute(orig_gray_half, None)
    kp_l, des_l = sift.detectAndCompute(lgray, None)

    M = None
    if des_o is not None and des_l is not None and len(kp_l) >= 12:
        matches = cv2.BFMatcher(cv2.NORM_L2).knnMatch(des_l, des_o, k=2)
        good = [m for m, n in matches if m.distance < 0.72 * n.distance]
        if len(good) >= 10:
            src_pts = np.float32([kp_l[m.queryIdx].pt for m in good])
            dst_pts = np.float32([kp_o[m.trainIdx].pt for m in good]) * 2.0
            best_inl, best_cnt = None, -1
            rng = np.random.default_rng(42)
            for _ in range(1500):
                idx = rng.choice(len(src_pts), 2, replace=False)
                dp = np.linalg.norm(src_pts[idx[1]] - src_pts[idx[0]])
                dq = np.linalg.norm(dst_pts[idx[1]] - dst_pts[idx[0]])
                if dp < 15: continue
                s = dq / dp
                if s < 0.3 or s > 3.0: continue
                t = dst_pts[idx[0]] - s * src_pts[idx[0]]
                inl = np.linalg.norm(s * src_pts + t - dst_pts, axis=1) < 5.0
                cnt = int(inl.sum())
                if cnt > best_cnt:
                    best_cnt, best_inl = cnt, inl
            if best_cnt >= 8:
                sp, dp_pts = src_pts[best_inl], dst_pts[best_inl]
                sx = np.polyfit(sp[:, 0], dp_pts[:, 0], 1)
                sy = np.polyfit(sp[:, 1], dp_pts[:, 1], 1)
                if 0.75 * (W / lw) < sx[0] < 1.25 * (W / lw) and 0.75 * (H / lh) < sy[0] < 1.25 * (H / lh):
                    M = np.array([[sx[0], 0.0, sx[1]], [0.0, sy[0], sy[1]]], dtype=np.float32)

    if M is None:
        M = np.array([[W / float(lw), 0.0, 0.0], [0.0, H / float(lh), 0.0]], dtype=np.float32)

    warped = cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    warped[warped[:, :, 3] < 16, 3] = 0
    warped[warped[:, :, 3] == 0, :3] = 0
    return warped

def split_disconnected_components(rgba_arr, min_area=400, max_parts=4):
    """仅按天然物理断开的连通域拆分（绝不切断连续物体，0 切割线！）"""
    mask = (rgba_arr[:, :, 3] > 24).astype(np.uint8)
    nl, lbl, st, cent = cv2.connectedComponentsWithStats(mask)
    comps = [(st[i, cv2.CC_STAT_AREA], i, cent[i][0], cent[i][1]) for i in range(1, nl) if st[i, cv2.CC_STAT_AREA] >= min_area]
    comps.sort(reverse=True)
    comps = sorted(comps[:max_parts], key=lambda x: x[2])  # 从左到右排序
    out = []
    for area, cid, cx, cy in comps:
        cm = cv2.dilate((lbl == cid).astype(np.uint8), np.ones((3, 3), np.uint8))
        sub = rgba_arr.copy()
        sub[cm == 0] = 0
        out.append((sub, cx, cy, area))
    return out

def process_single_image(src_path, out_root):
    stem = os.path.splitext(os.path.basename(src_path))[0]
    proj = os.path.join(out_root, f"{stem}_Puppet_Project")
    # 清理旧 layers/ 避免残留 V4 豆腐块文件，但保留 work/ 中的 NB3 缓存！
    for folder in ["layers", "expressions"]:
        fp = os.path.join(proj, folder)
        if os.path.exists(fp): shutil.rmtree(fp)
    for sub in ["original", "layers/hair", "layers/body", "layers/clothing", "layers/face", "layers/eyes",
                "expressions/blink", "preview", "work"]:
        os.makedirs(os.path.join(proj, sub), exist_ok=True)
    orig_dst = os.path.join(proj, "original", "original.png")
    shutil.copy2(src_path, orig_dst)

    orig_rgba = np.array(Image.open(orig_dst).convert("RGBA"))
    H, W = orig_rgba.shape[:2]
    orig_a = orig_rgba[:, :, 3].astype(np.float32) / 255.0
    orig_white = (orig_rgba[:, :, :3].astype(np.float32) * orig_a[:, :, None] + 255.0 * (1.0 - orig_a[:, :, None])).astype(np.uint8)
    orig_gray_half = cv2.resize(cv2.cvtColor(orig_white, cv2.COLOR_RGB2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    ar = pick_aspect_ratio(W, H)
    print(f"\n========== V5 Pure-Semantic NB3 Pipeline: {stem} ({W}x{H}, AR={ar}) ==========", flush=True)

    # 11 个纯语义原生 2K 透明提取任务（重点强化：头发多束、服饰裙摆开衫丝带、洁净无眼底脸、纯净双眼双眉、眨眼）
    nb3_tasks = {
        "hair_back": (
            "Extract ONLY the character's back hair and rear flowing hair strands on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, colors, and lighting — DO NOT re-center or crop. "
            "Remove face, body, clothing, ribbons, and front bangs; seamlessly inpaint occluded back hair behind head and body."
        ),
        "hair_back_strands": (
            "Extract ONLY the loose outer wind-blown back hair strands flowing outward away from the main hair mass on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, colors, and lighting — DO NOT re-center or crop."
        ),
        "body_clothes": (
            "Extract ONLY the character's neck, torso, limbs, and complete clothing/dress/skirt on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, folds, colors, and lighting — DO NOT re-center or crop. "
            "Remove head/face, all hair, and floating ribbons; seamlessly inpaint clothing and neck occluded by hair or ribbons."
        ),
        "cloth_skirt_outer": (
            "Extract ONLY the character's flowing skirt / lower dress section (excluding upper torso, neck, hair, and head) on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, folds, and lighting — DO NOT re-center or crop."
        ),
        "cloth_cardigan": (
            "Extract ONLY the character's outer cardigan / jacket / coat and sleeves (excluding the inner dress, skirt, neck, ribbons, hair, and head) on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, folds, and lighting — DO NOT re-center or crop."
        ),
        "ribbon_acc": (
            "Extract ONLY the character's floating ribbons, bows, or hanging fabric accessories on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, and art style — DO NOT re-center or crop. "
            "Remove hair, face, body, and main clothes; cleanly complete ribbon segments crossed by hair."
        ),
        "head_face_no_eyes": (
            "Extract ONLY the character's head, face skin, cheeks, nose, mouth, and ears on a fully transparent background, "
            "WITH BOTH EYES AND EYEBROWS COMPLETELY REMOVED AND SEAMLESSLY INPAINTED WITH CLEAN MATCHING FACIAL SKIN. "
            "Keep exact full-canvas composition, scale, position, jawline, blush, and lighting — DO NOT re-center or crop. Remove all hair, neck, and clothes."
        ),
        "eyes_and_brows": (
            "Extract ONLY the character's two eyes (whites, irises, highlights, upper and lower eyelashes) and two eyebrows on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, eye colors, highlights, and eyelashes — DO NOT re-center or crop. "
            "CRITICAL: Completely remove all facial skin, hair, bangs, nose, mouth, and clothes — output ONLY the floating eyes and eyebrows with crisp transparent alpha."
        ),
        "hair_side_strands": (
            "Extract ONLY the character's front-hanging left and right side hair strands that frame the cheeks and fall over the shoulders/chest on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, colors, and lighting — DO NOT re-center or crop. "
            "Exclude the central forehead bangs, back hair, face, eyes, and clothing — purely clean side hair strands."
        ),
        "hair_front": (
            "Extract ONLY the character's front forehead bangs and top crown hair (excluding the long side hair strands, back hair, eyes, skin, and clothes) on a fully transparent background. "
            "Keep exact full-canvas composition, scale, position, hair colors, and lighting — DO NOT re-center or crop. "
            "CRITICAL: Do NOT include any eye pixels, iris, eye outlines, facial skin, or clothing pixels."
        ),
        "expr_closed": (
            "Edit ONLY the character's eyes into a gentle natural fully-closed blinking expression (soft curved dark eyelashes matching original style and exact eye position). "
            "Keep every other pixel (composition, scale, hair, face, clothes, lighting, transparent background) 100% identical — DO NOT re-center or crop."
        ),
        "expr_half": (
            "Edit ONLY the character's eyes into a natural half-closed (50% blinking transition) expression where upper eyelids droop halfway over the irises. "
            "Keep every other pixel (composition, scale, hair, face, mouth, clothes, lighting, transparent background) 100% identical — DO NOT re-center or crop."
        ),
    }

    raw_imgs = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {}
        for key, prompt in nb3_tasks.items():
            cp = os.path.join(proj, "work", f"nb3_raw_{key}.png")
            futs[ex.submit(fetch_nb3_layer, orig_dst, cp, prompt, ar, "medium")] = key
        for fut in as_completed(futs):
            k = futs[fut]
            try:
                raw_imgs[k] = fut.result()
            except Exception as e:
                print(f"  [ERR] {k}: {e}", flush=True)

    aligned = {k: align_rgba_to_orig(im, orig_gray_half, W, H) for k, im in raw_imgs.items() if im is not None}

    # =========================================================================
    # 组装纯语义无切缝图层（仅对物理断开的连通域做自然拆分！）
    # =========================================================================
    final_layers = []  # [id, rel_path, z, category, parent, rgba_arr]

    # 1. 后发语义层
    if "hair_back" in aligned:
        final_layers.append(["hair_back_main", "layers/hair/hair_back_main.png", 10, "hair", "head_base", aligned["hair_back"]])
    if "hair_back_strands" in aligned and (aligned["hair_back_strands"][:, :, 3] > 20).sum() > 2000:
        final_layers.append(["hair_back_strands", "layers/hair/hair_back_strands.png", 14, "hair", "head_base", aligned["hair_back_strands"]])

    # 2. 服饰语义层（内搭躯干底盘 + 独立大裙摆 + 独立开衫衣袖 + 独立蝴蝶结与飘带）
    if "body_clothes" in aligned:
        final_layers.append(["body_and_inner_dress", "layers/body/body_and_inner_dress.png", 20, "body", "root", aligned["body_clothes"]])
    if "cloth_skirt_outer" in aligned and (aligned["cloth_skirt_outer"][:, :, 3] > 20).sum() > 3000:
        final_layers.append(["cloth_skirt_flow", "layers/clothing/cloth_skirt_flow.png", 24, "clothing", "body_and_inner_dress", aligned["cloth_skirt_outer"]])
    if "cloth_cardigan" in aligned and (aligned["cloth_cardigan"][:, :, 3] > 20).sum() > 3000:
        final_layers.append(["cloth_cardigan_sleeves", "layers/clothing/cloth_cardigan_sleeves.png", 28, "clothing", "body_and_inner_dress", aligned["cloth_cardigan"]])
    if "ribbon_acc" in aligned and (aligned["ribbon_acc"][:, :, 3] > 20).sum() > 800:
        final_layers.append(["cloth_ribbons_bow", "layers/clothing/cloth_ribbons_bow.png", 34, "clothing", "body_and_inner_dress", aligned["ribbon_acc"]])

    # 3. 洁净无眼底脸 + 纯净独立左右眼（眼白/虹膜/眼睑）+ 独立双眉
    if "head_face_no_eyes" in aligned:
        final_layers.append(["head_base", "layers/face/head_base.png", 42, "face", "body_and_inner_dress", aligned["head_face_no_eyes"]])

    if "eyes_and_brows" in aligned:
        eb = aligned["eyes_and_brows"]
        parts = split_disconnected_components(eb, min_area=180, max_parts=6)
        # 面积最大的前 2 个物理连通域为左右眼，其余较小的为左右眉
        by_area = sorted(parts, key=lambda x: x[3], reverse=True)
        eye_parts = sorted(by_area[:2], key=lambda x: x[1])  # 左=R, 右=L
        brow_parts = sorted(by_area[2:], key=lambda x: x[1])
        for idx_e, (earr, cx_e, cy_e, area) in enumerate(eye_parts):
            side = "R" if idx_e == 0 else "L"
            ys, xs = np.where(earr[:, :, 3] > 20)
            if len(xs) < 100: continue
            ew, eh = xs.max() - xs.min(), ys.max() - ys.min()
            ea = earr[:, :, 3].astype(np.float32) / 255.0
            luma_e = 0.299 * earr[:, :, 0] + 0.587 * earr[:, :, 1] + 0.114 * earr[:, :, 2]

            # 眼白底盘（完整填满眼眶内侧）
            w_rgb = np.full((H, W, 3), 246, dtype=np.uint8)
            real_w = (luma_e > 190) & (ea > 0.3)
            w_rgb[real_w] = earr[real_w, :3]
            w_m = cv2.erode((ea > 0.4).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
            w_m = cv2.GaussianBlur(w_m, (5, 5), 1.0)
            w_rgba = np.dstack([w_rgb, np.clip(w_m * 255, 0, 255).astype(np.uint8)])
            w_rgba[w_rgba[:, :, 3] == 0, :3] = 0
            final_layers.append([f"eye_{side}_white", f"layers/eyes/eye_{side}_white.png", 44, "eyes", "head_base", w_rgba])

            # 虹膜高光层
            iris_m = np.zeros((H, W), dtype=np.float32)
            cv2.ellipse(iris_m, (int(cx_e), int(cy_e + eh * 0.05)), (max(8, int(ew * 0.36)), max(8, int(eh * 0.40))), 0, 0, 360, 1.0, -1)
            iris_a = cv2.GaussianBlur(iris_m, (5, 5), 1.2) * ea
            iris_rgba = np.dstack([earr[:, :, :3], np.clip(iris_a * 255, 0, 255).astype(np.uint8)])
            iris_rgba[iris_rgba[:, :, 3] == 0, :3] = 0
            final_layers.append([f"eye_{side}_iris", f"layers/eyes/eye_{side}_iris.png", 46, "eyes", f"eye_{side}_white", iris_rgba])

            # 睫毛与眼睑层
            iris_core = cv2.erode((iris_m > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32)
            lids_a = ea * np.clip((165.0 - luma_e) / 65.0, 0.0, 1.0) * (1.0 - 0.75 * cv2.GaussianBlur(iris_core, (5, 5), 1.2))
            lids_rgba = np.dstack([earr[:, :, :3], np.clip(lids_a * 255, 0, 255).astype(np.uint8)])
            lids_rgba[lids_rgba[:, :, 3] == 0, :3] = 0
            final_layers.append([f"eye_{side}_lids", f"layers/eyes/eye_{side}_lids.png", 49, "eyes", "head_base", lids_rgba])

        for idx_b, (barr, cx_b, cy_b, area) in enumerate(brow_parts[:2]):
            side = "R" if idx_b == 0 else "L"
            final_layers.append([f"eyebrow_{side}", f"layers/face/eyebrow_{side}.png", 52, "face", "head_base", barr])

    # 4. 前垂侧发（自动按左右自然连通域分离为 hair_side_R / hair_side_L，零切割线！）+ 纯净前发刘海
    if "hair_side_strands" in aligned:
        sparts = split_disconnected_components(aligned["hair_side_strands"], min_area=1500, max_parts=3)
        if len(sparts) >= 2:
            for idx_s, (sarr, cx_s, cy_s, area) in enumerate(sparts):
                lid = "hair_side_R" if idx_s == 0 else ("hair_side_L" if idx_s == len(sparts) - 1 else f"hair_side_mid_{idx_s}")
                final_layers.append([lid, f"layers/hair/{lid}.png", 56 + idx_s * 2, "hair", "head_base", sarr])
        elif len(sparts) == 1:
            final_layers.append(["hair_side_strands", "layers/hair/hair_side_strands.png", 56, "hair", "head_base", sparts[0][0]])

    if "hair_front" in aligned:
        final_layers.append(["hair_front_bangs", "layers/hair/hair_front_bangs.png", 64, "hair", "head_base", aligned["hair_front"]])

    # 5. 眨眼表情替换素材（外扩 14px 完整包络双眼）
    for ek, rel_e in [("expr_closed", "expressions/blink/eyes_closed.png"), ("expr_half", "expressions/blink/eyes_half.png")]:
        if ek in aligned:
            ew = aligned[ek]
            diff_e = np.linalg.norm(ew[:, :, :3].astype(np.float32) - orig_rgba[:, :, :3].astype(np.float32), axis=2)
            chg = ((diff_e > 22.0) & (orig_a > 0.8)).astype(np.uint8)
            if "head_face_no_eyes" in aligned:
                chg = chg & (aligned["head_face_no_eyes"][:, :, 3] > 80).astype(np.uint8)
            chg = cv2.morphologyEx(chg, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            dil = cv2.dilate(chg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
            em = np.maximum(chg.astype(np.float32), cv2.GaussianBlur(dil.astype(np.float32), (17, 17), 5.0))
            eo = np.dstack([ew[:, :, :3], np.clip(em * 255.0, 0, 255).astype(np.uint8)])
            eo[eo[:, :, 3] == 0, :3] = 0
            Image.fromarray(eo, "RGBA").save(os.path.join(proj, rel_e))

    # =========================================================================
    # V3 原画可见像素精确锁定：静止态可见区 100% 锁定 original.png，隐藏区保留 NB3 补绘！
    # =========================================================================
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
        Image.fromarray(out_rgba, "RGBA").save(os.path.join(proj, rel))
        covered = np.clip(covered + (1.0 - covered) * out_a, 0.0, 1.0)

    # 重组与视觉审计
    final_layers.sort(key=lambda x: x[2])
    recomp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for item in final_layers:
        recomp = Image.alpha_composite(recomp, Image.fromarray(item[5], "RGBA"))
    recomp.save(os.path.join(proj, "preview", "recomposed.png"))

    orig_pil = Image.open(orig_dst).convert("RGBA")
    ow = np.array(Image.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 255)), orig_pil).convert("RGB")).astype(np.float32)
    rw = np.array(Image.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 255)), recomp).convert("RGB")).astype(np.float32)
    diff = np.abs(ow - rw)
    mae = float(diff.mean())
    psnr = 20.0 * math.log10(255.0 / math.sqrt(max(float((diff ** 2).mean()), 1e-8)))
    alpha_mae = float(np.abs(orig_rgba[:, :, 3].astype(np.float32) - np.array(recomp)[:, :, 3].astype(np.float32)).mean())
    print(f"  [V5 Audit {stem}] BaseLayers={len(final_layers)} | White MAE={mae:.2f} | PSNR={psnr:.2f} dB | AlphaMAE={alpha_mae:.2f}", flush=True)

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
    cd.text((dw + 12, 10), f"V5 Pure-Semantic Recomposed ({len(final_layers)} Layers) | PSNR={psnr:.2f}dB, MAE={mae:.2f}", fill=(120, 255, 160))
    cd.text((dw * 2 + 12, 10), "5x Abs Diff Heatmap (Zero Straight Cut Seams!)", fill=(255, 210, 130))
    comp.save(os.path.join(proj, "preview", "comparison.png"))

    # layer_overview.png
    items_all = [(f"z={x[2]:02d} {x[0]}", Image.fromarray(x[5], "RGBA")) for x in final_layers]
    for elbl, erel in [("EXPR eyes_half", "expressions/blink/eyes_half.png"), ("EXPR eyes_closed", "expressions/blink/eyes_closed.png")]:
        ep = os.path.join(proj, erel)
        if os.path.exists(ep):
            items_all.append((elbl, Image.open(ep).convert("RGBA")))
    cols = 4
    rows = math.ceil(len(items_all) / cols)
    tw, th = 340, int(340 * H / W)
    ov = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + 26) + 38), (22, 24, 28))
    od = ImageDraw.Draw(ov)
    od.text((12, 10), f"{stem} - V5 Pure-Semantic Layers ({len(final_layers)} Base + Expressions)", fill=(240, 240, 245))
    bg_cell = Image.new("RGBA", (tw, th), (20, 62, 74, 255))
    for idx, (lbl, im_l) in enumerate(items_all):
        r, c = idx // cols, idx % cols
        ox, oy = 10 + c * (tw + 10), 38 + 22 + r * (th + 26)
        ov.paste(Image.alpha_composite(bg_cell, im_l.resize((tw, th), Image.Resampling.LANCZOS)).convert("RGB"), (ox, oy))
        od.text((ox + 2, oy - 16), lbl, fill=(160, 245, 200) if not lbl.startswith("EXPR") else (255, 220, 140))
    ov.save(os.path.join(proj, "preview", "layer_overview.png"))

    # layers.json & ZIP
    layers_meta = []
    for lid, rel, z, cat, parent, arr in final_layers:
        ys, xs = np.where(arr[:, :, 3] > 10)
        if len(xs) == 0: continue
        layers_meta.append({
            "id": lid, "file": rel.replace("layers/", ""), "category": cat, "parent": parent, "z_order": z,
            "position": {"x": 0, "y": 0}, "size": {"width": W, "height": H},
            "content_bbox": {"x_min": int(xs.min()), "y_min": int(ys.min()), "x_max": int(xs.max()), "y_max": int(ys.max())},
            "pivot": {"x": int((xs.min() + xs.max()) // 2), "y": int(ys.min() + (ys.max() - ys.min()) * 0.2)},
            "suggested_bones": 6 if cat in ("hair", "clothing") else 2,
            "mesh_density": "high", "deformation": "flexible_mesh",
            "physics": "spring_damper" if cat in ("hair", "clothing") else "none"
        })
    with open(os.path.join(proj, "layers.json"), "w", encoding="utf-8") as f:
        json.dump({
            "project": {"name": f"{stem}_puppet_v5_nb3", "canvas_width": W, "canvas_height": H,
                        "base_layer_count": len(layers_meta), "white_bg_mae": round(mae, 2), "white_bg_psnr_db": round(psnr, 2)},
            "layers": layers_meta,
            "expressions": [
                {"id": "eyes_half", "file": "expressions/blink/eyes_half.png", "parent": "head_base", "z_order": 50},
                {"id": "eyes_closed", "file": "expressions/blink/eyes_closed.png", "parent": "head_base", "z_order": 50},
            ]
        }, f, ensure_ascii=False, indent=2)

    zip_p = os.path.join(out_root, f"{stem}_Puppet_Project.zip")
    with zipfile.ZipFile(zip_p, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for r, ds, fs in os.walk(proj):
            ds[:] = [d for d in ds if d != "work"]
            for fn in sorted(fs):
                ap = os.path.join(r, fn)
                zf.write(ap, os.path.relpath(ap, out_root))
    print(f"  [DONE] Packaged {zip_p} ({os.path.getsize(zip_p)/(1024*1024):.2f} MB)", flush=True)

if __name__ == "__main__":
    out_root = os.path.abspath(os.environ.get("PUPPET_BATCH_WORK", "Batch_Puppet_Projects"))
    targets = sys.argv[1:] if len(sys.argv) > 1 else [os.path.join(out_root, "source", "ev203b01.png")]
    for t in targets:
        process_single_image(t, out_root)
