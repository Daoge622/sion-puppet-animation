# -*- coding: utf-8 -*-
"""
V2 工程级原画像素无损分层引擎 —— 模块 1：核心工具与精确语义分区 (v2_common.py)

核心数学原则（静止态零失真定理）：
1. 所有原画可见像素 100% 直接取自 original.png，严禁用生成底图覆盖可见区域。
2. 生成式补绘底图（Nano Banana）仅用于“被更高 Z-order 图层完全遮挡的隐藏区（Occlusion Margin）”。
3. 消除接缝原则：上层图层拥有 1px 抗锯齿边界，下层图层必须以 Alpha=1.0 完整延伸至上层下方
   至少 15~30px，确保 alpha_over 合成后不存在任何半透明暗缝、白边或透明空洞。
"""
import os
import cv2
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
WORK = os.path.join(BASE, "work")
ORIG_PATH = os.path.join(BASE, "original", "original.png")

def load_all_sources():
    orig_rgba = np.array(Image.open(ORIG_PATH).convert("RGBA"))
    orig_rgb = orig_rgba[:, :, :3].copy()
    orig_a = orig_rgba[:, :, 3].astype(np.float32) / 255.0
    # 预乘白底版本（仅用于色差分析，输出严禁使用白底）
    orig_white = (orig_rgb.astype(np.float32) * orig_a[:, :, None] + 255.0 * (1.0 - orig_a[:, :, None])).astype(np.uint8)

    plates = {}
    for name in ["face_neck", "body_clothes", "back_hair", "expr_closed", "expr_half"]:
        p = os.path.join(WORK, f"aligned_{name}.png")
        plates[name] = np.array(Image.open(p).convert("RGB"))
    return orig_rgba, orig_rgb, orig_a, orig_white, plates

def poly_mask(shape, pts, feather=0.0):
    H, W = shape[:2]
    m = np.zeros((H, W), dtype=np.float32)
    cv2.fillPoly(m, [np.array(pts, dtype=np.int32)], 1.0)
    if feather > 0:
        k = max(3, int(round(feather * 4)) | 1)
        m = cv2.GaussianBlur(m, (k, k), feather)
    return m

def color_match_affine(src_rgb, ref_rgb, mask_bool):
    """在参考区域上做均值+标准差色彩匹配，消除补绘底图与原图的微弱色温差"""
    if mask_bool.sum() < 40:
        return src_rgb.copy()
    out = src_rgb.astype(np.float32)
    for c in range(3):
        s_vals = src_rgb[:, :, c][mask_bool].astype(np.float32)
        r_vals = ref_rgb[:, :, c][mask_bool].astype(np.float32)
        s_mean, s_std = s_vals.mean(), max(s_vals.std(), 1.0)
        r_mean, r_std = r_vals.mean(), max(r_vals.std(), 1.0)
        scale = np.clip(r_std / s_std, 0.85, 1.18)
        out[:, :, c] = np.clip((out[:, :, c] - s_mean) * scale + r_mean, 0, 255)
    return out.astype(np.uint8)

def save_layer_rgba(rgb, alpha_f, rel_path):
    """保存 1024x640 RGBA PNG，严格清除全透明区 RGB 杂色，返回像素统计"""
    a = np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)
    out = np.dstack([rgb.astype(np.uint8), a])
    out[a == 0, :3] = 0
    full = os.path.join(BASE, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    Image.fromarray(out, "RGBA").save(full)
    nz = int((a > 10).sum())
    ys, xs = np.where(a > 10)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if nz > 0 else (0, 0, 0, 0)
    print(f"Saved {rel_path:42s} px={nz:6d} bbox={bbox}")
    return bbox, nz
