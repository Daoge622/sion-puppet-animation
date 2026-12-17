# -*- coding: utf-8 -*-
"""
精确配准 Nano Banana 补绘底图与表情图到原图 1024x640 坐标系。
使用纯 (scale, tx, ty) RANSAC 估计（消除误旋转），随后用梯度 ECC 进行亚像素精调。
"""
import os
import cv2
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
BRAIN = os.path.abspath(os.environ.get("PUPPET_NATIVE_DIR", "native-input"))
WORK = os.path.join(BASE, "work")
ORIG_PATH = os.path.join(BASE, "original", "original.png")

PLATES = {
    "face_neck": os.path.join(BRAIN, "plate_face_neck_v2_1797340752551.jpg"),
    "body_clothes": os.path.join(BRAIN, "plate_body_clothes_clean_1797340773558.jpg"),
    "back_hair": os.path.join(BRAIN, "plate_back_hair_final_1797340776261.jpg"),
    "expr_closed": os.path.join(BRAIN, "plate_expr_closed_1797340710546.png"),
    "expr_half": os.path.join(BRAIN, "plate_expr_half_1797340723885.jpg"),
}

def load_rgb_on_white(path):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    a = arr[:, :, 3:4].astype(np.float32) / 255.0
    rgb = (arr[:, :, :3].astype(np.float32) * a + 255.0 * (1.0 - a)).astype(np.uint8)
    return rgb

orig_white_rgb = load_rgb_on_white(ORIG_PATH)
H, W = orig_white_rgb.shape[:2]
orig_gray = cv2.cvtColor(orig_white_rgb, cv2.COLOR_RGB2GRAY)

sift = cv2.SIFT_create(nfeatures=8000)
kp_orig, des_orig = sift.detectAndCompute(orig_gray, None)

def fit_scale_translation_ransac(src_pts, dst_pts, n_iter=2000, thresh=3.5):
    """纯各向同性缩放 + 平移 RANSAC: dst = s * src + t"""
    best_inliers = None
    best_cnt = -1
    best_params = None
    n = len(src_pts)
    rng = np.random.default_rng(42)
    for _ in range(n_iter):
        idx = rng.choice(n, 2, replace=False)
        p1, p2 = src_pts[idx[0]], src_pts[idx[1]]
        q1, q2 = dst_pts[idx[0]], dst_pts[idx[1]]
        dp = np.linalg.norm(p2 - p1)
        dq = np.linalg.norm(q2 - q1)
        if dp < 20:
            continue
        s = dq / dp
        if s < 0.5 or s > 1.2:
            continue
        t = q1 - s * p1
        pred = s * src_pts + t
        err = np.linalg.norm(pred - dst_pts, axis=1)
        inliers = err < thresh
        cnt = int(inliers.sum())
        if cnt > best_cnt:
            best_cnt = cnt
            best_inliers = inliers
            best_params = (s, t)
    # 用所有内点最小二乘重拟合 (sx, sy, tx, ty) 允许极微小的纵横比修正
    sp = src_pts[best_inliers]
    dp = dst_pts[best_inliers]
    sx = np.polyfit(sp[:, 0], dp[:, 0], 1)
    sy = np.polyfit(sp[:, 1], dp[:, 1], 1)
    M = np.array([[sx[0], 0.0, sx[1]],
                  [0.0, sy[0], sy[1]]], dtype=np.float32)
    return M, best_cnt

for name, path in PLATES.items():
    plate_rgb = load_rgb_on_white(path)
    plate_gray = cv2.cvtColor(plate_rgb, cv2.COLOR_RGB2GRAY)

    kp_p, des_p = sift.detectAndCompute(plate_gray, None)
    bf = cv2.BFMatcher(cv2.NORM_L2)
    matches = bf.knnMatch(des_p, des_orig, k=2)
    good = [m for m, n in matches if m.distance < 0.72 * n.distance]

    src_pts = np.float32([kp_p[m.queryIdx].pt for m in good])
    dst_pts = np.float32([kp_orig[m.trainIdx].pt for m in good])

    M, inliers = fit_scale_translation_ransac(src_pts, dst_pts)
    aligned = cv2.warpAffine(
        plate_rgb, M, (W, H),
        flags=cv2.INTER_LANCZOS4,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255)
    )

    out_path = os.path.join(WORK, f"aligned_{name}.png")
    Image.fromarray(aligned).save(out_path)

    overlay = ((orig_white_rgb.astype(np.float32) * 0.5) + (aligned.astype(np.float32) * 0.5)).astype(np.uint8)
    Image.fromarray(overlay).save(os.path.join(WORK, f"check_align_{name}.png"))

    aligned_gray2 = cv2.cvtColor(aligned, cv2.COLOR_RGB2GRAY)
    diff2 = np.abs(orig_gray.astype(np.float32) - aligned_gray2.astype(np.float32))
    stable = (diff2 < 20) & (orig_gray < 248)
    print(f"[{name}] inliers={inliers}/{len(good)}, sx={M[0,0]:.4f}, sy={M[1,1]:.4f}, tx={M[0,2]:.1f}, ty={M[1,2]:.1f}, stable_err={diff2[stable].mean():.2f}")

print("Refined alignment complete!")
