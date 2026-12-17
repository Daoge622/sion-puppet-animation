# -*- coding: utf-8 -*-
"""
V3 黄金 13 层大师级无损拆层引擎 (v3_pipeline.py)

设计哲学：原画保真度、人物神态、纹理连续性与动画自然度至上，不凑图层数。
核心基础图层（13 层）+ 辅助表情替换素材（3 层）= 16 个极致纯净 RGBA PNG：
  z=10  hair/hair_back_flow_L.png    (左侧大幅飘散长发整体，连续零切割痕)
  z=15  hair/hair_back_main.png      (完整连续后发底盘，躯干/头部后方由 Nano Banana 补绘)
  z=18  hair/hair_back_R_tip.png     (右侧外侧飘起长发尖端)
  z=19  hair/hair_back_top_wisp.png  (左上独立飘起细长弧形发丝)
  z=25  body/body_and_clothes.png    (完整连续颈部+躯干+开衫+泡泡袖+袖口+内搭，零服饰拼接线)
  z=32  clothing/cloth_ribbon_R.png  (左侧飘动红丝带)
  z=34  clothing/cloth_ribbon_L.png  (右侧飘动红丝带)
  z=36  clothing/cloth_ribbon_bow.png(胸前中央蝴蝶结)
  z=45  face/head_face.png           (完整原画本尊面部/下巴/双耳/双眼/嘴，仅额头隐藏区补绘)
  z=55  hair/hair_side_R_outer.png   (左侧最外侧长垂发束)
  z=58  hair/hair_side_R_inner.png   (左侧贴脸长垂发束+胸前细发丝)
  z=62  hair/hair_side_L_main.png    (右侧贴脸垂落主长发束)
  z=66  hair/hair_front_bangs.png    (完整连续前发刘海+头顶发冠，平滑解混无硬边横线)

辅助表情替换素材（叠加于 head_face 与 hair_front_bangs 之间）：
  expressions/blink/eyes_half.png    (双眼自然半闭过渡帧)
  expressions/blink/eyes_closed.png  (双眼自然完全闭合)
  expressions/other/mouth_smile.png  (温柔微笑嘴)
"""
import os
import shutil
import cv2
import numpy as np
from v2_common import BASE, load_all_sources, poly_mask, color_match_affine, save_layer_rgba

# 彻底清理旧 layers/ 和 expressions/，不留任何历史碎片文件
for folder in ["layers", "expressions"]:
    p = os.path.join(BASE, folder)
    if os.path.exists(p):
        shutil.rmtree(p)
for sub in ["layers/body", "layers/clothing", "layers/face", "layers/hair", "expressions/blink", "expressions/other"]:
    os.makedirs(os.path.join(BASE, sub), exist_ok=True)

orig_rgba, orig_rgb, orig_a, orig_white, plates = load_all_sources()
H, W = orig_rgb.shape[:2]
y_grid, x_grid = np.mgrid[0:H, 0:W].astype(np.float32)

plate_face = plates["face_neck"]
plate_body = plates["body_clothes"]
plate_back = plates["back_hair"]
plate_closed = plates["expr_closed"]
plate_half = plates["expr_half"]

# 局部色彩精确校准（仅用于被遮挡隐藏区与原图可见区的无缝衔接）
cheek_ref = poly_mask((H, W), [(528, 240), (562, 244), (632, 290), (620, 320), (566, 318), (534, 278)]) > 0.5
plate_face_cm   = color_match_affine(plate_face, orig_rgb, cheek_ref)
plate_closed_cm = color_match_affine(plate_closed, orig_rgb, cheek_ref)
plate_half_cm   = color_match_affine(plate_half, orig_rgb, cheek_ref)

pink_ref = poly_mask((H, W), [(550, 445), (618, 445), (618, 535), (550, 535)]) > 0.5
plate_body_cm = color_match_affine(plate_body, orig_rgb, pink_ref)

hair_ref = poly_mask((H, W), [(695, 360), (748, 360), (755, 520), (700, 520)]) > 0.5
plate_back_cm = color_match_affine(plate_back, orig_rgb, hair_ref)

# 基础色度与亮度特征
hsv_orig = cv2.cvtColor(orig_rgb, cv2.COLOR_RGB2HSV)
o_s = hsv_orig[:, :, 1].astype(np.float32)
o_r, o_g, o_b = orig_rgb[:, :, 0].astype(np.float32), orig_rgb[:, :, 1].astype(np.float32), orig_rgb[:, :, 2].astype(np.float32)
luma_orig = 0.299 * o_r + 0.587 * o_g + 0.114 * o_b
luma_pf   = 0.299 * plate_face_cm[:, :, 0] + 0.587 * plate_face_cm[:, :, 1] + 0.114 * plate_face_cm[:, :, 2]

diff_orig_face = np.linalg.norm(orig_rgb.astype(np.float32) - plate_face_cm.astype(np.float32), axis=2)
diff_orig_body = np.linalg.norm(orig_rgb.astype(np.float32) - plate_body_cm.astype(np.float32), axis=2)

# 服饰前景轮廓（来自 plate_body，填充内部高光小洞）
pb_gray = cv2.cvtColor(plate_body, cv2.COLOR_RGB2GRAY)
pb_sat  = np.max(plate_body, axis=2).astype(np.int16) - np.min(plate_body, axis=2).astype(np.int16)
body_fg = ((pb_gray < 251) | (pb_sat > 4)).astype(np.uint8)
body_fg[:292, :] = 0
body_fg = cv2.morphologyEx(body_fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(body_fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
body_fg_clean = np.zeros_like(body_fg)
for c in cnts:
    if cv2.contourArea(c) > 500:
        cv2.drawContours(body_fg_clean, [c], -1, 1, -1)
body_fg_f = cv2.GaussianBlur(body_fg_clean.astype(np.float32), (3, 3), 0.7)

# 后发前景轮廓（来自 plate_back）
pbk_gray = cv2.cvtColor(plate_back, cv2.COLOR_RGB2GRAY)
pbk_sat  = np.max(plate_back, axis=2).astype(np.int16) - np.min(plate_back, axis=2).astype(np.int16)
back_fg = ((pbk_gray < 252) | (pbk_sat > 3)).astype(np.uint8)
back_fg = cv2.morphologyEx(back_fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
nl, lbl, st, _ = cv2.connectedComponentsWithStats(back_fg)
back_fg_clean = np.zeros_like(back_fg)
for i in range(1, nl):
    if st[i, cv2.CC_STAT_AREA] > 200:
        back_fg_clean[lbl == i] = 1
back_fg_f = cv2.GaussianBlur(back_fg_clean.astype(np.float32), (3, 3), 0.7)

# =========================================================================
# 1. 精确提取红丝带与蝴蝶结（限定 ROI，绝不误检粉色泡泡袖！）
# =========================================================================
def detect_ribbon_mask(rgb_u8, ref_no_ribbon_u8):
    hsv = cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2HSV)
    h = hsv[:, :, 0]
    r, g, b = rgb_u8[:, :, 0].astype(np.float32), rgb_u8[:, :, 1].astype(np.float32), rgb_u8[:, :, 2].astype(np.float32)
    is_red = (h <= 18) | (h >= 162)
    redness = r - np.maximum(g, b)
    diff = np.linalg.norm(rgb_u8.astype(np.float32) - ref_no_ribbon_u8.astype(np.float32), axis=2)
    sc = np.clip((redness - 34.0) / 24.0, 0.0, 1.0) * np.clip((diff - 16.0) / 28.0, 0.0, 1.0) * is_red.astype(np.float32)
    m = (sc > 0.28).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0.6)

ribbon_orig_raw = detect_ribbon_mask(orig_rgb, plate_body_cm)
ribbon_pf_raw   = detect_ribbon_mask(plate_face_cm, plate_body_cm)
ribbon_R_roi = poly_mask((H, W), [(496, 404), (434, 435), (344, 505), (328, 640), (396, 640), (406, 520), (476, 445), (508, 425)], feather=1.5)
ribbon_L_roi = poly_mask((H, W), [(490, 424), (532, 424), (578, 540), (666, 625), (662, 640), (568, 640), (498, 545), (484, 455)], feather=1.5)
bow_roi      = poly_mask((H, W), [(448, 378), (562, 392), (558, 456), (488, 452), (446, 420)], feather=1.5)

ribbon_roi_all = np.clip(ribbon_R_roi + ribbon_L_roi + bow_roi, 0.0, 1.0)
ribbon_orig_m  = ribbon_orig_raw * ribbon_roi_all
ribbon_full_m  = np.maximum(ribbon_orig_raw, ribbon_pf_raw) * ribbon_roi_all
ribbon_rgb     = np.where(ribbon_orig_m[:, :, None] > 0.35, orig_rgb, plate_face_cm)

save_layer_rgba(ribbon_rgb, ribbon_full_m * ribbon_R_roi, "layers/clothing/cloth_ribbon_R.png")
save_layer_rgba(ribbon_rgb, ribbon_full_m * ribbon_L_roi, "layers/clothing/cloth_ribbon_L.png")
save_layer_rgba(ribbon_rgb, ribbon_full_m * bow_roi,      "layers/clothing/cloth_ribbon_bow.png")

# =========================================================================
# 2. 前侧长垂发 3 层 (hair_side_R_outer, hair_side_R_inner, hair_side_L_main)
# =========================================================================
is_silver_hair = ((o_r - o_b) < 26.0) & (o_s < 62.0)
is_dark_wisp   = (luma_orig < 168.0) & ((o_r - o_b) < 34.0) & (o_s < 75.0)
hair_color_gate = (is_silver_hair | is_dark_wisp).astype(np.float32)
hair_over_cloth = hair_color_gate * np.clip((diff_orig_body - 12.0) / 22.0, 0.0, 1.0)
hair_over_cloth *= (1.0 - np.clip(ribbon_orig_m * 1.5, 0.0, 1.0))
upper_solid = np.clip((305.0 - y_grid) / 22.0, 0.0, 1.0)

# 2.1 hair_side_R_outer.png (z=55) - 严禁大核闭运算吞入粉衣，严格色度门控净化！
sro_roi = poly_mask((H, W), [
    (470, 92), (518, 92), (460, 245), (455, 395),
    (484, 515), (466, 582), (420, 612), (400, 596),
    (434, 540), (414, 420), (368, 320), (390, 210)
], feather=1.2)
# 在衣服覆盖区 (y > 300) 使用 R-G 区分粉色衣服与暖银发（粉色/红丝带 R-G 显著大，暖银发 R-G 小且低饱和！）
cloth_zone_gate = np.where(y_grid > 300, (((o_r - o_g) < 18.0) & ((o_r - o_b) < 34.0) & (o_s < 64.0)).astype(np.float32), 1.0)
sro_a = orig_a * sro_roi * np.maximum(upper_solid, hair_over_cloth) * cloth_zone_gate
sro_a = cv2.GaussianBlur(sro_a, (3, 3), 0.5) * orig_a
save_layer_rgba(orig_rgb, sro_a, "layers/hair/hair_side_R_outer.png")

# 2.2 hair_side_R_inner.png (z=58) - 严禁吞入粉色开衫或红丝带像素！
sri_roi = poly_mask((H, W), [
    (498, 102), (546, 118), (524, 225), (522, 315),
    (542, 425), (605, 545), (590, 565), (532, 480),
    (528, 568), (484, 618), (442, 614), (462, 542),
    (462, 420), (444, 295), (464, 185)
], feather=1.2)
wisp_extra = np.clip((luma_pf - luma_orig - 20.0) / 38.0, 0.0, 1.0) * (1.0 - np.clip(ribbon_orig_m * 1.5, 0.0, 1.0))
sri_raw = np.maximum(np.maximum(upper_solid * np.clip((diff_orig_face - 8.0) / 22.0, 0.0, 1.0), hair_over_cloth), wisp_extra)
sri_a = orig_a * sri_roi * sri_raw * np.where(y_grid > 305, np.maximum(cloth_zone_gate, (wisp_extra > 0.35).astype(np.float32)), 1.0)
sri_a = cv2.GaussianBlur(sri_a, (3, 3), 0.5) * orig_a
save_layer_rgba(orig_rgb, sri_a, "layers/hair/hair_side_R_inner.png")

# 2.3 hair_side_L_main.png (z=62)
sl_roi = poly_mask((H, W), [
    (718, 120), (795, 145), (770, 320), (750, 510),
    (778, 640), (626, 640), (626, 435), (648, 308),
    (698, 255), (722, 180)
], feather=1.2)
sl_filter = np.where((x_grid < 658) & (y_grid > 370),
                     np.maximum(is_silver_hair.astype(np.float32), np.clip((diff_orig_body - 16.0) / 26.0, 0.0, 1.0)),
                     1.0)
sl_a = orig_a * sl_roi * sl_filter
save_layer_rgba(orig_rgb, sl_a, "layers/hair/hair_side_L_main.png")

# =========================================================================
# 3. 完整连续前发刘海+头顶发冠 (hair_front_bangs.png, z=66) & 原画本尊面部 (head_face.png, z=45)
# 关键突破：
# - 合并左/中/右刘海与头顶发冠为单一连续柔性图层，彻底消除发束间切割痕与头顶接缝！
# - 用宽羽化平滑色度解混（sigma=6px），彻底消除 V2 中左眼上方那条多边形硬切白线！
# - head_face 保留 100% 原画本尊双眼、睫毛、眼神光、嘴巴与下巴轮廓，彻底消除眼眶白边与重影！
# =========================================================================
# 柔和眼区权重（宽羽化，绝无硬边横线！）
eye_R_soft = poly_mask((H, W), [(530, 154), (572, 158), (608, 184), (608, 224), (574, 244), (534, 224), (528, 184)], feather=7.0)
eye_L_soft = poly_mask((H, W), [(630, 222), (678, 228), (718, 256), (718, 288), (672, 306), (632, 282), (628, 248)], feather=7.0)
eye_soft_zone = np.clip(eye_R_soft + eye_L_soft, 0.0, 1.0)

# 逐列采样上方纯净暖银灰发色，作为眼区半透明发丝的纯净本色（绝不带红眼染色）
col_hair_rgb = np.zeros((W, 3), dtype=np.float32)
for x in range(450, 800):
    strip = orig_rgb[132:156, x, :].astype(np.float32)
    col_hair_rgb[x] = np.median(strip, axis=0)
col_hair_rgb = cv2.GaussianBlur(col_hair_rgb[None, :, :], (1, 15), 3.0)[0]
C_hair_pure = np.clip(np.broadcast_to(col_hair_rgb[None, :, :], (H, W, 3)) * 0.94, 105.0, 225.0)

# 仅在眼区中真正存在暗色虹膜/睫毛的像素处平滑过渡到纯净发丝本色（避免在亮皮肤上硬切！）
dark_eye_weight = np.clip((180.0 - luma_pf) / 90.0, 0.0, 1.0) * eye_soft_zone
bangs_rgb = (C_hair_pure * dark_eye_weight[:, :, None] + orig_rgb.astype(np.float32) * (1.0 - dark_eye_weight[:, :, None])).astype(np.uint8)

# 精确计算纯净刘海 Alpha（彻底杜绝刘海层带出眼眶、下眼线或瞳孔高光形状！）：
# 1) 额头与发冠上部 (y < 154)：完全不透明 1.0，100% 原画发冠与刘海根部
# 2) 眼区下半部与下眼线处直接衰减归零（真实刘海尖端仅垂落至眼睛上半部！）
# 3) 眼区上半部发丝：仅保留顺着发丝垂直方向的银灰亮条纹，绝不触发眼眶弧线或圆点高光！
root_crown_solid = np.clip((154.0 - y_grid) / 18.0, 0.0, 1.0)

# 构造精确的“刘海尖端自然垂落边界”（超过此边界的眼眶下缘、下眼线与瞳孔高光强制 alpha=0！）
bangs_lower_limit = poly_mask((H, W), [
    (445, 130), (512, 42), (618, 12), (718, 28),
    (782, 88), (796, 172), (740, 210), (705, 255),
    (672, 248), (642, 232), (622, 278), (596, 268),
    (586, 195), (562, 188), (532, 178), (492, 168)
], feather=4.0)

# 垂直方向发丝增强（沿 y 方向平滑、消除水平眼线与点状高光误触发）
luma_diff_v = cv2.GaussianBlur(np.maximum(luma_orig - luma_pf - 12.0, 0.0), (1, 9), 2.5)
alpha_eye_wisps  = np.clip(luma_diff_v / 88.0, 0.0, 0.45)
alpha_skin_bangs = np.clip((diff_orig_face - 12.0) / 42.0, 0.0, 1.0)
bangs_alpha_raw  = alpha_eye_wisps * dark_eye_weight + alpha_skin_bangs * (1.0 - dark_eye_weight)
bangs_alpha_raw  = np.maximum(bangs_alpha_raw, root_crown_solid)

bangs_final_a = bangs_alpha_raw * bangs_lower_limit * orig_a
save_layer_rgba(bangs_rgb, bangs_final_a, "layers/hair/hair_front_bangs.png")

# 精确逆向 Alpha-Over 解混眼区与脸部底图：
# 对逆解混结果施加基于 plate_face_cm 的下界平滑保护，防止高 alpha 处出现过黑条纹！
a_b = bangs_final_a[:, :, None]
denom = np.maximum(1.0 - a_b, 0.35)
face_unmixed_raw = (orig_rgb.astype(np.float32) - a_b * bangs_rgb.astype(np.float32)) / denom
# 物理下界保护：在非深色虹膜/睫毛处（plate_face 较亮的皮肤区域），逆解混结果不低于 plate_face_cm - 14
skin_floor = np.maximum(plate_face_cm.astype(np.float32) - 14.0, 0.0)
bright_skin_gate = np.clip((luma_pf - 135.0) / 55.0, 0.0, 1.0)[:, :, None]
face_unmixed = np.where(bright_skin_gate > 0.2, np.maximum(face_unmixed_raw, skin_floor * bright_skin_gate), face_unmixed_raw)
face_unmixed = np.clip(face_unmixed, 0.0, 255.0)

# 在刘海较厚重的额头上方（bangs_final_a > 0.42）平滑切换到 plate_face_cm（完整洁净额头与双眉！）
forehead_inpaint_w = np.clip((bangs_final_a - 0.38) / 0.30, 0.0, 1.0)
forehead_inpaint_w *= np.clip((242.0 - y_grid) / 28.0, 0.0, 1.0) * (1.0 - dark_eye_weight * 0.92)
head_face_rgb = (plate_face_cm.astype(np.float32) * forehead_inpaint_w[:, :, None] +
                 face_unmixed * (1.0 - forehead_inpaint_w[:, :, None])).astype(np.uint8)

# 精确贴合原图下巴、脸颊与双耳的 head_face 轮廓（与 orig_face_grid.png 逐像素对齐）
head_face_poly = [
    (586, 86), (634, 82), (682, 106), (732, 140), (742, 188),
    (722, 245), (706, 278), (704, 298), (682, 314), (656, 319),
    (626, 326), (588, 324), (563, 320), (543, 289), (528, 265),
    (520, 240), (514, 195), (518, 160), (534, 156), (546, 134)
]
head_face_mask = poly_mask((H, W), head_face_poly, feather=0.8)
save_layer_rgba(head_face_rgb, head_face_mask, "layers/face/head_face.png")

# =========================================================================
# 4. 完整连续躯干、颈部与上身服饰整体 (body/body_and_clothes.png, z=25)
# 彻底消除一切开衫、袖子、袖口、领口、内搭之间的拼接线！
# 可见区 100% 直接保留 orig_rgb，仅被前垂发/红丝带/下巴遮挡的隐藏区无缝融合补绘！
# =========================================================================
neck_ext_m = poly_mask((H, W), [(520, 295), (618, 305), (602, 355), (595, 405), (500, 405), (495, 340)], feather=1.0)
# 精确裁除 plate_body 右上角的短发梢残留（x > 656 或 (x > 612 & y < 372)），只保留纯净躯干与服饰！
body_valid_roi = poly_mask((H, W), [
    (75, 640), (75, 460), (260, 285), (618, 285),
    (618, 368), (656, 420), (656, 640)
], feather=1.5)
body_clothes_m = np.maximum(body_fg_f * body_valid_roi, neck_ext_m)
# 贴透明背景的左侧泡泡袖/袖口外缘严格锁定 orig_a，保证黑/白/彩底零白边！
body_clothes_m = np.where((x_grid < 330) & (y_grid > 300), np.minimum(body_clothes_m, orig_a), body_clothes_m)

# 构造精确隐藏区补绘：
# - 颈部被下巴遮挡的上方隐藏区 (head_face_mask > 0.72)：用去下巴黑线的颈部纯肤色
chin_strip = poly_mask((H, W), [(524, 292), (625, 302), (622, 330), (522, 326)]) > 0.5
neck_clean_plate = cv2.inpaint(plate_face_cm, (chin_strip.astype(np.uint8) * 255), 9, cv2.INPAINT_TELEA)
neck_occ = cv2.GaussianBlur((head_face_mask > 0.72).astype(np.float32), (5, 5), 1.2)

# - 服饰被前垂发或实际红丝带/蝴蝶结完全遮挡的隐藏区：用色彩校准后的 plate_body_cm
top_cloth_occ = np.maximum(np.maximum(sro_a, sri_a), np.maximum(sl_a, ribbon_full_m))
cloth_occ = cv2.GaussianBlur((top_cloth_occ > 0.55).astype(np.float32), (5, 5), 1.2)

body_clothes_rgb = (plate_body_cm * cloth_occ[:, :, None] + orig_rgb * (1.0 - cloth_occ[:, :, None])).astype(np.uint8)
body_clothes_rgb = (neck_clean_plate * neck_occ[:, :, None] + body_clothes_rgb * (1.0 - neck_occ[:, :, None])).astype(np.uint8)
save_layer_rgba(body_clothes_rgb, body_clothes_m, "layers/body/body_and_clothes.png")

# =========================================================================
# 5. 后发 4 层 (hair_back_flow_L, hair_back_main, hair_back_R_tip, hair_back_top_wisp)
# 合并左侧大飘发消除发束切割痕；可见区 100% 原图；外轮廓 100% 锁定 orig_a！
# =========================================================================
body_head_occ = np.clip(body_clothes_m + head_face_mask, 0.0, 1.0)
back_exact_rgb = (plate_back_cm * body_head_occ[:, :, None] + orig_rgb * (1.0 - body_head_occ[:, :, None])).astype(np.uint8)

# 5.1 hair_back_flow_L.png (z=10) - 完整连续的左侧飘散长发整体
flow_L_roi = poly_mask((H, W), [
    (0, 315), (170, 285), (395, 238), (435, 288),
    (445, 390), (265, 565), (185, 640), (0, 640)
], feather=1.5)
flow_L_a = np.where(body_clothes_m < 0.2, orig_a, back_fg_f * 0.95) * flow_L_roi
save_layer_rgba(back_exact_rgb, flow_L_a, "layers/hair/hair_back_flow_L.png")

# 5.2 hair_back_main.png (z=15) - 完整连续后发底盘
back_main_roi = poly_mask((H, W), [
    (445, 20), (655, 12), (790, 95), (798, 255),
    (780, 480), (806, 640), (345, 640), (358, 420),
    (392, 250), (418, 120)
], feather=1.8)
back_main_a = back_fg_f * np.maximum(orig_a, body_head_occ) * back_main_roi
back_main_a = np.where(body_head_occ < 0.2, np.minimum(back_main_a, orig_a), back_main_a)
save_layer_rgba(back_exact_rgb, back_main_a, "layers/hair/hair_back_main.png")

# 5.3 hair_back_R_tip.png (z=18) - 右侧外侧优雅飘起尖端
back_R_tip_roi = poly_mask((H, W), [
    (715, 220), (805, 230), (795, 460), (905, 620),
    (895, 640), (745, 640), (695, 470), (705, 310)
], feather=1.5)
save_layer_rgba(orig_rgb, orig_a * back_R_tip_roi, "layers/hair/hair_back_R_tip.png")

# 5.4 hair_back_top_wisp.png (z=19) - 左上独立细长弧形发丝
top_wisp_roi = poly_mask((H, W), [
    (305, 250), (380, 145), (505, 65), (512, 92), (410, 175), (328, 255)
], feather=1.2)
save_layer_rgba(orig_rgb, orig_a * top_wisp_roi, "layers/hair/hair_back_top_wisp.png")

# =========================================================================
# 6. 3 个辅助表情替换素材（外扩 8px 完整包络原眼眶与下眼线，杜绝眨眼露原眼线或高光！）
# =========================================================================
# 核心不透明区必须完整覆盖原图上睫毛、下眼线及眼角高光（外扩 6~8px），外围再做平滑肤色羽化！
eye_R_core = poly_mask((H, W), [(526, 152), (574, 154), (612, 182), (612, 224), (576, 248), (532, 230), (524, 186)], feather=0.0)
eye_L_core = poly_mask((H, W), [(626, 218), (680, 222), (722, 252), (722, 290), (674, 312), (630, 288), (624, 248)], feather=0.0)
eyes_core_bin = ((eye_R_core + eye_L_core) > 0.5).astype(np.uint8)
# 向外膨胀 5px 再平滑羽化，确保原眼眶 100% 落在 alpha == 1.0 的核心覆盖区内，绝不漏出 1px 下眼线！
eyes_dil = cv2.dilate(eyes_core_bin, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
eyes_cov_m = np.maximum(eyes_core_bin.astype(np.float32), cv2.GaussianBlur(eyes_dil.astype(np.float32), (9, 9), 2.5))
# 限制不超出脸颊外轮廓 head_face_mask
eyes_cov_m *= head_face_mask

# 用 head_face_rgb 在眼眶内修补出与原图肤色 100% 一致的干净眼皮底色
clean_eyelid_skin = cv2.inpaint(head_face_rgb, (eyes_core_bin * 255), 11, cv2.INPAINT_TELEA)

# 6.1 eyes_closed.png（完整自然闭眼：100% 干净眼皮底色 + 精准柔和弧形闭眼睫毛）
lash_R = poly_mask((H, W), [(534, 188), (574, 202), (602, 222), (594, 234), (566, 220), (532, 208)], feather=1.5)
lash_L = poly_mask((H, W), [(636, 250), (676, 268), (706, 288), (696, 298), (664, 286), (634, 270)], feather=1.5)
luma_cl = 0.299 * plate_closed_cm[:, :, 0] + 0.587 * plate_closed_cm[:, :, 1] + 0.114 * plate_closed_cm[:, :, 2]
lash_s  = np.clip((148.0 - luma_cl) / 72.0, 0.0, 1.0) * np.clip(lash_R + lash_L, 0.0, 1.0)
closed_rgb = (plate_closed_cm * lash_s[:, :, None] + clean_eyelid_skin * (1.0 - lash_s[:, :, None])).astype(np.uint8)
save_layer_rgba(closed_rgb, eyes_cov_m, "expressions/blink/eyes_closed.png")

# 6.2 eyes_half.png（自然半闭眼过渡帧：内部为半闭眼，外缘与原画肤色无缝衔接，不漏原下眼线）
save_layer_rgba(plate_half_cm, eyes_cov_m, "expressions/blink/eyes_half.png")

# 6.3 mouth_smile.png（温柔微笑嘴替换，自带小块无缝肤色底盖住原嘴）
mouth_cov_m = poly_mask((H, W), [(568, 276), (596, 280), (595, 298), (567, 294)], feather=2.0)
save_layer_rgba(plate_closed_cm, mouth_cov_m, "expressions/other/mouth_smile.png")

print("V3 Master 13+3 Layer Pipeline Complete!")
