# -*- coding: utf-8 -*-
"""
阶段 5：提取 14 个核心头发与独立发束图层：
- 后发 6 层：hair_back_far_L, hair_back_mid_L, hair_back_main（Nano Banana 完整补绘底盘）,
             hair_back_R_inner, hair_back_R_outer, hair_back_top_wisps
- 前发与侧发 8 层：hair_top_crown, hair_side_R_outer, hair_side_R_inner, hair_side_L_main,
                 hair_front_R, hair_front_center, hair_front_L, hair_front_wisps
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

plate_face = np.array(Image.open(os.path.join(WORK, "aligned_face_neck.png")).convert("RGB"))
plate_body = np.array(Image.open(os.path.join(WORK, "aligned_body_clothes.png")).convert("RGB"))
plate_back = np.array(Image.open(os.path.join(WORK, "aligned_back_hair.png")).convert("RGB"))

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

# =========================================================
# 预处理：提取原图中的“头发（非服饰/非红丝带）”区域蒙版与后发底盘蒙版
# =========================================================
# 后发底盘非白前景蒙版（来自 aligned_back_hair.png）
pb_gray = cv2.cvtColor(plate_back, cv2.COLOR_RGB2GRAY)
pb_sat = np.max(plate_back, axis=2).astype(np.int16) - np.min(plate_back, axis=2).astype(np.int16)
back_fg = ((pb_gray < 252) | (pb_sat > 3)).astype(np.uint8)
back_fg = cv2.morphologyEx(back_fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
# 仅保留大连通域，去噪点
num_l, labels, stats, _ = cv2.connectedComponentsWithStats(back_fg)
back_fg_clean = np.zeros_like(back_fg)
for i in range(1, num_l):
    if stats[i, cv2.CC_STAT_AREA] > 200:
        back_fg_clean[labels == i] = 1
back_fg_f = cv2.GaussianBlur(back_fg_clean.astype(np.float32), (3, 3), 0.8)

# 色彩校准 plate_back 到原图右侧垂落暗灰发区
hair_ref = poly_mask([(695, 360), (745, 360), (755, 520), (700, 520)], feather=0) > 0.5
plate_back_cm = plate_back.astype(np.float32)
for c in range(3):
    delta = orig_rgb[:, :, c][hair_ref].mean() - plate_back[:, :, c][hair_ref].mean()
    plate_back_cm[:, :, c] = np.clip(plate_back_cm[:, :, c] + delta * 0.85, 0, 255)
plate_back_cm = plate_back_cm.astype(np.uint8)

# 构造“服饰占领区”（避免后发左侧发束误把粉色袖子切进去）
# 粉色开衫与袖子在 plate_body 中有明确前景，将其稍微收缩 3px 作为身体/衣服边界
pbd_gray = cv2.cvtColor(plate_body, cv2.COLOR_RGB2GRAY)
pbd_sat = np.max(plate_body, axis=2).astype(np.int16) - np.min(plate_body, axis=2).astype(np.int16)
body_fg = ((pbd_gray < 251) | (pbd_sat > 4)).astype(np.uint8)
body_fg[:295, :] = 0
body_fg = cv2.morphologyEx(body_fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
body_fg_f = cv2.GaussianBlur(body_fg.astype(np.float32), (5, 5), 1.2)

# =========================================================
# A. 后发 6 层 (z_order: 5 ~ 16，位于身体与服饰之后！)
# =========================================================

# 1. hair_back_far_L.png (最外侧向左大幅飘散的长发束)
far_L_poly = [
    (0, 320), (170, 290), (390, 240), (425, 290),
    (270, 410), (140, 530), (50, 640), (0, 640)
]
# 外围保留 100% 原图精确 Alpha，根部伸进右肩后方约 20px（从 plate_back_cm 补全）
far_L_roi = poly_mask(far_L_poly, feather=2.0)
far_L_a = np.maximum(orig_a * (1.0 - body_fg_f), back_fg_f * body_fg_f * 0.9) * far_L_roi
far_L_rgb = np.where((orig_a[:, :, None] > 0.4) & (body_fg_f[:, :, None] < 0.3), orig_rgb, plate_back_cm)
save_rgba(far_L_rgb, far_L_a, "layers/hair/hair_back_far_L.png")

# 2. hair_back_mid_L.png (左侧中层主飘散长发束，位于最外侧发束下方、右臂后方)
mid_L_poly = [
    (0, 480), (140, 430), (310, 310), (420, 285),
    (440, 380), (260, 560), (175, 640), (0, 640)
]
mid_L_roi = poly_mask(mid_L_poly, feather=2.0)
mid_L_a = np.maximum(orig_a * (1.0 - body_fg_f), back_fg_f * body_fg_f) * mid_L_roi
mid_L_rgb = np.where((orig_a[:, :, None] > 0.4) & (body_fg_f[:, :, None] < 0.3), orig_rgb, plate_back_cm)
save_rgba(mid_L_rgb, mid_L_a, "layers/hair/hair_back_mid_L.png")

# 3. hair_back_main.png (完整连续的后发主底盘，完美补全被头、颈、身体遮挡的区域！)
back_main_poly = [
    (460, 25), (650, 15), (785, 95), (795, 250),
    (770, 480), (800, 640), (350, 640), (360, 420),
    (395, 250), (420, 120)
]
back_main_roi = poly_mask(back_main_poly, feather=2.5)
# 使用 plate_back_cm 完整底盘，外边缘叠加原图 Alpha 避免超出原图外部剪影
# 注意在身体与头部遮挡的内部区域，orig_a 本身就是 1.0，所以 orig_a * back_fg_f 既保留完整内部补绘，又严格贴合原图外剪影！
back_main_a = back_fg_f * np.maximum(orig_a, body_fg_f) * back_main_roi
save_rgba(plate_back_cm, back_main_a, "layers/hair/hair_back_main.png")

# 4. hair_back_R_inner.png (画面右侧垂落的后发内层，角色左侧)
back_R_in_poly = [
    (605, 290), (745, 260), (765, 450), (792, 640), (618, 640), (600, 480)
]
back_R_in_roi = poly_mask(back_R_in_poly, feather=2.0)
back_R_in_a = np.maximum(orig_a * (1.0 - body_fg_f * 0.8), back_fg_f * 0.85) * back_R_in_roi * orig_a
back_R_in_rgb = np.where(body_fg_f[:, :, None] < 0.25, orig_rgb, plate_back_cm)
save_rgba(back_R_in_rgb, back_R_in_a, "layers/hair/hair_back_R_inner.png")

# 5. hair_back_R_outer.png (画面右侧最外侧飘起发梢，含右下角优雅飘出的发尖)
back_R_out_poly = [
    (715, 220), (805, 230), (795, 460), (905, 620),
    (895, 640), (745, 640), (695, 470), (705, 310)
]
back_R_out_roi = poly_mask(back_R_out_poly, feather=2.0)
back_R_out_a = orig_a * back_R_out_roi
save_rgba(orig_rgb, back_R_out_a, "layers/hair/hair_back_R_outer.png")

# 6. hair_back_top_wisps.png (左上方独立飘起的一根细长弧形发丝)
top_wisp_poly = [
    (305, 250), (380, 145), (505, 65), (512, 92),
    (410, 175), (328, 255)
]
top_wisp_roi = poly_mask(top_wisp_poly, feather=1.5)
save_rgba(orig_rgb, orig_a * top_wisp_roi, "layers/hair/hair_back_top_wisps.png")

# =========================================================
# B. 前发、头顶发冠、左右垂落侧发与半透明刘海 8 层 (z_order: 58 ~ 72)
# =========================================================

# 7. hair_top_crown.png (头顶发冠与极亮高光弧顶)
crown_poly = [
    (455, 115), (520, 42), (615, 14), (710, 28),
    (778, 88), (795, 165), (735, 165), (675, 118),
    (610, 102), (550, 128), (495, 170)
]
crown_roi = poly_mask(crown_poly, feather=2.5)
save_rgba(orig_rgb, orig_a * crown_roi, "layers/hair/hair_top_crown.png")

# 为了精准提取覆盖在衣服、身体和脸颊前方的垂落侧发，计算原图与无垂发底图(plate_face & plate_body)的差异！
diff_vs_face = np.linalg.norm(orig_rgb.astype(np.float32) - plate_face.astype(np.float32), axis=2)
diff_vs_body = np.linalg.norm(orig_rgb.astype(np.float32) - plate_body.astype(np.float32), axis=2)

# 在衣服上方垂落的银灰色发束特征：色相低饱和度（银灰/灰棕），与粉色/红色衣服色差大
hsv_orig = cv2.cvtColor(orig_rgb, cv2.COLOR_RGB2HSV)
orig_sat = hsv_orig[:, :, 1].astype(np.float32)
orig_r = orig_rgb[:, :, 0].astype(np.float32)
orig_g = orig_rgb[:, :, 1].astype(np.float32)
orig_b = orig_rgb[:, :, 2].astype(np.float32)
# 非红色丝带、非明显粉色衣服的银灰发丝判断
is_silver_hair = ((orig_r - orig_b) < 28.0) & (orig_sat < 68.0)

# 8. hair_side_R_outer.png (画面左侧最外侧长垂发束，从头顶左侧垂落胸前并向左下弯钩)
side_R_out_poly = [
    (475, 95), (518, 95), (455, 250), (452, 395),
    (482, 515), (465, 580), (420, 610), (402, 595),
    (435, 540), (415, 420), (370, 320), (392, 210)
]
side_R_out_roi = poly_mask(side_R_out_poly, feather=1.5)
# 在 y > 290（覆盖粉色衣服区域）结合银灰发丝判据与差分，精准剥离粉色底色不带丝毫粉边！
hair_over_cloth = np.clip((diff_vs_face - 12.0) / 28.0, 0.0, 1.0)
hair_over_cloth = np.maximum(hair_over_cloth, is_silver_hair.astype(np.float32) * np.clip((diff_vs_body - 14.0) / 25.0, 0.0, 1.0))
# 在 y <= 290 处发束本身完全位于前发实体内
y_grid = np.arange(H)[:, None].astype(np.float32)
upper_solid = np.clip((305.0 - y_grid) / 25.0, 0.0, 1.0)
side_R_out_a = orig_a * side_R_out_roi * np.maximum(upper_solid, hair_over_cloth)
# 轻度闭运算消除发束内部高光小洞
sro_bin = (side_R_out_a > 0.25).astype(np.uint8)
sro_bin = cv2.morphologyEx(sro_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
side_R_out_a = np.maximum(side_R_out_a, cv2.GaussianBlur(sro_bin.astype(np.float32), (3, 3), 0.8) * side_R_out_roi) * orig_a
save_rgba(orig_rgb, side_R_out_a, "layers/hair/hair_side_R_outer.png")

# 9. hair_side_R_inner.png (画面左侧紧贴脸颊内侧长垂发束，向右下方弧形收尾)
side_R_in_poly = [
    (505, 105), (545, 120), (522, 225), (520, 315),
    (536, 445), (528, 560), (485, 615), (445, 612),
    (465, 545), (465, 420), (445, 295), (468, 185)
]
side_R_in_roi = poly_mask(side_R_in_poly, feather=1.5)
side_R_in_a = orig_a * side_R_in_roi * np.maximum(upper_solid * np.clip((diff_vs_face - 10.0) / 25.0, 0.0, 1.0), hair_over_cloth)
# 顶部根部 y < 220 与脸颊左缘处直接保留实体发丝
root_R_in = poly_mask([(488, 110), (542, 120), (522, 250), (510, 325), (455, 315), (462, 185)], feather=2.0)
side_R_in_a = np.maximum(side_R_in_a, orig_a * root_R_in * np.clip((diff_vs_face - 8.0) / 22.0, 0.0, 1.0))
# 排除已经归入 side_R_outer 的纯外侧部分，同时保留根部 10px 自然重叠
sri_bin = (side_R_in_a > 0.22).astype(np.uint8)
sri_bin = cv2.morphologyEx(sri_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
side_R_in_a = np.maximum(side_R_in_a, cv2.GaussianBlur(sri_bin.astype(np.float32), (3, 3), 0.8) * side_R_in_roi) * orig_a
save_rgba(orig_rgb, side_R_in_a, "layers/hair/hair_side_R_inner.png")

# 10. hair_side_L_main.png (画面右侧紧贴左脸颊垂下的长侧发束)
side_L_poly = [
    (718, 120), (792, 145), (768, 320), (748, 510),
    (775, 640), (632, 640), (630, 440), (648, 310),
    (698, 255), (722, 180)
]
side_L_roi = poly_mask(side_L_poly, feather=1.8)
# 在右侧靠近衣服的边缘 (x < 650, y > 380) 剔除粉色衣襟，保留纯发束
side_L_a = orig_a * side_L_roi * np.where((np.arange(W)[None, :] < 655) & (y_grid > 370),
                                          np.maximum(is_silver_hair.astype(np.float32), np.clip((diff_vs_body - 16.0) / 28.0, 0.0, 1.0)),
                                          1.0)
save_rgba(orig_rgb, side_L_a, "layers/hair/hair_side_L_main.png")

# =========================================================
# 半透明透眼刘海精确解混 (hair_front_R, hair_front_center, hair_front_L)
# 关键修复：在眼睛覆盖区域，绝不直接复制被红眼染色的 orig_rgb，
# 而是通过“发丝本色去红解混 + 半透明 Alpha 提取”，确保刘海独立移动或闭眼时绝不带出红眼残影！
# =========================================================
luma_orig = 0.299 * orig_r + 0.587 * orig_g + 0.114 * orig_b
luma_pf = 0.299 * plate_face[:, :, 0] + 0.587 * plate_face[:, :, 1] + 0.114 * plate_face[:, :, 2]

# 标记双眼眼眶区域（可能污染刘海颜色的区域）
eye_R_zone = poly_mask([(534, 156), (572, 158), (608, 184), (606, 218), (575, 238), (538, 222), (532, 186)], feather=2.0)
eye_L_zone = poly_mask([(634, 222), (678, 226), (716, 252), (714, 282), (672, 300), (636, 280), (632, 248)], feather=2.0)
eye_zones = np.clip(eye_R_zone + eye_L_zone, 0.0, 1.0)

# 计算纯银灰发丝本色（将眼睛区域的像素用自然暖银灰中值色平滑替代，彻底消除红眼染色且不发白！）
hair_neutral = np.zeros_like(orig_rgb, dtype=np.float32)
est_hair_luma = np.clip(luma_orig * 0.72 + 52.0, 96.0, 175.0)
hair_neutral[:, :, 0] = np.clip(est_hair_luma * 1.03, 0, 255)
hair_neutral[:, :, 1] = np.clip(est_hair_luma * 0.97, 0, 255)
hair_neutral[:, :, 2] = np.clip(est_hair_luma * 0.95, 0, 255)
# 仅在眼睛覆盖区使用去红解混后的纯银灰发丝色，额头与脸颊区保留 100% 原图银灰发色！
bangs_clean_rgb = (hair_neutral * eye_zones[:, :, None] + orig_rgb * (1.0 - eye_zones[:, :, None])).astype(np.uint8)

# 精确计算刘海 Alpha：
# 1) 非眼区（额头、眉心、鼻梁）：通过与无刘海 plate_face 的色差提取精准发丝
bangs_diff_alpha = np.clip((diff_vs_face - 12.0) / 48.0, 0.0, 1.0)
# 2) 眼睛覆盖区：只提取真正覆盖在眼睛上的银灰发丝（比 plate_face 明显偏亮的部分），半透明系数上限 0.45，保持透眼深邃感！
bright_hair_over_eye = np.clip((luma_orig - luma_pf - 12.0) / 85.0, 0.0, 0.45)
# 在眼区用 bright_hair_over_eye，在非眼区用 bangs_diff_alpha
bangs_alpha_raw = bangs_diff_alpha * (1.0 - eye_zones) + bright_hair_over_eye * eye_zones
# 上部发根处 (y < 148) 平滑过渡到完全不透明 1.0（确保连接头顶无断层）
root_solid = np.clip((152.0 - y_grid) / 22.0, 0.0, 1.0)
bangs_alpha = np.maximum(bangs_alpha_raw, root_solid) * orig_a

# 11. hair_front_R.png (右侧刘海，覆盖右眼上方)
front_R_poly = [
    (520, 88), (602, 76), (604, 175), (588, 248),
    (542, 242), (518, 195), (512, 135)
]
front_R_roi = poly_mask(front_R_poly, feather=2.0)
save_rgba(bangs_clean_rgb, bangs_alpha * front_R_roi, "layers/hair/hair_front_R.png")

# 12. hair_front_center.png (中央眉心主刘海)
front_C_poly = [
    (586, 74), (654, 84), (656, 200), (632, 282),
    (594, 275), (584, 195)
]
front_C_roi = poly_mask(front_C_poly, feather=2.0)
save_rgba(bangs_clean_rgb, bangs_alpha * front_C_roi, "layers/hair/hair_front_center.png")

# 13. hair_front_L.png (左侧刘海，覆盖左眼上方)
front_L_poly = [
    (640, 86), (735, 118), (740, 210), (705, 305),
    (642, 295), (632, 210)
]
front_L_roi = poly_mask(front_L_poly, feather=2.0)
save_rgba(bangs_clean_rgb, bangs_alpha * front_L_roi, "layers/hair/hair_front_L.png")

# 14. hair_front_wisps.png (最前方跨过胸口丝带和脸侧的极细散落发丝)
wisps_roi = poly_mask([
    (495, 350), (545, 355), (620, 560), (605, 585),
    (520, 460), (490, 405)
], feather=1.5)
# 极细暗色发丝（在胸前粉色衣襟/蝴蝶结上方比 plate_face 明显更暗的细线）
wisp_dark = np.clip((luma_pf - luma_orig - 22.0) / 45.0, 0.0, 1.0)
# 排除红丝带本身
not_red = ((orig_r - np.maximum(orig_g, orig_b)) < 38.0).astype(np.float32)
wisps_a = wisp_dark * not_red * wisps_roi * orig_a
save_rgba(orig_rgb, wisps_a, "layers/hair/hair_front_wisps.png")

print("Stage 5 (14 Hair Layers) extraction complete!")
