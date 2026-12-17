# -*- coding: utf-8 -*-
"""
V3 黄金 13 层严格美术验收脚本 (v3_inspect.py)
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
ORIG_PATH = os.path.join(BASE, "original", "original.png")

LAYER_ORDER = [
    (10, "layers/hair/hair_back_flow_L.png"),
    (15, "layers/hair/hair_back_main.png"),
    (18, "layers/hair/hair_back_R_tip.png"),
    (19, "layers/hair/hair_back_top_wisp.png"),
    (25, "layers/body/body_and_clothes.png"),
    (32, "layers/clothing/cloth_ribbon_R.png"),
    (34, "layers/clothing/cloth_ribbon_L.png"),
    (36, "layers/clothing/cloth_ribbon_bow.png"),
    (45, "layers/face/head_face.png"),
    (55, "layers/hair/hair_side_R_outer.png"),
    (58, "layers/hair/hair_side_R_inner.png"),
    (62, "layers/hair/hair_side_L_main.png"),
    (66, "layers/hair/hair_front_bangs.png"),
]

EXPR_FILES = [
    "expressions/blink/eyes_half.png",
    "expressions/blink/eyes_closed.png",
    "expressions/other/mouth_smile.png",
]

orig = Image.open(ORIG_PATH).convert("RGBA")
W, H = orig.size

# 1. 重组全部 13 个基础图层
recomp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for z, rel in LAYER_ORDER:
    recomp = Image.alpha_composite(recomp, Image.open(os.path.join(BASE, rel)).convert("RGBA"))
recomp.save(os.path.join(BASE, "preview", "recomposed.png"))

def comp_on(im_rgba, bg_color):
    bg = Image.new("RGBA", im_rgba.size, bg_color + (255,))
    return np.array(Image.alpha_composite(bg, im_rgba).convert("RGB"))

orig_w = comp_on(orig, (255, 255, 255)).astype(np.float32)
rec_w  = comp_on(recomp, (255, 255, 255)).astype(np.float32)
orig_b = comp_on(orig, (0, 0, 0)).astype(np.float32)
rec_b  = comp_on(recomp, (0, 0, 0)).astype(np.float32)
orig_c = comp_on(orig, (32, 68, 118)).astype(np.float32)
rec_c  = comp_on(recomp, (32, 68, 118)).astype(np.float32)

orig_arr = np.array(orig).astype(np.float32)
rec_arr  = np.array(recomp).astype(np.float32)

def metrics(a, b):
    d = np.abs(a - b)
    mae = float(d.mean())
    mse = float((d ** 2).mean())
    psnr = 20.0 * math.log10(255.0 / math.sqrt(max(mse, 1e-8)))
    return mae, psnr

zones = {
    "Full Canvas (White BG)": (orig_w, rec_w),
    "Full Canvas (Black BG)": (orig_b, rec_b),
    "Full Canvas (Blue Color BG)": (orig_c, rec_c),
    "Eyes & Bangs (525..725, 155..310)": (orig_w[155:310, 525:725], rec_w[155:310, 525:725]),
    "Face & Chin (515..735, 130..335)": (orig_w[130:335, 515:735], rec_w[130:335, 515:735]),
    "Clothing & Ribbons (110..660, 300..640)": (orig_w[300:640, 110:660], rec_w[300:640, 110:660]),
    "Hair Top & Sides (350..800, 20..260)": (orig_w[20:260, 350:800], rec_w[20:260, 350:800]),
}
print("=== V3 Golden 13-Layer Fidelity Metrics ===")
for name, (a, b) in zones.items():
    mae, psnr = metrics(a, b)
    print(f"  {name:42s}: MAE={mae:5.2f} / 255 | PSNR={psnr:5.2f} dB")

alpha_mae = float(np.abs(orig_arr[:, :, 3] - rec_arr[:, :, 3]).mean())
fg_mask = orig_arr[:, :, 3] > 20
alpha_cov = float(((rec_arr[:, :, 3] > 20) & fg_mask).sum()) / float(fg_mask.sum()) * 100.0
print(f"  Alpha Channel MAE                         : {alpha_mae:.2f} / 255 | FG Coverage={alpha_cov:.2f}%")

# 2. comparison.png
diff_vis = np.clip(np.abs(orig_w - rec_w).mean(axis=2) * 5.0, 0, 255).astype(np.uint8)
heat = np.zeros((H, W, 3), dtype=np.uint8)
heat[:, :, 0] = diff_vis
heat[:, :, 1] = np.clip(diff_vis.astype(np.int32) * 2 - 180, 0, 255).astype(np.uint8)
heat[:, :, 2] = (255 - diff_vis) // 3

mae_all, psnr_all = metrics(orig_w, rec_w)
comp = Image.new("RGB", (W * 3, H + 40), (24, 26, 32))
comp.paste(Image.fromarray(orig_w.astype(np.uint8)), (0, 40))
comp.paste(Image.fromarray(rec_w.astype(np.uint8)), (W, 40))
comp.paste(Image.fromarray(heat), (W * 2, 40))
cd = ImageDraw.Draw(comp)
cd.text((16, 12), "Original (1024x640 RGBA)", fill=(255, 255, 255))
cd.text((W + 16, 12), f"V3 Recomposed (13 Master Layers) | PSNR={psnr_all:.2f}dB, MAE={mae_all:.2f}", fill=(120, 255, 160))
cd.text((W * 2 + 16, 12), "5x Abs Diff Heatmap (Dark Blue = Exact Pixel Match)", fill=(255, 210, 130))
comp.save(os.path.join(BASE, "preview", "comparison.png"))

# 3. 四背景（白/黑/深蓝彩底/透明棋盘格）边缘质量验收图
def make_checker(w, h, step=16):
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(0, h, step):
        for x in range(0, w, step):
            arr[y:y+step, x:x+step] = 190 if ((x // step + y // step) % 2 == 0) else 135
    return Image.fromarray(arr).convert("RGBA")

chk_full = make_checker(W, H)
rec_chk  = Image.alpha_composite(chk_full, recomp).convert("RGB")
orig_chk = Image.alpha_composite(chk_full, orig).convert("RGB")

sw, sh = 480, 300
bg_grid = Image.new("RGB", (sw * 4, sh * 2 + 60), (22, 24, 28))
for col, (lbl, im_o, im_r) in enumerate([
    ("White BG", Image.fromarray(orig_w.astype(np.uint8)), Image.fromarray(rec_w.astype(np.uint8))),
    ("Black BG", Image.fromarray(orig_b.astype(np.uint8)), Image.fromarray(rec_b.astype(np.uint8))),
    ("Blue Color BG", Image.fromarray(orig_c.astype(np.uint8)), Image.fromarray(rec_c.astype(np.uint8))),
    ("Alpha Checker", orig_chk, rec_chk),
]):
    bg_grid.paste(im_o.resize((sw, sh), Image.Resampling.LANCZOS), (col * sw, 30))
    bg_grid.paste(im_r.resize((sw, sh), Image.Resampling.LANCZOS), (col * sw, sh + 60))
    bd = ImageDraw.Draw(bg_grid)
    bd.text((col * sw + 10, 8), f"Original - {lbl}", fill=(255, 255, 255))
    bd.text((col * sw + 10, sh + 38), f"V3 Recomposed - {lbl}", fill=(120, 255, 160))
bg_grid.save(os.path.join(BASE, "preview", "bg_check_multi.png"))

# 4. 四大核心区 4x 局部放大对比图
crops = [
    ("Eyes & Transparent Bangs", (525, 155, 725, 310)),
    ("Chin, Neck & Collar", (460, 260, 660, 415)),
    ("Clothing, Bow & Ribbons", (320, 380, 560, 580)),
    ("Left Flowing Hair & Sleeve", (160, 300, 400, 500)),
]
row_h, col_w = 340, 420
zimg = Image.new("RGB", (col_w * 3, row_h * len(crops) + 40), (22, 24, 28))
zd = ImageDraw.Draw(zimg)
zd.text((16, 12), "Original (4x Zoom)", fill=(255, 255, 255))
zd.text((col_w + 16, 12), "V3 Recomposed (4x Zoom)", fill=(120, 255, 160))
zd.text((col_w * 2 + 16, 12), "5x Pixel Diff (Dark Blue = Exact 0 Error)", fill=(255, 210, 120))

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

# 5. 独立图层位移与遮挡防作弊测试图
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
        if rel == "layers/face/head_face.png" and expr_overlay:
            for erel in expr_overlay:
                c = Image.alpha_composite(c, Image.open(os.path.join(BASE, erel)).convert("RGBA"))
    return c.convert("RGB")

tA = render_test(skip_set={
    "layers/hair/hair_front_bangs.png", "layers/hair/hair_side_R_outer.png",
    "layers/hair/hair_side_R_inner.png", "layers/hair/hair_side_L_main.png"
})
tB = render_test(skip_set={rel for _, rel in LAYER_ORDER if "/hair/" in rel or "ribbon" in rel})
tC = render_test(shifts={
    "layers/hair/hair_front_bangs.png": (-8, -8),
    "layers/hair/hair_side_R_outer.png": (-22, 6),
    "layers/hair/hair_side_R_inner.png": (-14, 4),
    "layers/hair/hair_side_L_main.png": (18, 4),
    "layers/hair/hair_back_flow_L.png": (-18, -10),
    "layers/clothing/cloth_ribbon_R.png": (-16, -8),
    "layers/clothing/cloth_ribbon_L.png": (16, -6),
})
tD = render_test(
    shifts={"layers/hair/hair_front_bangs.png": (-5, -3), "layers/hair/hair_side_R_outer.png": (-12, 3)},
    expr_overlay=["expressions/blink/eyes_closed.png", "expressions/other/mouth_smile.png"]
)

dw, dh = 512, 320
disp_grid = Image.new("RGB", (dw * 2, dh * 2 + 60), (24, 26, 30))
disp_grid.paste(tA.resize((dw, dh), Image.Resampling.LANCZOS), (0, 30))
disp_grid.paste(tB.resize((dw, dh), Image.Resampling.LANCZOS), (dw, 30))
disp_grid.paste(tC.resize((dw, dh), Image.Resampling.LANCZOS), (0, dh + 60))
disp_grid.paste(tD.resize((dw, dh), Image.Resampling.LANCZOS), (dw, dh + 60))
dd = ImageDraw.Draw(disp_grid)
dd.text((10, 8), "Test A: Front/Side Hair Hidden (Forehead & Original Eyes)", fill=(160, 230, 255))
dd.text((dw + 10, 8), "Test B: All Hair & Ribbons Hidden (Seamless Clothes Check)", fill=(160, 230, 255))
dd.text((10, dh + 38), "Test C: Multi-Layer Displacement (Hair + Ribbons Sway)", fill=(255, 220, 140))
dd.text((dw + 10, dh + 38), "Test D: Blink Closed + Smile + Hair Sway", fill=(255, 220, 140))
disp_grid.save(os.path.join(BASE, "preview", "displacement_occlusion_test.png"))

# 6. 图层总览图 (13 基础 + 3 表情 = 16 张，4x4 极其整洁！)
all_items = [(f"z={z:02d} {os.path.basename(p)}", p) for z, p in LAYER_ORDER] + \
            [(f"EXPR {os.path.basename(p)}", p) for p in EXPR_FILES]
cols, rows = 4, 4
tw, th = 320, 200
pad_x, pad_y = 12, 28
ov = Image.new("RGB", (cols * (tw + pad_x) + pad_x, rows * (th + pad_y) + pad_y + 42), (24, 26, 32))
od = ImageDraw.Draw(ov)
od.text((16, 12), f"V3 Puppet Animation Project - Master Layer Overview (13 Base Layers + 3 Expressions)", fill=(240, 240, 245))
chk_t = make_checker(tw, th, 16)
for idx, (label, rel) in enumerate(all_items):
    r, c = idx // cols, idx % cols
    ox, oy = pad_x + c * (tw + pad_x), 42 + pad_y + r * (th + pad_y)
    im = Image.open(os.path.join(BASE, rel)).convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
    ov.paste(Image.alpha_composite(chk_t, im).convert("RGB"), (ox, oy))
    od.text((ox + 2, oy - 18), label, fill=(210, 235, 255) if not label.startswith("EXPR") else (255, 220, 150))
ov.save(os.path.join(BASE, "preview", "layer_overview.png"))
print("All V3 inspection visuals saved!")
