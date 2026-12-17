# -*- coding: utf-8 -*-
"""
阶段 7：质量验收、重组预览、对比分析与动画位移压力测试。
输出：
- preview/recomposed.png
- preview/comparison.png
- preview/layer_overview.png
- work/anim_stress_test.png
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
ORIG_PATH = os.path.join(BASE, "original", "original.png")

# 严格按渲染顺序 z_order 排列的 40 个基础有效图层
LAYER_ORDER = [
    # 后发 (z=5..16)
    (5,  "layers/hair/hair_back_far_L.png"),
    (8,  "layers/hair/hair_back_mid_L.png"),
    (10, "layers/hair/hair_back_main.png"),
    (12, "layers/hair/hair_back_R_inner.png"),
    (14, "layers/hair/hair_back_R_outer.png"),
    (16, "layers/hair/hair_back_top_wisps.png"),
    # 身体与服饰 (z=20..38)
    (20, "layers/body/neck.png"),
    (22, "layers/clothing/cloth_inner_dress.png"),
    (24, "layers/clothing/cloth_arm_R_sleeve.png"),
    (26, "layers/clothing/cloth_arm_R_cuff.png"),
    (28, "layers/clothing/cloth_cardigan_R.png"),
    (30, "layers/clothing/cloth_cardigan_L.png"),
    (32, "layers/clothing/cloth_collar_ruffle.png"),
    (34, "layers/clothing/cloth_ribbon_R.png"),
    (36, "layers/clothing/cloth_ribbon_L.png"),
    (38, "layers/clothing/cloth_ribbon_bow.png"),
    # 头部、双耳、五官 (z=40..54)
    (40, "layers/face/ear_R.png"),
    (41, "layers/face/ear_L.png"),
    (42, "layers/face/head_base.png"),
    (44, "layers/eyes/eye_R_white.png"),
    (44, "layers/eyes/eye_L_white.png"),
    (46, "layers/eyes/eye_R_iris.png"),
    (46, "layers/eyes/eye_L_iris.png"),
    (48, "layers/eyes/eye_R_highlight.png"),
    (48, "layers/eyes/eye_L_highlight.png"),
    (49, "layers/eyes/eye_R_lower_lid.png"),
    (49, "layers/eyes/eye_L_lower_lid.png"),
    (50, "layers/eyes/eye_R_upper_lid.png"),
    (50, "layers/eyes/eye_L_upper_lid.png"),
    (52, "layers/face/mouth_base.png"),
    (54, "layers/face/eyebrow_R.png"),
    (54, "layers/face/eyebrow_L.png"),
    # 前发、侧发、刘海 (z=58..72)
    (58, "layers/hair/hair_top_crown.png"),
    (60, "layers/hair/hair_side_R_outer.png"),
    (62, "layers/hair/hair_side_R_inner.png"),
    (64, "layers/hair/hair_side_L_main.png"),
    (66, "layers/hair/hair_front_R.png"),
    (68, "layers/hair/hair_front_center.png"),
    (70, "layers/hair/hair_front_L.png"),
    (72, "layers/hair/hair_front_wisps.png"),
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

# 1. 重组全部 40 个基础图层
canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for z, rel in LAYER_ORDER:
    layer_im = Image.open(os.path.join(BASE, rel)).convert("RGBA")
    canvas = Image.alpha_composite(canvas, layer_im)

recomp_path = os.path.join(BASE, "preview", "recomposed.png")
canvas.save(recomp_path)

# 2. 计算原图 vs 重组图量化误差（白底合成对比）
def to_white_rgb(im_rgba):
    arr = np.array(im_rgba).astype(np.float32)
    a = arr[:, :, 3:4] / 255.0
    return arr[:, :, :3] * a + 255.0 * (1.0 - a)

orig_w = to_white_rgb(orig)
rec_w = to_white_rgb(canvas)
diff = np.abs(orig_w - rec_w)
mae_all = float(diff.mean())
mse_all = float((diff ** 2).mean())
psnr = 20.0 * math.log10(255.0 / math.sqrt(max(mse_all, 1e-6)))

orig_arr = np.array(orig)
rec_arr = np.array(canvas)
fg_mask = orig_arr[:, :, 3] > 20
mae_fg = float(diff[fg_mask].mean())
alpha_cov = float(((rec_arr[:, :, 3] > 20) & fg_mask).sum()) / float(fg_mask.sum()) * 100.0
print(f"=== Recomposition Quality Metrics ===")
print(f"Total base layers: {len(LAYER_ORDER)}")
print(f"Full Canvas MAE : {mae_all:.2f} / 255")
print(f"Foreground  MAE : {mae_fg:.2f} / 255")
print(f"PSNR            : {psnr:.2f} dB")
print(f"Foreground Alpha Coverage: {alpha_cov:.2f}%")

# 3. 生成对比图 comparison.png（左：原图白底，中：重组图白底，右：3倍误差热力图）
diff_vis = np.clip(diff.mean(axis=2) * 3.0, 0, 255).astype(np.uint8)
heat = np.zeros((H, W, 3), dtype=np.uint8)
heat[:, :, 0] = diff_vis
heat[:, :, 1] = np.clip(diff_vis.astype(np.int32) * 2 - 180, 0, 255).astype(np.uint8)
heat[:, :, 2] = (255 - diff_vis) // 3

comp = Image.new("RGB", (W * 3, H + 40), (30, 32, 38))
comp.paste(Image.fromarray(orig_w.astype(np.uint8)), (0, 40))
comp.paste(Image.fromarray(rec_w.astype(np.uint8)), (W, 40))
comp.paste(Image.fromarray(heat), (W * 2, 40))
draw = ImageDraw.Draw(comp)
draw.text((20, 12), "Original (1024x640)", fill=(255, 255, 255))
draw.text((W + 20, 12), f"Recomposed ({len(LAYER_ORDER)} Layers) | PSNR={psnr:.1f}dB, MAE={mae_all:.2f}", fill=(120, 255, 160))
draw.text((W * 2 + 20, 12), "3x Abs Diff Heatmap (Dark Blue = Exact Match)", fill=(255, 200, 120))
comp.save(os.path.join(BASE, "preview", "comparison.png"))

# 4. 生成透明棋盘格图层总览图 layer_overview.png (46 张：40 基础 + 6 表情)
all_items = [(f"z={z:02d} {os.path.basename(p)}", p) for z, p in LAYER_ORDER] + \
            [(f"EXPR {os.path.basename(p)}", p) for p in EXPR_FILES]

cols = 6
rows = math.ceil(len(all_items) / cols)
tw, th = 256, 160
pad_x, pad_y, title_h = 10, 26, 22
grid_w = cols * (tw + pad_x) + pad_x
grid_h = rows * (th + pad_y) + pad_y + 40

overview = Image.new("RGB", (grid_w, grid_h), (24, 26, 32))
odraw = ImageDraw.Draw(overview)
odraw.text((16, 12), f"Puppet Animation Project - Layer Overview ({len(LAYER_ORDER)} Base Layers + {len(EXPR_FILES)} Expressions)", fill=(240, 240, 245))

# 制作棋盘格底图
chk = np.zeros((th, tw, 3), dtype=np.uint8)
for y in range(0, th, 16):
    for x in range(0, tw, 16):
        c = 58 if ((x // 16 + y // 16) % 2 == 0) else 42
        chk[y:y+16, x:x+16] = c
chk_im = Image.fromarray(chk).convert("RGBA")

for idx, (label, rel) in enumerate(all_items):
    r = idx // cols
    c = idx % cols
    ox = pad_x + c * (tw + pad_x)
    oy = 40 + pad_y + r * (th + pad_y)
    im = Image.open(os.path.join(BASE, rel)).convert("RGBA")
    thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
    cell = Image.alpha_composite(chk_im, thumb).convert("RGB")
    overview.paste(cell, (ox, oy))
    odraw.text((ox + 2, oy - 16), label, fill=(210, 230, 255) if not label.startswith("EXPR") else (255, 220, 150))

overview.save(os.path.join(BASE, "preview", "layer_overview.png"))

# 5. 动画位移与表情切换压力测试（验证遮挡补全是否无空洞！）
test_canvas = Image.new("RGBA", (W, H), (245, 247, 252, 255))
shifts = {
    "layers/hair/hair_front_R.png": (-10, -8),
    "layers/hair/hair_front_center.png": (0, -10),
    "layers/hair/hair_front_L.png": (12, -8),
    "layers/hair/hair_side_R_outer.png": (-18, 4),
    "layers/hair/hair_side_R_inner.png": (-14, 2),
    "layers/hair/hair_side_L_main.png": (16, 4),
    "layers/clothing/cloth_ribbon_R.png": (-14, -6),
    "layers/clothing/cloth_ribbon_L.png": (14, -4),
}
skip_for_closed = {
    "layers/eyes/eye_R_white.png", "layers/eyes/eye_R_iris.png", "layers/eyes/eye_R_highlight.png",
    "layers/eyes/eye_R_upper_lid.png", "layers/eyes/eye_R_lower_lid.png",
    "layers/eyes/eye_L_white.png", "layers/eyes/eye_L_iris.png", "layers/eyes/eye_L_highlight.png",
    "layers/eyes/eye_L_upper_lid.png", "layers/eyes/eye_L_lower_lid.png",
    "layers/face/mouth_base.png"
}
for z, rel in LAYER_ORDER:
    if rel in skip_for_closed:
        continue
    im = Image.open(os.path.join(BASE, rel)).convert("RGBA")
    if rel in shifts:
        dx, dy = shifts[rel]
        shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shifted.paste(im, (dx, dy))
        im = shifted
    test_canvas = Image.alpha_composite(test_canvas, im)
    # 在 head_base 之后叠加闭眼与微笑替换素材！
    if rel == "layers/face/head_base.png":
        for expr_rel in ["expressions/blink/eye_R_closed.png",
                         "expressions/blink/eye_L_closed.png",
                         "expressions/other/mouth_smile.png"]:
            eim = Image.open(os.path.join(BASE, expr_rel)).convert("RGBA")
            test_canvas = Image.alpha_composite(test_canvas, eim)

test_canvas.save(os.path.join(BASE, "work", "anim_stress_test.png"))
print("Saved preview/recomposed.png, comparison.png, layer_overview.png, work/anim_stress_test.png")
