# -*- coding: utf-8 -*-
"""
阶段 4：提取面部、颈部、双耳、双眉、双眼的完整五官图层（15个基础层）及 6 个表情替换素材。
严格遵守：
- 画布尺寸 1024x640，坐标系与原图完全一致
- 真实 Alpha 透明通道，无白边、无杂色
- 可见区域优先取原图像素，遮挡区域无缝融合对齐后的 Nano Banana 补绘底图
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
orig_a = orig_rgba[:, :, 3]

plate_face = np.array(Image.open(os.path.join(WORK, "aligned_face_neck.png")).convert("RGB"))
plate_body = np.array(Image.open(os.path.join(WORK, "aligned_body_clothes.png")).convert("RGB"))
plate_closed = np.array(Image.open(os.path.join(WORK, "aligned_expr_closed.png")).convert("RGB"))
plate_half = np.array(Image.open(os.path.join(WORK, "aligned_expr_half.png")).convert("RGB"))

def save_rgba(rgb, alpha_f, rel_path):
    """保存 1024x640 RGBA PNG，alpha_f 为 0..1 float"""
    a = np.clip(alpha_f * 255.0, 0, 255).astype(np.uint8)
    out = np.dstack([rgb.astype(np.uint8), a])
    # 将完全透明像素的 RGB 清零，避免预乘边缘伪影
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

def color_match_to_orig(src_rgb, ref_rgb, mask_bool):
    """将补绘底图的局部肤色微调匹配到原图可见区域肤色，消除色差"""
    if mask_bool.sum() < 50:
        return src_rgb.copy()
    out = src_rgb.astype(np.float32)
    for c in range(3):
        m_src = src_rgb[:, :, c][mask_bool].mean()
        m_ref = ref_rgb[:, :, c][mask_bool].mean()
        out[:, :, c] = np.clip(out[:, :, c] + (m_ref - m_src), 0, 255)
    return out.astype(np.uint8)

# 脸部可见皮肤参考区（脸颊下部与下巴，原图几乎无头发遮挡）
cheek_ref = poly_mask([(525, 235), (560, 240), (635, 285), (620, 315), (565, 314), (532, 275)], feather=0) > 0.5
plate_face_cm = color_match_to_orig(plate_face, orig_rgb, cheek_ref)

# =========================================================
# 1. 颈部 (body/neck.png) - 含下巴上方重叠余量与衣领下方余量
# =========================================================
neck_poly = [
    (520, 280), (618, 295), (605, 345), (595, 398),
    (565, 422), (518, 405), (488, 365), (508, 325)
]
neck_mask = poly_mask(neck_poly, feather=1.5)
# 颈部像素：优先使用 plate_body/plate_face 的干净皮肤，与原图可见颈部无缝混合
# 在原图颈部可见处 (x:500..585, y:315..385) 保留原图，其余用 plate_face_cm 补全
neck_rgb = plate_face_cm.copy()
# 在下巴正下方皮肤重叠区用向上延伸的渐变/inpaint 避免残留黑下巴线
chin_line_mask = poly_mask([(532, 290), (615, 305), (612, 324), (530, 312)], feather=0) > 0.5
# 向上复制下巴下方 12px 的柔和阴影肤色作为旋转安全余量
neck_clean = cv2.inpaint(neck_rgb, (chin_line_mask.astype(np.uint8) * 255), 7, cv2.INPAINT_TELEA)
# 仅在 y < 316 处使用 clean 填充，下方保留精确皮肤光影
blend_chin = np.clip((318.0 - np.arange(H)[:, None]) / 10.0, 0.0, 1.0)
neck_final_rgb = (neck_clean * blend_chin[:, :, None] + neck_rgb * (1.0 - blend_chin[:, :, None])).astype(np.uint8)
save_rgba(neck_final_rgb, neck_mask, "layers/body/neck.png")

# =========================================================
# 2. 双耳 (face/ear_R.png, face/ear_L.png)
# =========================================================
ear_R_poly = [(515, 162), (536, 158), (536, 224), (522, 226), (512, 195)]
ear_R_mask = poly_mask(ear_R_poly, feather=1.2)
save_rgba(plate_face_cm, ear_R_mask, "layers/face/ear_R.png")

ear_L_poly = [(658, 286), (702, 266), (706, 296), (682, 314), (656, 308)]
ear_L_mask = poly_mask(ear_L_poly, feather=1.2)
save_rgba(plate_face_cm, ear_L_mask, "layers/face/ear_L.png")

# =========================================================
# 3. 眼眶区域定义与面部基础 (face/head_base.png)
# =========================================================
# 脸部轮廓（精确贴合脸颊与下巴，额头延伸至发际线）
head_poly = [
    (586, 92), (632, 88), (678, 110), (728, 140), (738, 185),
    (718, 245), (704, 276), (664, 308), (620, 321), (570, 320),
    (550, 294), (528, 260), (522, 226), (532, 180), (546, 134)
]
head_mask = poly_mask(head_poly, feather=1.2)

# 定义左右眼精确眼眶多边形（用于从 head_base 中抹平眼眶，以及提取眼部图层）
eye_R_poly = [(537, 160), (566, 162), (595, 182), (604, 200), (596, 218), (575, 234), (543, 218), (536, 188)]
eye_L_poly = [(640, 227), (674, 232), (706, 252), (714, 270), (700, 288), (670, 296), (642, 276), (635, 250)]

brow_R_poly = [(544, 134), (586, 142), (624, 164), (622, 174), (582, 152), (542, 142)]
brow_L_poly = [(662, 192), (702, 208), (726, 236), (720, 244), (694, 216), (658, 200)]
mouth_poly = [(571, 279), (594, 282), (593, 297), (570, 294)]

# 制作干净的 head_base：将眼眶、眉毛和嘴巴区域用 OpenCV Telea/NS 肤色无缝修补，
# 这样眨眼、眼球转动、微表情替换时底层绝不会残留原眼睛或原嘴巴的重影！
inpaint_mask = np.zeros((H, W), dtype=np.uint8)
for poly in [eye_R_poly, eye_L_poly, brow_R_poly, brow_L_poly, mouth_poly]:
    cv2.fillPoly(inpaint_mask, [np.array(poly, dtype=np.int32)], 255)
inpaint_mask = cv2.dilate(inpaint_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))

# 脸部底图：下半脸可见皮肤直接保留原图像素，上半额头取自对齐校准后的 plate_face_cm
head_rgb = plate_face_cm.copy()
# 用下半脸无发丝区精确融合原图
orig_face_clean = poly_mask([(528, 224), (565, 234), (618, 260), (652, 298), (615, 319), (568, 318), (532, 265)], feather=3.0)
head_rgb = (orig_rgb * orig_face_clean[:, :, None] + head_rgb * (1.0 - orig_face_clean[:, :, None])).astype(np.uint8)
head_base_clean = cv2.inpaint(head_rgb, inpaint_mask, 9, cv2.INPAINT_TELEA)
# 轻度双边滤波消除修补区域的微小块感（仅限修补区）
head_smooth = cv2.GaussianBlur(head_base_clean, (9, 9), 2.5)
im_f = cv2.GaussianBlur(inpaint_mask.astype(np.float32) / 255.0, (7, 7), 1.5)
head_base_final = (head_smooth * im_f[:, :, None] + head_rgb * (1.0 - im_f[:, :, None])).astype(np.uint8)
save_rgba(head_base_final, head_mask, "layers/face/head_base.png")

# =========================================================
# 4. 眉毛 (face/eyebrow_R.png, face/eyebrow_L.png)
# =========================================================
def extract_dark_strokes(rgb_src, rgb_bg, poly, thresh_low=12.0, thresh_high=42.0):
    """通过与修补后肤色底图的色差，提取精准的抗锯齿线条/眉毛/嘴巴"""
    pm = poly_mask(poly, feather=1.0)
    # 计算比背景更暗的程度
    luma_src = 0.299 * rgb_src[:, :, 0] + 0.587 * rgb_src[:, :, 1] + 0.114 * rgb_src[:, :, 2]
    luma_bg = 0.299 * rgb_bg[:, :, 0] + 0.587 * rgb_bg[:, :, 1] + 0.114 * rgb_bg[:, :, 2]
    diff = np.maximum(luma_bg - luma_src, 0.0)
    alpha = np.clip((diff - thresh_low) / (thresh_high - thresh_low), 0.0, 1.0) * pm
    return alpha

brow_R_a = extract_dark_strokes(plate_face_cm, head_base_final, brow_R_poly, 10.0, 38.0)
save_rgba(plate_face_cm, brow_R_a, "layers/face/eyebrow_R.png")

brow_L_a = extract_dark_strokes(plate_face_cm, head_base_final, brow_L_poly, 10.0, 38.0)
save_rgba(plate_face_cm, brow_L_a, "layers/face/eyebrow_L.png")

# =========================================================
# 5. 嘴巴 (face/mouth_base.png)
# =========================================================
mouth_a = extract_dark_strokes(orig_rgb, head_base_final, mouth_poly, 14.0, 48.0)
save_rgba(orig_rgb, mouth_a, "layers/face/mouth_base.png")

# =========================================================
# 6. 左右眼精细拆分（每眼 5 层：眼白、虹膜、高光、上眼睑、下眼睑）
# =========================================================
def extract_eye_parts(side, eye_poly, upper_poly, lower_poly, iris_center, iris_axes, angle_deg):
    """
    基于 plate_face_cm（无刘海遮挡的完整眼睛！）提取 5 层眼部素材，
    确保睁眼、转动虹膜、眨眼完全独立且无刘海残留。
    """
    eye_m = poly_mask(eye_poly, feather=1.0)
    src = plate_face_cm.astype(np.float32)
    luma = 0.299 * src[:, :, 0] + 0.587 * src[:, :, 1] + 0.114 * src[:, :, 2]
    r, g, b = src[:, :, 0], src[:, :, 1], src[:, :, 2]

    # 6.1 眼白 (eye_white): 整个眼眶内部纯白到浅灰反光底盘（填满虹膜后方，支持视线移动！）
    white_inner = poly_mask(eye_poly, feather=1.0)
    # 剔除最外缘黑睫毛区域，仅保留眼白内部区域
    # 用椭圆近似构造完整洁净眼白底色（带上方轻微灰蓝眼睑阴影，日系经典质感）
    white_rgb = np.full((H, W, 3), 248, dtype=np.float32)
    # 上方 12px 加入柔和眼睑投影
    yy, xx = np.mgrid[0:H, 0:W]
    rad_ang = np.deg2rad(angle_deg)
    dy_rot = -(xx - iris_center[0]) * np.sin(rad_ang) + (yy - iris_center[1]) * np.cos(rad_ang)
    shadow_f = np.clip((-dy_rot - 4.0) / 18.0, 0.0, 1.0)
    white_rgb[:, :, 0] -= shadow_f * 36.0
    white_rgb[:, :, 1] -= shadow_f * 38.0
    white_rgb[:, :, 2] -= shadow_f * 30.0
    # 用原图真实眼白像素（亮度 > 195 且在眼眶内）覆盖外围真实色彩
    real_white = (luma > 195) & (eye_m > 0.3)
    white_rgb[real_white] = src[real_white]
    # 收缩 2px 避免溢出睫毛外侧
    white_m = cv2.erode((eye_m > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    white_m = cv2.GaussianBlur(white_m, (5, 5), 1.0)
    save_rgba(white_rgb, white_m, f"layers/eyes/eye_{side}_white.png")

    # 6.2 高光点 (eye_highlight): 虹膜区域内的明亮白色高光
    iris_ell = np.zeros((H, W), dtype=np.float32)
    cv2.ellipse(iris_ell, iris_center, iris_axes, angle_deg, 0, 360, 1.0, -1)
    # 高光是虹膜内亮度显著高于周围暗红虹膜的区域 (luma > 195 且偏中性白)
    sat = np.max(src, axis=2) - np.min(src, axis=2)
    hl_raw = ((luma > 185) & (sat < 45) & (iris_ell > 0.5)).astype(np.float32)
    # 限制在虹膜左侧/中下部高光，避免误选边缘眼白
    iris_inner = cv2.erode((iris_ell > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    hl_a = cv2.GaussianBlur(hl_raw * iris_inner, (3, 3), 0.7)
    hl_rgb = np.full((H, W, 3), 255, dtype=np.uint8)
    save_rgba(hl_rgb, hl_a, f"layers/eyes/eye_{side}_highlight.png")

    # 6.3 虹膜与瞳孔 (eye_iris): 眼眶内酒红/深黑虹膜（排除上眼睑外睫毛与纯白眼白）
    # 虹膜特征：在椭圆内，且亮度 < 210（或有明显红色饱和度）
    iris_soft = cv2.GaussianBlur(iris_ell, (5, 5), 1.0)
    not_white = np.clip((228.0 - luma) / 35.0, 0.0, 1.0)
    # 保留虹膜内部高光下的底色（防止高光独立移动时虹膜露洞）
    iris_inpainted = cv2.inpaint(plate_face_cm, (hl_a > 0.2).astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
    iris_a = np.maximum(not_white, hl_a) * iris_soft * eye_m
    save_rgba(iris_inpainted, iris_a, f"layers/eyes/eye_{side}_iris.png")

    # 6.4 上眼睑与睫毛 (eye_upper_lid)
    up_m = poly_mask(upper_poly, feather=1.0)
    # 极暗睫毛线 + 眼睑褶皱
    dark_score = np.clip((130.0 - luma) / 60.0, 0.0, 1.0)
    # 也提取上眼睑的双眼皮细线（比肤色暗 18 以上）
    luma_bg = 0.299 * head_base_final[:, :, 0] + 0.587 * head_base_final[:, :, 1] + 0.114 * head_base_final[:, :, 2]
    crease_score = np.clip(((luma_bg - luma) - 18.0) / 35.0, 0.0, 1.0)
    up_a = np.maximum(dark_score, crease_score) * up_m
    save_rgba(plate_face_cm, up_a, f"layers/eyes/eye_{side}_upper_lid.png")

    # 6.5 下眼睑线条 (eye_lower_lid)
    lo_m = poly_mask(lower_poly, feather=1.0)
    lo_dark = np.clip((145.0 - luma) / 65.0, 0.0, 1.0)
    lo_a = lo_dark * lo_m
    save_rgba(plate_face_cm, lo_a, f"layers/eyes/eye_{side}_lower_lid.png")

# 角色右眼（画面左）
extract_eye_parts(
    side="R",
    eye_poly=eye_R_poly,
    upper_poly=[(534, 154), (570, 156), (602, 178), (610, 200), (602, 206), (578, 182), (542, 174), (533, 184)],
    lower_poly=[(536, 204), (552, 224), (576, 238), (598, 220), (594, 212), (575, 226), (548, 212)],
    iris_center=(567, 198),
    iris_axes=(26, 29),
    angle_deg=22
)

# 角色左眼（画面右）
extract_eye_parts(
    side="L",
    eye_poly=eye_L_poly,
    upper_poly=[(636, 218), (678, 222), (712, 246), (718, 270), (708, 274), (684, 248), (642, 244), (634, 240)],
    lower_poly=[(634, 260), (656, 288), (676, 300), (708, 284), (704, 274), (674, 288), (644, 268)],
    iris_center=(673, 260),
    iris_axes=(27, 27),
    angle_deg=22
)

# =========================================================
# 7. 辅助表情替换素材（6个，置于 expressions/）
# =========================================================
# 7.1 闭眼替换素材 (expressions/blink/eye_R_closed.png, eye_L_closed.png)
# 提取闭眼眼眶 patch（含平滑肤色底+闭眼睫毛，替换时直接覆盖睁眼图层，无痕衔接！）
plate_closed_cm = color_match_to_orig(plate_closed, orig_rgb, cheek_ref)
plate_half_cm = color_match_to_orig(plate_half, orig_rgb, cheek_ref)

def save_expr_patch(src_rgb, poly, rel_path, feather=3.0):
    m = poly_mask(poly, feather=feather)
    save_rgba(src_rgb, m, rel_path)

# 闭眼素材（使用无刘海肤色底 + 闭眼睫毛线混合，避免把刘海印死在闭眼层里！）
# 闭眼睫毛位于原眼眶中下部，对比 aligned_expr_closed 与原图可精准提取闭眼睫毛
def extract_closed_eye(side, eye_poly, lash_poly):
    # 先用 head_base_final 作为干净眼眶底色，再把 plate_closed_cm 中的深色闭眼睫毛线叠上去
    lash_m = poly_mask(lash_poly, feather=1.5)
    luma_c = 0.299 * plate_closed_cm[:, :, 0] + 0.587 * plate_closed_cm[:, :, 1] + 0.114 * plate_closed_cm[:, :, 2]
    luma_bg = 0.299 * head_base_final[:, :, 0] + 0.587 * head_base_final[:, :, 1] + 0.114 * head_base_final[:, :, 2]
    # 闭眼睫毛极暗（luma < 120）
    lash_strength = np.clip((145.0 - luma_c) / 75.0, 0.0, 1.0) * lash_m
    # 合成：睫毛区用 plate_closed_cm，其余眼眶区用 head_base_final 干净肤色
    patch_rgb = (plate_closed_cm * lash_strength[:, :, None] + head_base_final * (1.0 - lash_strength[:, :, None])).astype(np.uint8)
    outer_m = poly_mask(eye_poly, feather=2.5)
    save_rgba(patch_rgb, outer_m, f"expressions/blink/eye_{side}_closed.png")

extract_closed_eye(
    "R",
    eye_poly=[(532, 156), (572, 158), (608, 182), (610, 210), (578, 240), (538, 224), (530, 188)],
    lash_poly=[(534, 186), (574, 200), (602, 220), (594, 232), (566, 218), (532, 206)]
)
extract_closed_eye(
    "L",
    eye_poly=[(632, 220), (678, 224), (716, 250), (716, 278), (674, 302), (636, 282), (630, 248)],
    lash_poly=[(636, 248), (676, 266), (706, 286), (696, 296), (664, 284), (634, 268)]
)

# 7.2 半闭眼替换素材 (expressions/blink/eye_R_half.png, eye_L_half.png)
save_expr_patch(plate_half_cm, [(532, 158), (572, 160), (606, 184), (608, 210), (576, 238), (540, 222), (532, 188)],
                "expressions/blink/eye_R_half.png", feather=2.5)
save_expr_patch(plate_half_cm, [(634, 222), (678, 226), (714, 252), (714, 278), (672, 300), (638, 280), (632, 250)],
                "expressions/blink/eye_L_half.png", feather=2.5)

# 7.3 温柔微笑嘴 (expressions/other/mouth_smile.png) 与 自然微闭嘴 (expressions/other/mouth_closed.png)
smile_a = extract_dark_strokes(plate_closed_cm, head_base_final, mouth_poly, 12.0, 42.0)
save_rgba(plate_closed_cm, smile_a, "expressions/other/mouth_smile.png")

# 自然闭嘴（原图已是微闭小嘴，进一步柔和收口作为中性闭嘴替换）
closed_mouth_poly = [(576, 283), (591, 285), (590, 294), (575, 292)]
closed_m_a = extract_dark_strokes(orig_rgb, head_base_final, closed_mouth_poly, 16.0, 50.0)
save_rgba(orig_rgb, closed_m_a, "expressions/other/mouth_closed.png")

print("Stage 4 (Face, Eyes, Expressions) extraction complete!")
