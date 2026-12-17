# -*- coding: utf-8 -*-
"""
阶段 6：提取服饰、袖口、荷叶边领口、红色蝴蝶结及左右飘动红丝带（9个基础动画图层）。
- 可见区域严格保持原图色彩与线条
- 被前发和丝带遮挡的开衫、内搭区域无缝取自对齐后的 Nano Banana 补绘底图 aligned_body_clothes.png
"""
import os
import cv2
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
WORK = os.path.join(BASE, "work")
ORIG_PATH = os.path.join(BASE, "original", "original.png")

orig_rgba = np.array(Image.open(ORIG_PATH).convert("RGBA"))
H, W = orig_rgba.shape[:2]
orig_rgb = orig_rgba[:, :, :3]
orig_a = orig_rgba[:, :, 3].astype(np.float32) / 255.0

plate_body = np.array(Image.open(os.path.join(WORK, "aligned_body_clothes.png")).convert("RGB"))
plate_face = np.array(Image.open(os.path.join(WORK, "aligned_face_neck.png")).convert("RGB"))

def save_rgba(rgb, alpha_f, rel_path):
    a = np.clip(alpha_f * 255.0, 0, 255).astype(np.uint8)
    out = np.dstack([rgb.astype(np.uint8), a])
    out[a == 0, :3] = 0
    full = os.path.join(BASE, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    Image.fromarray(out, "RGBA").save(full)
    nz = int((a > 10).sum())
    ys, xs = np.where(a > 10)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if nz > 0 else (0, 0, 0, 0)
    print(f"Saved {rel_path:42s} px={nz:6d} bbox={bbox}")

def poly_mask(pts, feather=1.5):
    m = np.zeros((H, W), dtype=np.float32)
    cv2.fillPoly(m, [np.array(pts, dtype=np.int32)], 1.0)
    if feather > 0:
        k = int(feather * 4) | 1
        m = cv2.GaussianBlur(m, (k, k), feather)
    return m

# 利用 plate_body 的白底自动生成干净的“整件衣物非白前景蒙版”
pb_gray = cv2.cvtColor(plate_body, cv2.COLOR_RGB2GRAY)
pb_sat = np.max(plate_body, axis=2).astype(np.int16) - np.min(plate_body, axis=2).astype(np.int16)
# 非纯白区域：灰度 < 251 或 有色彩饱和度
cloth_fg = ((pb_gray < 251) | (pb_sat > 4)).astype(np.uint8)
# 填补内部微小高光纯白孔洞（形态学闭运算 + 填充内部孔洞）
cloth_fg = cv2.morphologyEx(cloth_fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
# 仅保留 y >= 295 下半部分属于衣服和身体的区域
cloth_fg[:290, :] = 0
# 填充内部封闭空洞
contours, _ = cv2.findContours(cloth_fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cloth_fg_filled = np.zeros_like(cloth_fg)
for cnt in contours:
    if cv2.contourArea(cnt) > 500:
        cv2.drawContours(cloth_fg_filled, [cnt], -1, 1, -1)
cloth_fg_f = cv2.GaussianBlur(cloth_fg_filled.astype(np.float32), (3, 3), 0.8)

# 色彩校准 plate_body 到原图可见粉色开衫区域，保证零色差
pink_ref = poly_mask([(550, 440), (620, 440), (620, 530), (550, 530)], feather=0) > 0.5
plate_body_cm = plate_body.astype(np.float32)
for c in range(3):
    delta = orig_rgb[:, :, c][pink_ref].mean() - plate_body[:, :, c][pink_ref].mean()
    plate_body_cm[:, :, c] = np.clip(plate_body_cm[:, :, c] + delta * 0.85, 0, 255)
plate_body_cm = plate_body_cm.astype(np.uint8)

# 构造“服饰被垂发或红丝带遮挡的区域”蒙版：
# 仅在被遮挡区使用 plate_body_cm（Nano Banana 补绘），所有原图可见区域 100% 直接使用原图像素！
diff_orig_body = np.linalg.norm(orig_rgb.astype(np.float32) - plate_body_cm.astype(np.float32), axis=2)
# 识别原图中的红丝带或银灰垂发（遮挡物）
hsv_o = cv2.cvtColor(orig_rgb, cv2.COLOR_RGB2HSV)
o_sat = hsv_o[:, :, 1].astype(np.float32)
o_r, o_g, o_b = orig_rgb[:, :, 0].astype(np.float32), orig_rgb[:, :, 1].astype(np.float32), orig_rgb[:, :, 2].astype(np.float32)
is_occluder_red = ((o_r - np.maximum(o_g, o_b)) > 32.0) & (diff_orig_body > 22.0)
is_occluder_hair = ((o_r - o_b) < 26.0) & (o_sat < 65.0) & (diff_orig_body > 24.0)
occ_bin = (is_occluder_red | is_occluder_hair | (orig_a < 0.7)).astype(np.uint8)
occ_bin = cv2.dilate(occ_bin, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
occ_f = cv2.GaussianBlur(occ_bin.astype(np.float32), (11, 11), 3.0)
# 最终服饰混合底图：可见区 = orig_rgb，遮挡区 = plate_body_cm
cloth_best_rgb = (plate_body_cm * occ_f[:, :, None] + orig_rgb * (1.0 - occ_f[:, :, None])).astype(np.uint8)

# =========================================================
# 1. 内搭浅驼色连衣裙主体 (clothing/cloth_inner_dress.png)
# =========================================================
# 包含浅驼色胸前裙身与两侧延伸到锁骨/肩部的浅色吊带，左右适度外扩 10px 作为开衫下方的遮挡余量
inner_dress_poly = [
    (465, 310), (528, 305), (536, 330), (508, 345),
    (520, 415), (582, 342), (595, 342), (592, 410),
    (536, 445), (505, 640), (355, 640), (410, 420), (455, 385)
]
inner_dress_m = poly_mask(inner_dress_poly, feather=1.5) * cloth_fg_f
save_rgba(cloth_best_rgb, inner_dress_m, "layers/clothing/cloth_inner_dress.png")

# =========================================================
# 2. 右臂粉色泡泡袖主体 (clothing/cloth_arm_R_sleeve.png)
# =========================================================
arm_R_sleeve_poly = [
    (365, 290), (442, 295), (425, 385), (362, 495),
    (310, 640), (110, 640), (145, 540), (245, 455),
    (285, 375), (320, 320)
]
# 排除荷叶边袖口下方区域，但保留 12px 关节重叠余量
cuff_cut = poly_mask([(80, 585), (260, 560), (295, 640), (80, 640)], feather=3.0)
arm_R_sleeve_m = poly_mask(arm_R_sleeve_poly, feather=1.5) * cloth_fg_f * (1.0 - 0.85 * cuff_cut)
save_rgba(cloth_best_rgb, arm_R_sleeve_m, "layers/clothing/cloth_arm_R_sleeve.png")

# =========================================================
# 3. 右臂荷叶边袖口 (clothing/cloth_arm_R_cuff.png)
# =========================================================
arm_R_cuff_poly = [
    (115, 548), (195, 535), (275, 575), (265, 640), (80, 640)
]
arm_R_cuff_m = poly_mask(arm_R_cuff_poly, feather=1.5) * cloth_fg_f
save_rgba(cloth_best_rgb, arm_R_cuff_m, "layers/clothing/cloth_arm_R_cuff.png")

# =========================================================
# 4. 淡粉色开衫右半片 (clothing/cloth_cardigan_R.png)
# =========================================================
cardigan_R_poly = [
    (382, 288), (482, 292), (482, 375), (430, 455),
    (382, 640), (265, 640), (310, 490), (368, 375)
]
cardigan_R_m = poly_mask(cardigan_R_poly, feather=1.5) * cloth_fg_f
save_rgba(cloth_best_rgb, cardigan_R_m, "layers/clothing/cloth_cardigan_R.png")

# =========================================================
# 5. 淡粉色开衫左半片 (clothing/cloth_cardigan_L.png)
# =========================================================
cardigan_L_poly = [
    (520, 382), (618, 368), (656, 435), (645, 530),
    (605, 640), (470, 640), (495, 490), (508, 425)
]
cardigan_L_m = poly_mask(cardigan_L_poly, feather=1.5) * cloth_fg_f
save_rgba(cloth_best_rgb, cardigan_L_m, "layers/clothing/cloth_cardigan_L.png")

# =========================================================
# 6. 开衫领口荷叶边 (clothing/cloth_collar_ruffle.png)
# =========================================================
collar_poly = [
    (452, 295), (505, 292), (502, 342), (485, 382),
    (532, 412), (578, 396), (615, 366), (624, 386),
    (588, 424), (530, 434), (470, 396), (450, 345)
]
collar_m = poly_mask(collar_poly, feather=1.5) * cloth_fg_f
save_rgba(cloth_best_rgb, collar_m, "layers/clothing/cloth_collar_ruffle.png")

# =========================================================
# 7, 8, 9. 红色蝴蝶结与两条飘动红丝带（精确颜色+差分抠图）
# 使用 aligned_face_neck.png（没有前发遮挡蝴蝶结与丝带！）与 aligned_body_clothes.png（无丝带！）
# =========================================================
pf_f = plate_face.astype(np.float32)
pb_f = plate_body.astype(np.float32)
or_f = orig_rgb.astype(np.float32)

# 在 HSV/红度空间识别暗玫瑰红丝带：R 显著大于 G 和 B，且不是浅粉色（饱和度高、亮度偏中暗）
def detect_red_ribbon(rgb_u8, ref_no_ribbon_u8):
    hsv = cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    r = rgb_u8[:, :, 0].astype(np.float32)
    g = rgb_u8[:, :, 1].astype(np.float32)
    b = rgb_u8[:, :, 2].astype(np.float32)
    # 红色/玫瑰红色相在 0..16 或 165..179，饱和度高且 R-G > 42
    is_red_hue = (h <= 18) | (h >= 162)
    redness = r - np.maximum(g, b)
    # 同时与无丝带底图 plate_body 有明显色差
    diff = np.linalg.norm(rgb_u8.astype(np.float32) - ref_no_ribbon_u8.astype(np.float32), axis=2)
    score = np.clip((redness - 36.0) / 28.0, 0.0, 1.0) * np.clip((diff - 18.0) / 30.0, 0.0, 1.0)
    score = score * is_red_hue.astype(np.float32)
    # 轻微闭运算平滑丝带内部细小高光或线条
    mask_u8 = (score > 0.25).astype(np.uint8)
    mask_u8 = cv2.morphologyEx(mask_u8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    mask_u8 = cv2.morphologyEx(mask_u8, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return cv2.GaussianBlur(mask_u8.astype(np.float32), (3, 3), 0.7)

# 使用 plate_face（无垂发遮挡胸前丝带！）提取完整连贯的丝带与蝴蝶结！
ribbon_all_m = detect_red_ribbon(plate_face, plate_body)
# 同时也在原图中提取真实丝带像素，确保可见部分 100% 原画质
ribbon_orig_m = detect_red_ribbon(orig_rgb, plate_body)
ribbon_merged_m = np.maximum(ribbon_all_m, ribbon_orig_m)
# 像素优先取原图（原图有丝带处），被头发遮挡处取 plate_face
ribbon_rgb = np.where((ribbon_orig_m[:, :, None] > 0.45), orig_rgb, plate_face)

# 7. 右侧红丝带（画面左侧，从蝴蝶结弯向左下）
ribbon_R_roi = poly_mask([
    (495, 405), (435, 435), (345, 505), (330, 640),
    (395, 640), (405, 520), (475, 445), (508, 425)
], feather=2.0)
save_rgba(ribbon_rgb, ribbon_merged_m * ribbon_R_roi, "layers/clothing/cloth_ribbon_R.png")

# 8. 左侧红丝带（画面右侧，从蝴蝶结斜向右下方飘出）
ribbon_L_roi = poly_mask([
    (490, 425), (530, 425), (575, 540), (665, 625),
    (660, 640), (570, 640), (500, 545), (485, 455)
], feather=2.0)
save_rgba(ribbon_rgb, ribbon_merged_m * ribbon_L_roi, "layers/clothing/cloth_ribbon_L.png")

# 9. 中央红蝴蝶结 (clothing/cloth_ribbon_bow.png)
bow_roi = poly_mask([
    (448, 378), (562, 392), (558, 456), (488, 452), (446, 420)
], feather=2.0)
save_rgba(ribbon_rgb, ribbon_merged_m * bow_roi, "layers/clothing/cloth_ribbon_bow.png")

print("Stage 6 (Body & Clothing & Ribbons) extraction complete!")
