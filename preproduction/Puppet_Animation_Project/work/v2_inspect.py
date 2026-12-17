# -*- coding: utf-8 -*-
"""
V2 严格美术级多维质量验收脚本 (v2_inspect.py)
覆盖用户全部验收要求：
1. 静止态重组与分区域像素误差分析（眼睛、面部、头发、服饰、全图）
2. 黑色 / 白色 / 透明棋盘格三背景边缘与接缝检查图
3. 眼睛、面部、发丝、服饰四大区域 4 倍局部放大并排对比图
4. 独立图层位移与遮挡测试图（验证绝非覆盖原图作弊）
5. 全部 38 张图层总览图
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
ORIG_PATH = os.path.join(BASE, "original", "original.png")

LAYER_ORDER = [
    # 后发 (5层)
    (5,  "layers/hair/hair_back_far_L.png"),
    (8,  "layers/hair/hair_back_mid_L.png"),
    (10, "layers/hair/hair_back_main.png"),
    (14, "layers/hair/hair_back_R_outer.png"),
    (16, "layers/hair/hair_back_top_wisp.png"),
    # 身体与服饰 (8层)
    (20, "layers/body/neck.png"),
    (22, "layers/clothing/cloth_inner_dress.png"),
    (24, "layers/clothing/cloth_arm_R.png"),
    (28, "layers/clothing/cloth_cardigan_R.png"),
    (30, "layers/clothing/cloth_cardigan_L.png"),
    (34, "layers/clothing/cloth_ribbon_R.png"),
    (36, "layers/clothing/cloth_ribbon_L.png"),
    (38, "layers/clothing/cloth_ribbon_bow.png"),
    # 头部、双耳、五官 (12层)
    (40, "layers/face/ear_R.png"),
    (41, "layers/face/ear_L.png"),
    (42, "layers/face/head_base.png"),
    (44, "layers/eyes/eye_R_white.png"),
    (44, "layers/eyes/eye_L_white.png"),
    (46, "layers/eyes/eye_R_iris.png"),
    (46, "layers/eyes/eye_L_iris.png"),
    (50, "layers/eyes/eye_R_lids.png"),
    (50, "layers/eyes/eye_L_lids.png"),
    (52, "layers/face/mouth_base.png"),
    (54, "layers/face/eyebrow_R.png"),
    (54, "layers/face/eyebrow_L.png"),
    # 前发、侧发、刘海 (7层)
    (58, "layers/hair/hair_top_crown.png"),
    (60, "layers/hair/hair_side_R_outer.png"),
    (62, "layers/hair/hair_side_R_inner.png"),
    (64, "layers/hair/hair_side_L_main.png"),
    (66, "layers/hair/hair_front_R.png"),
    (68, "layers/hair/hair_front_center.png"),
    (70, "layers/hair/hair_front_L.png"),
]

EXPR_FILES = [
    "expressions/blink/eye_R_half.png",
    "expressions/blink/eye_L_half.png",
    "expressions/blink/eye_R_closed.png",
    "expressions/blink/eye_L_closed.png",
    "expressions/other/mouth_closed.png",
    "expressions/other/mouth_smile.png",
]

orig = Image.open(ORIG_PATH).convert("RGBA")
W, H = orig.size

# 1. 重组全部 32 个基础图层
recomp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for z, rel in LAYER_ORDER:
    im = Image.open(os.path.join(BASE, rel)).convert("RGBA")
    recomp = Image.alpha_composite(recomp, im)

recomp.save(os.path.join(BASE, "preview", "recomposed.png"))

def comp_on(im_rgba, bg_color):
    bg = Image.new("RGBA", im_rgba.size, bg_color + (255,))
    return np.array(Image.alpha_composite(bg, im_rgba).convert("RGB"))

orig_w = comp_on(orig, (255, 255, 255)).astype(np.float32)
rec_w  = comp_on(recomp, (255, 255, 255)).astype(np.float32)
orig_b = comp_on(orig, (0, 0, 0)).astype(np.float32)
rec_b  = comp_on(recomp, (0, 0, 0)).astype(np.float32)

orig_arr = np.array(orig).astype(np.float32)
rec_arr  = np.array(recomp).astype(np.float32)

def metrics(a, b, mask=None):
    d = np.abs(a - b)
    if mask is not None:
        d = d[mask]
    mae = float(d.mean())
    mse = float((d ** 2).mean())
    psnr = 20.0 * math.log10(255.0 / math.sqrt(max(mse, 1e-8)))
    return mae, psnr

# 分区域精确指标
zones = {
    "Full Canvas (White BG)": None,
    "Full Canvas (Black BG)": "BLACK",
    "Eyes Region (530..720, 155..305)": (530, 155, 720, 305),
    "Face & Chin (515..735, 130..335)": (515, 130, 735, 335),
    "Clothing & Ribbons (110..660, 300..640)": (110, 300, 660, 640),
    "Hair Top & Sides (350..800, 20..260)": (350, 20, 800, 260),
}
print("=== V2 Pixel Fidelity Inspection Metrics ===")
for name, zbox in zones.items():
    if zbox is None:
        mae, psnr = metrics(orig_w, rec_w)
    elif zbox == "BLACK":
        mae, psnr = metrics(orig_b, rec_b)
    else:
        x0, y0, x1, y1 = zbox
        mae, psnr = metrics(orig_w[y0:y1, x0:x1], rec_w[y0:y1, x0:x1])
    print(f"  {name:42s}: MAE={mae:5.2f} / 255 | PSNR={psnr:5.2f} dB")

alpha_mae = float(np.abs(orig_arr[:, :, 3] - rec_arr[:, :, 3]).mean())
fg_mask = orig_arr[:, :, 3] > 20
alpha_cov = float(((rec_arr[:, :, 3] > 20) & fg_mask).sum()) / float(fg_mask.sum()) * 100.0
print(f"  Alpha Channel MAE                         : {alpha_mae:.2f} / 255 | FG Coverage={alpha_cov:.2f}%")

# 2. 保存 comparison.png（原图 vs 重组图 vs 4x误差热力图）
diff_vis = np.clip(np.abs(orig_w - rec_w).mean(axis=2) * 4.0, 0, 255).astype(np.uint8)
heat = np.zeros((H, W, 3), dtype=np.uint8)
heat[:, :, 0] = diff_vis
heat[:, :, 1] = np.clip(diff_vis.astype(np.int32) * 2 - 180, 0, 255).astype(np.uint8)
heat[:, :, 2] = (255 - diff_vis) // 3

mae_all, psnr_all = metrics(orig_w, rec_w)
comp = Image.new("RGB", (W * 3, H + 40), (26, 28, 34))
comp.paste(Image.fromarray(orig_w.astype(np.uint8)), (0, 40))
comp.paste(Image.fromarray(rec_w.astype(np.uint8)), (W, 40))
comp.paste(Image.fromarray(heat), (W * 2, 40))
cd = ImageDraw.Draw(comp)
cd.text((16, 12), "Original (1024x640 RGBA)", fill=(255, 255, 255))
cd.text((W + 16, 12), f"V2 Recomposed (32 Layers) | PSNR={psnr_all:.2f}dB, MAE={mae_all:.2f}", fill=(120, 255, 160))
cd.text((W * 2 + 16, 12), "4x Abs Diff Heatmap (Dark Blue = Exact Pixel Match)", fill=(255, 210, 130))
comp.save(os.path.join(BASE, "preview", "comparison.png"))

# 3. 黑色 / 白色 / 透明棋盘格 三背景边缘与接缝对比图 (bg_check_black_white_alpha.png)
def make_checker(w, h, step=16):
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(0, h, step):
        for x in range(0, w, step):
            arr[y:y+step, x:x+step] = 190 if ((x // step + y // step) % 2 == 0) else 135
    return Image.fromarray(arr).convert("RGBA")

chk_full = make_checker(W, H)
rec_chk = Image.alpha_composite(chk_full, recomp).convert("RGB")
orig_chk = Image.alpha_composite(chk_full, orig).convert("RGB")

sw, sh = 512, 320
bg_grid = Image.new("RGB", (sw * 3, sh * 2 + 60), (24, 26, 30))
bg_grid.paste(Image.fromarray(orig_w.astype(np.uint8)).resize((sw, sh), Image.Resampling.LANCZOS), (0, 30))
bg_grid.paste(Image.fromarray(orig_b.astype(np.uint8)).resize((sw, sh), Image.Resampling.LANCZOS), (sw, 30))
bg_grid.paste(orig_chk.resize((sw, sh), Image.Resampling.LANCZOS), (sw * 2, 30))

bg_grid.paste(Image.fromarray(rec_w.astype(np.uint8)).resize((sw, sh), Image.Resampling.LANCZOS), (0, sh + 60))
bg_grid.paste(Image.fromarray(rec_b.astype(np.uint8)).resize((sw, sh), Image.Resampling.LANCZOS), (sw, sh + 60))
bg_grid.paste(rec_chk.resize((sw, sh), Image.Resampling.LANCZOS), (sw * 2, sh + 60))

bd = ImageDraw.Draw(bg_grid)
bd.text((12, 8), "Original - White BG", fill=(255, 255, 255))
bd.text((sw + 12, 8), "Original - Black BG", fill=(255, 255, 255))
bd.text((sw * 2 + 12, 8), "Original - Alpha Checker", fill=(255, 255, 255))
bd.text((12, sh + 38), "V2 Recomposed - White BG", fill=(120, 255, 160))
bd.text((sw + 12, sh + 38), "V2 Recomposed - Black BG", fill=(120, 255, 160))
bd.text((sw * 2 + 12, sh + 38), "V2 Recomposed - Alpha Checker", fill=(120, 255, 160))
bg_grid.save(os.path.join(BASE, "preview", "bg_check_black_white_alpha.png"))

# 4. 四大关键美术区 4x 局部放大对比图 (zoom4x_inspection.png)
crops = [
    ("Eyes & Bangs", (525, 155, 725, 310)),
    ("Chin, Neck & Collar", (460, 260, 660, 415)),
    ("Clothing, Bow & Ribbons", (320, 380, 560, 580)),
    ("Left Flowing Hair & Sleeve", (160, 300, 400, 500)),
]
row_h = 340
col_w = 420
zimg = Image.new("RGB", (col_w * 3, row_h * len(crops) + 40), (22, 24, 28))
zd = ImageDraw.Draw(zimg)
zd.text((16, 12), "Original (Zoomed)", fill=(255, 255, 255))
zd.text((col_w + 16, 12), "V2 Recomposed (Zoomed)", fill=(120, 255, 160))
zd.text((col_w * 2 + 16, 12), "5x Pixel Diff (Dark Blue = 0 Error)", fill=(255, 210, 120))

for idx, (label, (x0, y0, x1, y1)) in enumerate(crops):
    oy = 40 + idx * row_h
    c_o = Image.fromarray(orig_w[y0:y1, x0:x1].astype(np.uint8)).resize((col_w - 8, row_h - 32), Image.Resampling.NEAREST)
    c_r = Image.fromarray(rec_w[y0:y1, x0:x1].astype(np.uint8)).resize((col_w - 8, row_h - 32), Image.Resampling.NEAREST)
    d_c = np.clip(np.abs(orig_w[y0:y1, x0:x1] - rec_w[y0:y1, x0:x1]).mean(axis=2) * 5.0, 0, 255).astype(np.uint8)
    hc = np.zeros((y1 - y0, x1 - x0, 3), dtype=np.uint8)
    hc[:, :, 0] = d_c
    hc[:, :, 1] = np.clip(d_c.astype(np.int32) * 2 - 180, 0, 255).astype(np.uint8)
    hc[:, :, 2] = (255 - d_c) // 3
    c_h = Image.fromarray(hc).resize((col_w - 8, row_h - 32), Image.Resampling.NEAREST)
    mae_c, psnr_c = metrics(orig_w[y0:y1, x0:x1], rec_w[y0:y1, x0:x1])

    zimg.paste(c_o, (4, oy + 24))
    zimg.paste(c_r, (col_w + 4, oy + 24))
    zimg.paste(c_h, (col_w * 2 + 4, oy + 24))
    zd.text((8, oy + 4), f"{label} | MAE={mae_c:.2f}, PSNR={psnr_c:.1f}dB", fill=(220, 235, 255))

zimg.save(os.path.join(BASE, "preview", "zoom4x_inspection.png"))

# 5. 独立图层位移与遮挡防作弊测试图 (displacement_occlusion_test.png)
def render_test(skip_set=None, shifts=None, expr_overlay=None, bg=(242, 245, 250, 255)):
    skip_set = skip_set or set()
    shifts = shifts or {}
    expr_overlay = expr_overlay or []
    c = Image.new("RGBA", (W, H), bg)
    for z, rel in LAYER_ORDER:
        if rel in skip_set:
            continue
        im = Image.open(os.path.join(BASE, rel)).convert("RGBA")
        if rel in shifts:
            dx, dy = shifts[rel]
            tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            tmp.paste(im, (dx, dy))
            im = tmp
        c = Image.alpha_composite(c, im)
        if rel == "layers/face/head_base.png" and expr_overlay:
            for erel in expr_overlay:
                c = Image.alpha_composite(c, Image.open(os.path.join(BASE, erel)).convert("RGBA"))
    return c.convert("RGB")

# 测试 A: 隐藏全部前发/刘海/侧发 -> 检查补绘额头、眉毛、原画本尊双眼是否干净
tA = render_test(skip_set={
    "layers/hair/hair_front_R.png", "layers/hair/hair_front_center.png", "layers/hair/hair_front_L.png",
    "layers/hair/hair_side_R_outer.png", "layers/hair/hair_side_R_inner.png", "layers/hair/hair_side_L_main.png",
    "layers/hair/hair_top_crown.png"
})
# 测试 B: 隐藏所有头发与红丝带 -> 检查服饰补绘底盘（开衫/内搭/袖子/颈部）是否完整无空洞
tB = render_test(skip_set={rel for _, rel in LAYER_ORDER if "/hair/" in rel or "ribbon" in rel})
# 测试 C: 独立图层大幅位移（刘海+侧发+后发+红丝带+眼球右看）-> 检查动态分离能力
tC = render_test(shifts={
    "layers/hair/hair_front_R.png": (-12, -10),
    "layers/hair/hair_front_center.png": (0, -12),
    "layers/hair/hair_front_L.png": (12, -10),
    "layers/hair/hair_side_R_outer.png": (-22, 6),
    "layers/hair/hair_side_R_inner.png": (-14, 4),
    "layers/hair/hair_side_L_main.png": (18, 4),
    "layers/clothing/cloth_ribbon_R.png": (-16, -8),
    "layers/clothing/cloth_ribbon_L.png": (16, -6),
    "layers/eyes/eye_R_iris.png": (4, 1),
    "layers/eyes/eye_L_iris.png": (4, 1),
})
# 测试 D: 闭眼 + 微笑 + 刘海侧发微飘
tD = render_test(
    skip_set={
        "layers/eyes/eye_R_white.png", "layers/eyes/eye_R_iris.png", "layers/eyes/eye_R_lids.png",
        "layers/eyes/eye_L_white.png", "layers/eyes/eye_L_iris.png", "layers/eyes/eye_L_lids.png",
        "layers/face/mouth_base.png"
    },
    shifts={
        "layers/hair/hair_front_R.png": (-6, -4),
        "layers/hair/hair_front_L.png": (6, -4),
        "layers/hair/hair_side_R_outer.png": (-12, 3),
    },
    expr_overlay=["expressions/blink/eye_R_closed.png", "expressions/blink/eye_L_closed.png", "expressions/other/mouth_smile.png"]
)

dw, dh = 512, 320
disp_grid = Image.new("RGB", (dw * 2, dh * 2 + 60), (24, 26, 30))
disp_grid.paste(tA.resize((dw, dh), Image.Resampling.LANCZOS), (0, 30))
disp_grid.paste(tB.resize((dw, dh), Image.Resampling.LANCZOS), (dw, 30))
disp_grid.paste(tC.resize((dw, dh), Image.Resampling.LANCZOS), (0, dh + 60))
disp_grid.paste(tD.resize((dw, dh), Image.Resampling.LANCZOS), (dw, dh + 60))
dd = ImageDraw.Draw(disp_grid)
dd.text((10, 8), "Test A: Front/Side Hair Hidden (Forehead & Unmixed Eyes Check)", fill=(160, 230, 255))
dd.text((dw + 10, 8), "Test B: All Hair & Ribbons Hidden (Clothes Inpainting Check)", fill=(160, 230, 255))
dd.text((10, dh + 38), "Test C: Multi-Layer Displacement + Eye Gaze Shift", fill=(255, 220, 140))
dd.text((dw + 10, dh + 38), "Test D: Blink Closed + Smile + Bangs Sway", fill=(255, 220, 140))
disp_grid.save(os.path.join(BASE, "preview", "displacement_occlusion_test.png"))

# 6. 图层总览图 (layer_overview.png)
all_items = [(f"z={z:02d} {os.path.basename(p)}", p) for z, p in LAYER_ORDER] + \
            [(f"EXPR {os.path.basename(p)}", p) for p in EXPR_FILES]
cols = 6
rows = math.ceil(len(all_items) / cols)
tw, th = 256, 160
pad_x, pad_y = 10, 26
ov = Image.new("RGB", (cols * (tw + pad_x) + pad_x, rows * (th + pad_y) + pad_y + 40), (24, 26, 32))
od = ImageDraw.Draw(ov)
od.text((16, 12), f"V2 Puppet Animation Project - Layer Overview ({len(LAYER_ORDER)} Base Layers + {len(EXPR_FILES)} Expressions)", fill=(240, 240, 245))
chk_t = make_checker(tw, th, 16)
for idx, (label, rel) in enumerate(all_items):
    r, c = idx // cols, idx % cols
    ox, oy = pad_x + c * (tw + pad_x), 40 + pad_y + r * (th + pad_y)
    im = Image.open(os.path.join(BASE, rel)).convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
    ov.paste(Image.alpha_composite(chk_t, im).convert("RGB"), (ox, oy))
    od.text((ox + 2, oy - 16), label, fill=(210, 235, 255) if not label.startswith("EXPR") else (255, 220, 150))
ov.save(os.path.join(BASE, "preview", "layer_overview.png"))
print("All V2 inspection previews saved!")
