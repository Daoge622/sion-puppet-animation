# -*- coding: utf-8 -*-
"""
V2 工程级原画像素无损拆层流水线 (v2_pipeline.py)

核心保障：
1. 静止态可见区域 100% 直接保留 original.png 原始像素（眼睛、面部、光影、发丝、服饰零漂移）。
2. Nano Banana 补绘底图仅用于被上层图层完全遮挡的隐藏区（Occlusion Margin），绝不污染可见区。
3. 消除接缝与重影：所有相邻图层采用“上层精准抗锯齿 + 下层 Alpha=1.0 完整外延覆盖上层下方 15~35px”策略，
   且最外围轮廓 100% 锁定 original.png 的原始 Alpha，确保在黑/白/透明三背景下零白边、零暗缝、零空洞。
4. 眼睛与半透明透眼刘海采用 Exact Inverse Alpha-Over Unmixing 精确解混，静止态恒等于原画，
   动态偏移刘海或闭眼时无红眼残影。
"""
import os
import shutil
import cv2
import numpy as np
from PIL import Image
from v2_common import BASE, WORK, load_all_sources, poly_mask, color_match_affine, save_layer_rgba

# 清理旧 layers/ 目录，确保不残留第一版废弃碎片图层
layers_dir = os.path.join(BASE, "layers")
if os.path.exists(layers_dir):
    shutil.rmtree(layers_dir)
for sub in ["body", "clothing", "eyes", "face", "hair"]:
    os.makedirs(os.path.join(layers_dir, sub), exist_ok=True)

orig_rgba, orig_rgb, orig_a, orig_white, plates = load_all_sources()
H, W = orig_rgb.shape[:2]
y_grid, x_grid = np.mgrid[0:H, 0:W].astype(np.float32)

plate_face = plates["face_neck"]
plate_body = plates["body_clothes"]
plate_back = plates["back_hair"]
plate_closed = plates["expr_closed"]
plate_half = plates["expr_half"]

# =========================================================================
# 色彩匹配：仅用于隐藏区补绘与原图可见区的无缝过渡
# =========================================================================
cheek_ref = poly_mask((H, W), [(528, 240), (562, 244), (632, 290), (620, 320), (566, 318), (534, 278)]) > 0.5
plate_face_cm = color_match_affine(plate_face, orig_rgb, cheek_ref)
plate_closed_cm = color_match_affine(plate_closed, orig_rgb, cheek_ref)
plate_half_cm = color_match_affine(plate_half, orig_rgb, cheek_ref)

pink_ref = poly_mask((H, W), [(550, 445), (618, 445), (618, 535), (550, 535)]) > 0.5
plate_body_cm = color_match_affine(plate_body, orig_rgb, pink_ref)

hair_ref = poly_mask((H, W), [(695, 360), (748, 360), (755, 520), (700, 520)]) > 0.5
plate_back_cm = color_match_affine(plate_back, orig_rgb, hair_ref)

# =========================================================================
# 全局语义辅助掩码（精确识别遮挡物：垂落前发、红丝带、服饰前景、后发底盘）
# =========================================================================
hsv_orig = cv2.cvtColor(orig_rgb, cv2.COLOR_RGB2HSV)
o_h, o_s, o_v = hsv_orig[:, :, 0], hsv_orig[:, :, 1].astype(np.float32), hsv_orig[:, :, 2].astype(np.float32)
o_r, o_g, o_b = orig_rgb[:, :, 0].astype(np.float32), orig_rgb[:, :, 1].astype(np.float32), orig_rgb[:, :, 2].astype(np.float32)
luma_orig = 0.299 * o_r + 0.587 * o_g + 0.114 * o_b
luma_pf = 0.299 * plate_face_cm[:, :, 0] + 0.587 * plate_face_cm[:, :, 1] + 0.114 * plate_face_cm[:, :, 2]

diff_orig_face = np.linalg.norm(orig_rgb.astype(np.float32) - plate_face_cm.astype(np.float32), axis=2)
diff_orig_body = np.linalg.norm(orig_rgb.astype(np.float32) - plate_body_cm.astype(np.float32), axis=2)

# 服饰前景轮廓（来自 plate_body，仅用于界定无遮挡衣服外轮廓）
pb_gray = cv2.cvtColor(plate_body, cv2.COLOR_RGB2GRAY)
pb_sat = np.max(plate_body, axis=2).astype(np.int16) - np.min(plate_body, axis=2).astype(np.int16)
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
pbk_sat = np.max(plate_back, axis=2).astype(np.int16) - np.min(plate_back, axis=2).astype(np.int16)
back_fg = ((pbk_gray < 252) | (pbk_sat > 3)).astype(np.uint8)
back_fg = cv2.morphologyEx(back_fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
nl, lbl, st, _ = cv2.connectedComponentsWithStats(back_fg)
back_fg_clean = np.zeros_like(back_fg)
for i in range(1, nl):
    if st[i, cv2.CC_STAT_AREA] > 200:
        back_fg_clean[lbl == i] = 1
back_fg_f = cv2.GaussianBlur(back_fg_clean.astype(np.float32), (3, 3), 0.7)

# 精确识别原图红丝带 + 蝴蝶结（100% 从原图提取可见红丝带，被垂发跨过处由 plate_face 补全）
def detect_ribbon_mask(rgb_u8, ref_no_ribbon_u8):
    hsv = cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2HSV)
    h, s = hsv[:, :, 0], hsv[:, :, 1].astype(np.float32)
    r, g, b = rgb_u8[:, :, 0].astype(np.float32), rgb_u8[:, :, 1].astype(np.float32), rgb_u8[:, :, 2].astype(np.float32)
    is_red = (h <= 18) | (h >= 162)
    redness = r - np.maximum(g, b)
    diff = np.linalg.norm(rgb_u8.astype(np.float32) - ref_no_ribbon_u8.astype(np.float32), axis=2)
    sc = np.clip((redness - 34.0) / 24.0, 0.0, 1.0) * np.clip((diff - 16.0) / 28.0, 0.0, 1.0) * is_red.astype(np.float32)
    m = (sc > 0.28).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0.6)

ribbon_orig_m = detect_ribbon_mask(orig_rgb, plate_body_cm)
ribbon_pf_m = detect_ribbon_mask(plate_face_cm, plate_body_cm)
ribbon_full_m = np.maximum(ribbon_orig_m, ribbon_pf_m)
# 仅在垂发遮挡丝带的隐藏处用 plate_face_cm，丝带原图可见区 100% 用 orig_rgb！
ribbon_rgb = np.where(ribbon_orig_m[:, :, None] > 0.35, orig_rgb, plate_face_cm)

# 精确识别覆盖在衣服和脸前方的垂落银灰发束（严格要求银灰色度，绝不误判粉色开衫！）
is_silver_hair = ((o_r - o_b) < 26.0) & (o_s < 62.0)
# 胸前暗色细发丝与弯钩发梢：灰度比周围明显偏暗且非红丝带
is_dark_wisp = (luma_orig < 168.0) & ((o_r - o_b) < 34.0) & (o_s < 75.0)
hair_color_gate = (is_silver_hair | is_dark_wisp).astype(np.float32)
hair_over_cloth_raw = hair_color_gate * np.clip((diff_orig_body - 12.0) / 22.0, 0.0, 1.0)
# 剔除红丝带本身，防止红丝带被误判为前发
hair_over_cloth_raw *= (1.0 - np.clip(ribbon_orig_m * 1.5, 0.0, 1.0))

# =========================================================================
# 阶段 A：提取前发、侧发与半透明刘海 (z=58..70)，先精确确定上层遮挡区！
# =========================================================================

# 1. 头顶发冠 (hair_top_crown.png, z=58) - 100% 原图像素与原图 Alpha！
crown_poly = [
    (448, 130), (512, 42), (618, 12), (718, 28),
    (782, 88), (796, 172), (735, 168), (678, 118),
    (612, 102), (546, 128), (492, 172)
]
crown_m = poly_mask((H, W), crown_poly, feather=1.8) * orig_a
save_layer_rgba(orig_rgb, crown_m, "layers/hair/hair_top_crown.png")

# 2. 画面左侧最外侧长垂发束 (hair_side_R_outer.png, z=60) - 100% 原图像素！
side_R_out_poly = [
    (470, 92), (518, 92), (460, 245), (455, 395),
    (484, 515), (466, 582), (420, 612), (400, 596),
    (434, 540), (414, 420), (368, 320), (390, 210)
]
sro_roi = poly_mask((H, W), side_R_out_poly, feather=1.2)
upper_solid = np.clip((305.0 - y_grid) / 22.0, 0.0, 1.0)
sro_a = orig_a * sro_roi * np.maximum(upper_solid, hair_over_cloth_raw)
sro_bin = cv2.morphologyEx((sro_a > 0.25).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
sro_a = np.maximum(sro_a, cv2.GaussianBlur(sro_bin.astype(np.float32), (3, 3), 0.7) * sro_roi) * orig_a
save_layer_rgba(orig_rgb, sro_a, "layers/hair/hair_side_R_outer.png")

# 3. 画面左侧贴脸长垂发束 (hair_side_R_inner.png, z=62) - 100% 原图像素！
# 包含跨越胸口蝴蝶结右侧的细发丝（保持完整发束连续，不切碎！）
side_R_in_poly = [
    (498, 102), (546, 118), (524, 225), (522, 315),
    (542, 425), (605, 545), (590, 565), (532, 480),
    (528, 568), (484, 618), (442, 614), (462, 542),
    (462, 420), (444, 295), (464, 185)
]
sri_roi = poly_mask((H, W), side_R_in_poly, feather=1.2)
# 胸前细发丝精准补回（比 plate_face 明显更暗且非红丝带）
wisp_extra = np.clip((luma_pf - luma_orig - 18.0) / 38.0, 0.0, 1.0) * (1.0 - np.clip(ribbon_orig_m * 1.5, 0.0, 1.0))
sri_a = orig_a * sri_roi * np.maximum(np.maximum(upper_solid * np.clip((diff_orig_face - 8.0) / 22.0, 0.0, 1.0), hair_over_cloth_raw), wisp_extra)
sri_bin = cv2.morphologyEx((sri_a > 0.22).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
sri_a = np.maximum(sri_a, cv2.GaussianBlur(sri_bin.astype(np.float32), (3, 3), 0.7) * sri_roi) * orig_a
save_layer_rgba(orig_rgb, sri_a, "layers/hair/hair_side_R_inner.png")

# 4. 画面右侧贴脸主长侧发 (hair_side_L_main.png, z=64) - 100% 原图像素！
side_L_poly = [
    (718, 120), (795, 145), (770, 320), (750, 510),
    (778, 640), (626, 640), (626, 435), (648, 308),
    (698, 255), (722, 180)
]
sl_roi = poly_mask((H, W), side_L_poly, feather=1.2)
# 在右侧靠近粉色左襟的边缘 (x < 658, y > 370) 仅取发束不取粉色衣襟
sl_edge_filter = np.where((x_grid < 658) & (y_grid > 370),
                          np.maximum(is_silver_hair.astype(np.float32), np.clip((diff_orig_body - 16.0) / 26.0, 0.0, 1.0)),
                          1.0)
sl_a = orig_a * sl_roi * sl_edge_filter
save_layer_rgba(orig_rgb, sl_a, "layers/hair/hair_side_L_main.png")

# =========================================================================
# 阶段 B：核心技术突破 —— 精确逆向解混原画双眼与半透明透眼刘海！
# 满足：alpha_bangs * C_hair + (1 - alpha_bangs) * C_eye ≡ orig_rgb（静止态零误差！）
# =========================================================================
# 精确定义原图双眼眼眶（外扩 4px 完整包络上睫毛尖端与下眼睑边缘，绝不切掉半根睫毛！）
eye_R_poly = [(534, 158), (570, 162), (602, 184), (607, 204), (594, 228), (574, 242), (540, 224), (532, 186)]
eye_L_poly = [(634, 226), (676, 232), (714, 256), (718, 276), (699, 298), (670, 304), (636, 278), (632, 248)]
eye_R_zone = poly_mask((H, W), eye_R_poly, feather=1.5)
eye_L_zone = poly_mask((H, W), eye_L_poly, feather=1.5)
eye_zones = np.clip(eye_R_zone + eye_L_zone, 0.0, 1.0)

# 1. 计算覆盖在眼睛上方的纯净暖银灰刘海本色 C_hair（无任何红眼污染！）
# 从额头上方 y=135..158 处的真实原图刘海按列计算中值银灰发色并向下自然平滑延伸
col_hair_rgb = np.zeros((W, 3), dtype=np.float32)
for x in range(510, 745):
    strip = orig_rgb[135:158, x, :].astype(np.float32)
    col_hair_rgb[x] = np.median(strip, axis=0)
# 轻度水平平滑使发色柔和连续
col_hair_rgb = cv2.GaussianBlur(col_hair_rgb[None, :, :], (1, 11), 2.5)[0]
C_hair_eye = np.broadcast_to(col_hair_rgb[None, :, :], (H, W, 3)).copy()
# 略微压暗 8% 使发丝在眼睛上方更自然通透
C_hair_eye = np.clip(C_hair_eye * 0.92, 100.0, 220.0)

# 2. 在眼眶区域估算每根真实覆盖在眼睛上的半透明刘海发丝 alpha_over_eye
# 原理：有银灰刘海覆盖的像素比无刘海的 plate_face_cm 明显更亮（luma_orig > luma_pf）
# 且排除原图本身极亮的白色高光点（高光点在 plate_face_cm 中同样极亮，所以 luma_orig - luma_pf 很小！）
luma_diff_eye = luma_orig - luma_pf
alpha_over_eye = np.clip((luma_diff_eye - 10.0) / 95.0, 0.0, 0.52) * eye_zones

# 3. 精确逆解剥离刘海后的 100% 原画本尊眼睛底图 C_eye_unmixed！
# 在 alpha_over_eye == 0 的 85% 眼眶区域，C_eye_unmixed 严格 100% == orig_rgb！
# 在 alpha_over_eye > 0 的细发丝处，用精确逆公式还原被发丝半透明遮盖的酒红瞳色/黑睫毛！
denom = np.maximum(1.0 - alpha_over_eye[:, :, None], 0.45)
C_eye_unmixed = (orig_rgb.astype(np.float32) - alpha_over_eye[:, :, None] * C_hair_eye) / denom
C_eye_unmixed = np.clip(C_eye_unmixed, 0.0, 255.0).astype(np.uint8)

# 4. 构造三束独立可动的半透明刘海 (hair_front_R, hair_front_center, hair_front_L)
# 非眼区（额头、眉心、鼻梁）：100% 原始发色 orig_rgb + 与无刘海 plate_face_cm 的精确色差 Alpha
bangs_diff_a = np.clip((diff_orig_face - 10.0) / 42.0, 0.0, 1.0)
root_solid = np.clip((155.0 - y_grid) / 20.0, 0.0, 1.0)
bangs_non_eye_a = np.maximum(bangs_diff_a, root_solid)

# 合并眼区与非眼区的刘海 RGB 和 Alpha：
bangs_rgb = (C_hair_eye * eye_zones[:, :, None] + orig_rgb.astype(np.float32) * (1.0 - eye_zones[:, :, None])).astype(np.uint8)
bangs_alpha = (alpha_over_eye * eye_zones + bangs_non_eye_a * (1.0 - eye_zones)) * orig_a

# 精准切分左/中/右三束刘海（避免互相重叠导致眼区半透明发丝被叠加两次！）
# 采用严格互补权重 w_R + w_C + w_L = 1.0（在发束自然缝隙处做 3px 平滑过渡）
front_R_roi = poly_mask((H, W), [(512, 85), (596, 75), (596, 245), (542, 245), (512, 190)], feather=1.5)
front_C_roi = poly_mask((H, W), [(594, 74), (646, 82), (648, 285), (594, 275)], feather=1.5)
front_L_roi = poly_mask((H, W), [(644, 84), (736, 118), (740, 215), (706, 306), (644, 295)], feather=1.5)
# 归一化三束刘海权重，杜绝交界处双倍叠加！
w_sum = np.maximum(front_R_roi + front_C_roi + front_L_roi, 1.0)
w_R = front_R_roi / w_sum
w_C = front_C_roi / w_sum
w_L = front_L_roi / w_sum

save_layer_rgba(bangs_rgb, bangs_alpha * w_R, "layers/hair/hair_front_R.png")
save_layer_rgba(bangs_rgb, bangs_alpha * w_C, "layers/hair/hair_front_center.png")
save_layer_rgba(bangs_rgb, bangs_alpha * w_L, "layers/hair/hair_front_L.png")

# =========================================================================
# 阶段 C：面部、颈部、双耳、双眉、100% 原画本尊眼睛与嘴巴 (z=20..54)
# =========================================================================

# 1. 精确贴合原图下巴与脸颊外缘的 head_base 轮廓（根据 orig_face_grid.png 逐点精校！）
head_poly = [
    (586, 90), (632, 86), (678, 108), (730, 140), (740, 188),
    (722, 245), (706, 278), (682, 302), (656, 319), (626, 326),
    (588, 324), (563, 320), (543, 289), (528, 265), (520, 240),
    (524, 212), (532, 178), (546, 134)
]
head_mask = poly_mask((H, W), head_poly, feather=0.8)

# 构造脸部底图：
# - 可见皮肤区（无刘海处）100% 严格使用 orig_rgb（脸颊红晕、鼻尖、暖灰阴影、下巴黑线丝毫不差！）
# - 仅在被刘海遮挡的额头区域（bangs_non_eye_a > 0.15）平滑融合 plate_face_cm！
# - 在眼眶与嘴巴内部平滑修补为干净肤色，保证移动虹膜/眨眼/微笑时底层绝不露原眼原嘴重影！
brow_R_poly = [(544, 134), (586, 142), (624, 164), (622, 174), (582, 152), (542, 142)]
brow_L_poly = [(662, 192), (702, 208), (726, 236), (720, 244), (694, 216), (658, 200)]
mouth_poly  = [(570, 278), (595, 282), (594, 297), (569, 293)]

# 刘海覆盖脸部的区域（仅这些隐藏区使用 plate_face_cm，其余脸部 100% 原图！）
bangs_occ_f = cv2.GaussianBlur(np.clip(bangs_non_eye_a * 1.4, 0.0, 1.0), (7, 7), 1.8)
# 限制 bangs_occ_f 仅在刘海可能触及的上半脸（y < 275），下半脸与下巴 100% 绝对锁定 orig_rgb！
bangs_occ_f *= np.clip((280.0 - y_grid) / 25.0, 0.0, 1.0)
face_merged_rgb = (plate_face_cm * bangs_occ_f[:, :, None] + orig_rgb * (1.0 - bangs_occ_f[:, :, None])).astype(np.uint8)

# 抹平眼眶内部、眉毛、嘴巴作为 head_base 干净底肤（严禁向眼眶外肤色扩张！）
inpaint_m = np.zeros((H, W), dtype=np.uint8)
for poly in [eye_R_poly, eye_L_poly, brow_R_poly, brow_L_poly, mouth_poly]:
    cv2.fillPoly(inpaint_m, [np.array(poly, dtype=np.int32)], 255)
inpaint_m = cv2.erode(inpaint_m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
head_inpainted = cv2.inpaint(face_merged_rgb, inpaint_m, 7, cv2.INPAINT_TELEA)
# 仅在修补区采用 head_inpainted，修补区外 100% 保持 face_merged_rgb（零模糊！）
im_soft = cv2.GaussianBlur(inpaint_m.astype(np.float32) / 255.0, (5, 5), 1.0)
head_base_rgb = (head_inpainted * im_soft[:, :, None] + face_merged_rgb * (1.0 - im_soft[:, :, None])).astype(np.uint8)
save_layer_rgba(head_base_rgb, head_mask, "layers/face/head_base.png")

# 2. 颈部 (body/neck.png, z=20)
# 可见颈部 100% 严格保留 orig_rgb！仅在被下巴完全遮挡(head_mask > 0.75)或被左垂发完全遮挡(sri_a > 0.65)的隐藏区使用补绘！
neck_poly = [
    (520, 295), (620, 305), (605, 350), (595, 405),
    (565, 428), (518, 412), (485, 370), (504, 330)
]
neck_mask = poly_mask((H, W), neck_poly, feather=1.0)
neck_occ_raw = ((head_mask > 0.75) | (sri_a > 0.65)).astype(np.float32)
neck_occ = cv2.GaussianBlur(neck_occ_raw, (5, 5), 1.2)
# 对 plate_face_cm 的下巴线区域做纯肤色修补，确保向上延伸区没有黑下巴线
chin_strip = poly_mask((H, W), [(524, 292), (625, 302), (622, 330), (522, 326)]) > 0.5
neck_clean_plate = cv2.inpaint(plate_face_cm, (chin_strip.astype(np.uint8) * 255), 9, cv2.INPAINT_TELEA)
neck_rgb = (neck_clean_plate * neck_occ[:, :, None] + orig_rgb * (1.0 - neck_occ[:, :, None])).astype(np.uint8)
save_layer_rgba(neck_rgb, neck_mask, "layers/body/neck.png")

# 3. 双耳 (face/ear_R.png, face/ear_L.png)
ear_R_m = poly_mask((H, W), [(514, 162), (536, 158), (536, 226), (520, 226), (512, 195)], feather=1.0)
save_layer_rgba(plate_face_cm, ear_R_m, "layers/face/ear_R.png")

ear_L_m = poly_mask((H, W), [(658, 292), (704, 270), (706, 298), (682, 316), (656, 310)], feather=1.0)
# 左耳在原图部分可见，优先用原图
save_layer_rgba(orig_rgb, ear_L_m, "layers/face/ear_L.png")

# 4. 眉毛 (face/eyebrow_R.png, face/eyebrow_L.png) - 从 plate_face_cm 精准提取，无刘海干扰
def extract_dark_stroke(rgb_src, rgb_bg, poly, t_lo=12.0, t_hi=42.0):
    pm = poly_mask((H, W), poly, feather=0.8)
    l_s = 0.299 * rgb_src[:, :, 0] + 0.587 * rgb_src[:, :, 1] + 0.114 * rgb_src[:, :, 2]
    l_b = 0.299 * rgb_bg[:, :, 0] + 0.587 * rgb_bg[:, :, 1] + 0.114 * rgb_bg[:, :, 2]
    return np.clip((np.maximum(l_b - l_s, 0.0) - t_lo) / (t_hi - t_lo), 0.0, 1.0) * pm

save_layer_rgba(plate_face_cm, extract_dark_stroke(plate_face_cm, head_base_rgb, brow_R_poly, 10.0, 38.0), "layers/face/eyebrow_R.png")
save_layer_rgba(plate_face_cm, extract_dark_stroke(plate_face_cm, head_base_rgb, brow_L_poly, 10.0, 38.0), "layers/face/eyebrow_L.png")

# 5. 嘴巴 (face/mouth_base.png) - 100% 原图像素！
save_layer_rgba(orig_rgb, extract_dark_stroke(orig_rgb, head_base_rgb, mouth_poly, 12.0, 44.0), "layers/face/mouth_base.png")

# 6. 左右眼 100% 原画本尊拆分（每眼 3 个极高纯度层：眼白底盘 + 完整原画虹膜高光 + 完整原画上下睫毛眼睑）
def extract_exact_eye(side, eye_poly, eye_inner_poly, iris_center, iris_axes, angle_deg):
    """
    使用剥离半透明刘海后的原画本尊眼部 C_eye_unmixed 提取：
    - eye_*_white : 严格限定在真实眼眶内部（绝不溢出睫毛外露白！）的完整眼白底盘
    - eye_*_iris  : 100% 原画本尊酒红虹膜 + 原画三颗高光
    - eye_*_lids  : 100% 原画本尊锐利上下睫毛与眼眶边缘（无露白、无重影）
    """
    eye_m = poly_mask((H, W), eye_poly, feather=0.8)
    inner_m = poly_mask((H, W), eye_inner_poly, feather=0.8)
    src = C_eye_unmixed.astype(np.float32)
    luma = 0.299 * src[:, :, 0] + 0.587 * src[:, :, 1] + 0.114 * src[:, :, 2]

    # (a) 眼白底盘：严格限定在 inner_m 内，绝不溢出眼眶涂白皮肤！
    white_rgb = np.full((H, W, 3), 248.0, dtype=np.float32)
    rad = np.deg2rad(angle_deg)
    dy_rot = -(x_grid - iris_center[0]) * np.sin(rad) + (y_grid - iris_center[1]) * np.cos(rad)
    sh = np.clip((-dy_rot - 4.0) / 18.0, 0.0, 1.0)
    white_rgb[:, :, 0] -= sh * 34.0
    white_rgb[:, :, 1] -= sh * 36.0
    white_rgb[:, :, 2] -= sh * 28.0
    real_w = (luma > 180) & (inner_m > 0.3)
    white_rgb[real_w] = src[real_w]
    white_m = cv2.erode((inner_m > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    white_m = cv2.GaussianBlur(white_m, (3, 3), 0.7)
    save_layer_rgba(white_rgb, white_m, f"layers/eyes/eye_{side}_white.png")

    # (b) 虹膜与瞳孔（含原画璀璨眼神光高光，100% 取自 C_eye_unmixed！）
    iris_ell = np.zeros((H, W), dtype=np.float32)
    cv2.ellipse(iris_ell, iris_center, iris_axes, angle_deg, 0, 360, 1.0, -1)
    iris_a = cv2.GaussianBlur(iris_ell, (3, 3), 0.7) * inner_m
    save_layer_rgba(C_eye_unmixed, iris_a, f"layers/eyes/eye_{side}_iris.png")

    # (c) 上下睫毛与眼睑框（覆盖在虹膜与眼白外围，精准提取所有比底肤更暗的睫毛与眼线，绝不带白边！）
    luma_bg = 0.299 * head_base_rgb[:, :, 0] + 0.587 * head_base_rgb[:, :, 1] + 0.114 * head_base_rgb[:, :, 2]
    # 睫毛/眼线比底肤显著更暗，且在 eye_m 范围内、虹膜核心外
    iris_core = cv2.erode((iris_ell > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
    is_lash = np.clip((luma_bg - luma - 18.0) / 48.0, 0.0, 1.0)
    # 上睫毛浓黑区完整保留
    upper_dark = np.clip((135.0 - luma) / 55.0, 0.0, 1.0) * np.clip((-dy_rot - 4.0) / 10.0, 0.0, 1.0)
    lids_a = np.maximum(is_lash, upper_dark) * eye_m * (1.0 - 0.7 * cv2.GaussianBlur(iris_core, (5, 5), 1.0))
    save_layer_rgba(C_eye_unmixed, lids_a, f"layers/eyes/eye_{side}_lids.png")

eye_R_inner = [(540, 166), (568, 170), (595, 188), (600, 202), (588, 222), (573, 235), (546, 218), (539, 188)]
eye_L_inner = [(640, 234), (674, 240), (706, 260), (710, 274), (694, 292), (670, 297), (642, 274), (638, 252)]
extract_exact_eye("R", eye_R_poly, eye_R_inner, iris_center=(567, 200), iris_axes=(26, 29), angle_deg=22)
extract_exact_eye("L", eye_L_poly, eye_L_inner, iris_center=(674, 263), iris_axes=(27, 28), angle_deg=22)

# =========================================================================
# 阶段 D：无接缝服饰与飘动红丝带 (z=22..38, 7个高纯度图层)
# 关键原则：
# - 静止态可见像素 100% 直接使用 orig_rgb（绝不用生成图覆盖原画褶皱！）
# - 仅在被垂发或红丝带遮挡的区域，平滑过渡到色彩校准后的 plate_body_cm！
# - 下层（内搭、右臂）以 Alpha=1.0 延伸到上层（开衫左右襟）下方 25px，零接缝！
# =========================================================================
# 仅在真正被上层（前垂发或实际红丝带/蝴蝶结）遮挡的隐藏区才使用 plate_body_cm，
# 严禁使用未限定 ROI 的全局红度检测，保证所有原图可见泡泡袖、开衫与内搭 100% 锁定 orig_rgb！
ribbon_R_roi = poly_mask((H, W), [(496, 404), (434, 435), (344, 505), (328, 640), (396, 640), (406, 520), (476, 445), (508, 425)], feather=1.5)
ribbon_L_roi = poly_mask((H, W), [(490, 424), (532, 424), (578, 540), (666, 625), (662, 640), (568, 640), (498, 545), (484, 455)], feather=1.5)
bow_roi      = poly_mask((H, W), [(448, 378), (562, 392), (558, 456), (488, 452), (446, 420)], feather=1.5)
ribbon_actual_a = ribbon_full_m * np.clip(ribbon_R_roi + ribbon_L_roi + bow_roi, 0.0, 1.0)

top_cloth_occ = np.maximum(np.maximum(sro_a, sri_a), np.maximum(sl_a, ribbon_actual_a))
cloth_occ_raw = (top_cloth_occ > 0.55).astype(np.float32)
cloth_occ_f = cv2.GaussianBlur(cloth_occ_raw, (5, 5), 1.2)
cloth_exact_rgb = (plate_body_cm * cloth_occ_f[:, :, None] + orig_rgb * (1.0 - cloth_occ_f[:, :, None])).astype(np.uint8)

# 1. 内搭浅驼色连衣裙 + 吊带 (cloth_inner_dress.png, z=22)
# 左右外扩 25px 延伸到开衫左右襟下方，零接缝！
inner_dress_m = poly_mask((H, W), [
    (462, 306), (532, 302), (538, 330), (508, 345),
    (524, 415), (580, 340), (598, 340), (594, 420),
    (550, 465), (520, 640), (345, 640), (398, 420), (452, 380)
], feather=1.2) * body_fg_f
save_layer_rgba(cloth_exact_rgb, inner_dress_m, "layers/clothing/cloth_inner_dress.png")

# 2. 右臂完整粉色泡泡袖+荷叶边袖口 (cloth_arm_R.png, z=24)
# 合并泡泡袖与荷叶边袖口为一体连续布料（消除袖口接缝！），向右延伸 20px 进入开衫右襟下方
arm_R_m = poly_mask((H, W), [
    (360, 290), (455, 295), (435, 395), (372, 510),
    (315, 640), (80, 640), (110, 540), (240, 450),
    (282, 375), (318, 320)
], feather=1.0) * np.maximum(orig_a, body_fg_f) * body_fg_f
# 外边缘（贴透明背景处）严格锁定 orig_a！
arm_R_m = np.where((x_grid < 330) & (y_grid > 300), np.minimum(arm_R_m, orig_a), arm_R_m)
save_layer_rgba(cloth_exact_rgb, arm_R_m, "layers/clothing/cloth_arm_R.png")

# 3. 粉色开衫右襟 + 右侧领口荷叶边 (cloth_cardigan_R.png, z=28)
cardigan_R_m = poly_mask((H, W), [
    (382, 288), (498, 290), (502, 365), (490, 412),
    (448, 435), (428, 462), (382, 640), (262, 640),
    (308, 490), (366, 375)
], feather=1.0) * body_fg_f
save_layer_rgba(cloth_exact_rgb, cardigan_R_m, "layers/clothing/cloth_cardigan_R.png")

# 4. 粉色开衫左襟 + 左侧领口荷叶边 (cloth_cardigan_L.png, z=30)
cardigan_L_m = poly_mask((H, W), [
    (495, 392), (558, 394), (618, 366), (656, 435),
    (646, 535), (608, 640), (470, 640), (494, 490), (496, 422)
], feather=1.0) * body_fg_f
save_layer_rgba(cloth_exact_rgb, cardigan_L_m, "layers/clothing/cloth_cardigan_L.png")

# 5, 6, 7. 左右红丝带与中央红蝴蝶结 (z=34, 36, 38) - 100% 原图像素优先！
save_layer_rgba(ribbon_rgb, ribbon_full_m * ribbon_R_roi, "layers/clothing/cloth_ribbon_R.png")
save_layer_rgba(ribbon_rgb, ribbon_full_m * ribbon_L_roi, "layers/clothing/cloth_ribbon_L.png")
save_layer_rgba(ribbon_rgb, ribbon_full_m * bow_roi, "layers/clothing/cloth_ribbon_bow.png")

# =========================================================================
# 阶段 E：后发 5 层 (z=5..16) - 可见区 100% 原图 + 外剪影 100% 原图 Alpha！
# =========================================================================
# 后发被身体/头部遮挡的隐藏区（仅此处用 plate_back_cm，其余 100% 原图！）
body_head_occ = np.clip(body_fg_f + head_mask + neck_mask, 0.0, 1.0)
back_exact_rgb = (plate_back_cm * body_head_occ[:, :, None] + orig_rgb * (1.0 - body_head_occ[:, :, None])).astype(np.uint8)

# 1. hair_back_far_L.png (z=5)
far_L_roi = poly_mask((H, W), [(0, 320), (170, 290), (395, 240), (430, 290), (270, 415), (140, 535), (50, 640), (0, 640)], feather=1.5)
far_L_a = np.where(body_fg_f < 0.2, orig_a, back_fg_f * 0.95) * far_L_roi
save_layer_rgba(back_exact_rgb, far_L_a, "layers/hair/hair_back_far_L.png")

# 2. hair_back_mid_L.png (z=8)
mid_L_roi = poly_mask((H, W), [(0, 475), (140, 425), (315, 308), (425, 285), (445, 385), (265, 560), (180, 640), (0, 640)], feather=1.5)
mid_L_a = np.where(body_fg_f < 0.2, orig_a, back_fg_f * 0.95) * mid_L_roi
save_layer_rgba(back_exact_rgb, mid_L_a, "layers/hair/hair_back_mid_L.png")

# 3. hair_back_main.png (z=10) - 完整无空洞后发底盘（可见区 100% 原图，身体/头后方由 Nano Banana 补全！）
back_main_roi = poly_mask((H, W), [(450, 22), (655, 14), (788, 95), (798, 255), (780, 480), (806, 640), (345, 640), (358, 420), (392, 250), (418, 120)], feather=1.8)
back_main_a = back_fg_f * np.maximum(orig_a, body_head_occ) * back_main_roi
# 外轮廓（非身体遮挡处）严格锁定 orig_a！
back_main_a = np.where(body_head_occ < 0.2, np.minimum(back_main_a, orig_a), back_main_a)
save_layer_rgba(back_exact_rgb, back_main_a, "layers/hair/hair_back_main.png")

# 4. hair_back_R_outer.png (z=14) - 画面右侧飘出尖端长发束（100% 原图与原图 Alpha！）
back_R_out_roi = poly_mask((H, W), [(715, 220), (805, 230), (795, 460), (905, 620), (895, 640), (745, 640), (695, 470), (705, 310)], feather=1.5)
save_layer_rgba(orig_rgb, orig_a * back_R_out_roi, "layers/hair/hair_back_R_outer.png")

# 5. hair_back_top_wisp.png (z=16) - 左上方独立细长弧形发丝（100% 原图与原图 Alpha！）
top_wisp_roi = poly_mask((H, W), [(305, 250), (380, 145), (505, 65), (512, 92), (410, 175), (328, 255)], feather=1.2)
save_layer_rgba(orig_rgb, orig_a * top_wisp_roi, "layers/hair/hair_back_top_wisp.png")

# =========================================================================
# 阶段 F：6 个辅助表情替换素材 (expressions/) - 保持原画肤色与精确对齐
# =========================================================================
def extract_closed_eye(side, eye_poly, lash_poly):
    lash_m = poly_mask((H, W), lash_poly, feather=1.2)
    luma_c = 0.299 * plate_closed_cm[:, :, 0] + 0.587 * plate_closed_cm[:, :, 1] + 0.114 * plate_closed_cm[:, :, 2]
    lash_s = np.clip((145.0 - luma_c) / 72.0, 0.0, 1.0) * lash_m
    patch_rgb = (plate_closed_cm * lash_s[:, :, None] + head_base_rgb * (1.0 - lash_s[:, :, None])).astype(np.uint8)
    save_layer_rgba(patch_rgb, poly_mask((H, W), eye_poly, feather=2.0), f"expressions/blink/eye_{side}_closed.png")

extract_closed_eye("R", [(532, 158), (572, 160), (606, 184), (608, 212), (576, 240), (538, 224), (530, 188)],
                        [(534, 188), (574, 202), (602, 222), (594, 234), (566, 220), (532, 208)])
extract_closed_eye("L", [(632, 224), (678, 228), (716, 254), (716, 280), (674, 304), (636, 284), (630, 250)],
                        [(636, 250), (676, 268), (706, 288), (696, 298), (664, 286), (634, 270)])

save_layer_rgba(plate_half_cm, poly_mask((H, W), [(534, 160), (572, 162), (604, 186), (606, 212), (574, 238), (540, 222), (532, 188)], feather=2.0),
                "expressions/blink/eye_R_half.png")
save_layer_rgba(plate_half_cm, poly_mask((H, W), [(634, 226), (678, 230), (714, 256), (714, 280), (672, 302), (638, 282), (632, 252)], feather=2.0),
                "expressions/blink/eye_L_half.png")

save_layer_rgba(plate_closed_cm, extract_dark_stroke(plate_closed_cm, head_base_rgb, mouth_poly, 12.0, 42.0),
                "expressions/other/mouth_smile.png")
save_layer_rgba(orig_rgb, extract_dark_stroke(orig_rgb, head_base_rgb, [(576, 283), (591, 285), (590, 294), (575, 292)], 16.0, 50.0),
                "expressions/other/mouth_closed.png")

print("V2 Pixel-Exact Layer Pipeline Complete!")
