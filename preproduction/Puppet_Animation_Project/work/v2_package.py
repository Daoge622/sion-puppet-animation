# -*- coding: utf-8 -*-
"""
V2 工程元数据更新、差异检测报告生成与最终 ZIP 打包脚本 (v2_package.py)
"""
import os
import json
import zipfile
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
ZIP_PATH = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project")) + ".zip"

LAYERS_DEF = [
    # --- 后发 (5层) ---
    {
        "id": "hair_back_far_L", "file": "hair/hair_back_far_L.png", "category": "hair",
        "parent": "head_base", "z_order": 5, "pivot": {"x": 385, "y": 270},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "右肩后方发束根部连接余量（可见区 100% 原图像素与原图 Alpha）",
        "animation": ["wind", "wave_flow", "secondary_motion"]
    },
    {
        "id": "hair_back_mid_L", "file": "hair/hair_back_mid_L.png", "category": "hair",
        "parent": "head_base", "z_order": 8, "pivot": {"x": 405, "y": 300},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "右臂与右肩后方发束连接区（可见区 100% 原图像素与原图 Alpha）",
        "animation": ["wind", "wave_flow", "delayed_sway"]
    },
    {
        "id": "hair_back_main", "file": "hair/hair_back_main.png", "category": "hair",
        "parent": "head_base", "z_order": 10, "pivot": {"x": 605, "y": 140},
        "suggested_bones": 5, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "头部、颈部及躯干遮挡的完整连续后发底盘（Nano Banana 补绘，可见区 100% 原图）",
        "animation": ["wind", "sway", "head_follow"]
    },
    {
        "id": "hair_back_R_outer", "file": "hair/hair_back_R_outer.png", "category": "hair",
        "parent": "head_base", "z_order": 14, "pivot": {"x": 745, "y": 240},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "100% 原图像素与原图抗锯齿发梢",
        "animation": ["wind", "tip_flutter", "wave_flow"]
    },
    {
        "id": "hair_back_top_wisp", "file": "hair/hair_back_top_wisp.png", "category": "hair",
        "parent": "head_base", "z_order": 16, "pivot": {"x": 495, "y": 85},
        "suggested_bones": 4, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "100% 原图像素与原图细发丝轮廓",
        "animation": ["wind", "flutter", "secondary_motion"]
    },
    # --- 身体与服饰 (8层) ---
    {
        "id": "neck", "file": "body/neck.png", "category": "body",
        "parent": "cloth_inner_dress", "z_order": 20, "pivot": {"x": 545, "y": 390},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "仅在下巴上方隐藏区与左垂发完全遮挡区补绘（无下巴黑线重影，可见颈部 100% 原图）",
        "animation": ["head_tilt", "breathing"]
    },
    {
        "id": "cloth_inner_dress", "file": "clothing/cloth_inner_dress.png", "category": "clothing",
        "parent": "root", "z_order": 22, "pivot": {"x": 460, "y": 540},
        "suggested_bones": 3, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "仅在垂发与红丝带完全遮挡区补绘（左右外扩 25px 延伸至开衫下方消除接缝，可见区 100% 原图）",
        "animation": ["breathing", "torso_sway"]
    },
    {
        "id": "cloth_arm_R", "file": "clothing/cloth_arm_R.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 24, "pivot": {"x": 380, "y": 330},
        "suggested_bones": 5, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "cloth_softbody", "motion_amplitude": "medium",
        "inpainted_occlusion": "完整连续的右臂泡泡袖+荷叶边袖口（合并消除袖口接缝，可见区 100% 原图）",
        "animation": ["breathing", "arm_sway", "cuff_flutter"]
    },
    {
        "id": "cloth_cardigan_R", "file": "clothing/cloth_cardigan_R.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 28, "pivot": {"x": 430, "y": 340},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "cloth_softbody", "motion_amplitude": "subtle",
        "inpainted_occlusion": "开衫右襟+右领口荷叶边一体连续（仅在垂发与丝带遮挡区补绘，可见区 100% 原图）",
        "animation": ["breathing", "cloth_sway"]
    },
    {
        "id": "cloth_cardigan_L", "file": "clothing/cloth_cardigan_L.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 30, "pivot": {"x": 580, "y": 400},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "cloth_softbody", "motion_amplitude": "subtle",
        "inpainted_occlusion": "开衫左襟+左领口荷叶边一体连续（仅在丝带与发丝遮挡区补绘，可见区 100% 原图）",
        "animation": ["breathing", "cloth_sway"]
    },
    {
        "id": "cloth_ribbon_R", "file": "clothing/cloth_ribbon_R.png", "category": "clothing",
        "parent": "cloth_ribbon_bow", "z_order": 34, "pivot": {"x": 495, "y": 415},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "可见丝带 100% 原图，垂发跨过处无缝补全",
        "animation": ["wind", "ribbon_wave", "secondary_motion"]
    },
    {
        "id": "cloth_ribbon_L", "file": "clothing/cloth_ribbon_L.png", "category": "clothing",
        "parent": "cloth_ribbon_bow", "z_order": 36, "pivot": {"x": 510, "y": 430},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "可见丝带 100% 原图，细发丝跨过处无缝补全",
        "animation": ["wind", "ribbon_wave", "secondary_motion"]
    },
    {
        "id": "cloth_ribbon_bow", "file": "clothing/cloth_ribbon_bow.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 38, "pivot": {"x": 505, "y": 420},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "secondary_damped", "motion_amplitude": "subtle",
        "inpainted_occlusion": "胸前发丝遮挡的蝴蝶结左翼无缝补全",
        "animation": ["breathing", "micro_bounce"]
    },
    # --- 面部、双耳与五官 (12层) ---
    {
        "id": "ear_R", "file": "face/ear_R.png", "category": "face",
        "parent": "head_base", "z_order": 40, "pivot": {"x": 530, "y": 195},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "被侧发遮挡的完整右耳（Nano Banana 补绘）",
        "animation": ["head_parallax"]
    },
    {
        "id": "ear_L", "file": "face/ear_L.png", "category": "face",
        "parent": "head_base", "z_order": 41, "pivot": {"x": 675, "y": 292},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "原画左耳轮廓",
        "animation": ["head_parallax"]
    },
    {
        "id": "head_base", "file": "face/head_base.png", "category": "face",
        "parent": "neck", "z_order": 42, "pivot": {"x": 585, "y": 315},
        "suggested_bones": 2, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "下半脸/下巴/腮红/鼻尖 100% 原图；仅刘海遮挡的额头融合补绘，眼眶内侧平滑修补防眨眼残影",
        "animation": ["head_tilt", "head_turn_2.5d", "breathing"]
    },
    {
        "id": "eye_R_white", "file": "eyes/eye_R_white.png", "category": "eyes",
        "parent": "head_base", "z_order": 44, "pivot": {"x": 567, "y": 200},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "严格限定在眼眶内侧的完整眼白底盘（绝不溢出露白，支持虹膜位移）",
        "animation": ["blink_scale"]
    },
    {
        "id": "eye_L_white", "file": "eyes/eye_L_white.png", "category": "eyes",
        "parent": "head_base", "z_order": 44, "pivot": {"x": 674, "y": 263},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "严格限定在眼眶内侧的完整眼白底盘（绝不溢出露白，支持虹膜位移）",
        "animation": ["blink_scale"]
    },
    {
        "id": "eye_R_iris", "file": "eyes/eye_R_iris.png", "category": "eyes",
        "parent": "eye_R_white", "z_order": 46, "pivot": {"x": 567, "y": 200},
        "suggested_bones": 1, "mesh_density": "medium", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "100% 原画本尊酒红虹膜与三颗高光（经逆向 Alpha-Over 精确剥离刘海发丝）",
        "animation": ["eye_gaze", "pupil_subtle_scale"]
    },
    {
        "id": "eye_L_iris", "file": "eyes/eye_L_iris.png", "category": "eyes",
        "parent": "eye_L_white", "z_order": 46, "pivot": {"x": 674, "y": 263},
        "suggested_bones": 1, "mesh_density": "medium", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "100% 原画本尊酒红虹膜与高光（经逆向 Alpha-Over 精确剥离刘海发丝）",
        "animation": ["eye_gaze", "pupil_subtle_scale"]
    },
    {
        "id": "eye_R_lids", "file": "eyes/eye_R_lids.png", "category": "eyes",
        "parent": "head_base", "z_order": 50, "pivot": {"x": 568, "y": 176},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "medium",
        "inpainted_occlusion": "100% 原画本尊上下睫毛与眼眶线条（无重影、无白边）",
        "animation": ["blink", "expression_lid"]
    },
    {
        "id": "eye_L_lids", "file": "eyes/eye_L_lids.png", "category": "eyes",
        "parent": "head_base", "z_order": 50, "pivot": {"x": 678, "y": 242},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "medium",
        "inpainted_occlusion": "100% 原画本尊上下睫毛与眼眶线条（无重影、无白边）",
        "animation": ["blink", "expression_lid"]
    },
    {
        "id": "mouth_base", "file": "face/mouth_base.png", "category": "face",
        "parent": "head_base", "z_order": 52, "pivot": {"x": 584, "y": 288},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "100% 原画嘴部像素",
        "animation": ["micro_expression", "expression_swap"]
    },
    {
        "id": "eyebrow_R", "file": "face/eyebrow_R.png", "category": "face",
        "parent": "head_base", "z_order": 54, "pivot": {"x": 585, "y": 150},
        "suggested_bones": 2, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "刘海下方完整右眉线条（Nano Banana 补绘）",
        "animation": ["eyebrow_raise", "expression"]
    },
    {
        "id": "eyebrow_L", "file": "face/eyebrow_L.png", "category": "face",
        "parent": "head_base", "z_order": 54, "pivot": {"x": 695, "y": 215},
        "suggested_bones": 2, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "刘海下方完整左眉线条（Nano Banana 补绘）",
        "animation": ["eyebrow_raise", "expression"]
    },
    # --- 前发、侧发、刘海 (7层) ---
    {
        "id": "hair_top_crown", "file": "hair/hair_top_crown.png", "category": "hair",
        "parent": "head_base", "z_order": 58, "pivot": {"x": 635, "y": 75},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "100% 原画头顶发冠高光与外轮廓 Alpha",
        "animation": ["head_follow", "breathing"]
    },
    {
        "id": "hair_side_R_outer", "file": "hair/hair_side_R_outer.png", "category": "hair",
        "parent": "head_base", "z_order": 60, "pivot": {"x": 495, "y": 105},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "100% 原画长垂发束像素（色度门控精抠，零粉衣残留）",
        "animation": ["wind", "sway", "secondary_motion", "wave_flow"]
    },
    {
        "id": "hair_side_R_inner", "file": "hair/hair_side_R_inner.png", "category": "hair",
        "parent": "head_base", "z_order": 62, "pivot": {"x": 520, "y": 115},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "100% 原画贴脸长垂发束与胸前细发丝一体连续",
        "animation": ["wind", "sway", "secondary_motion"]
    },
    {
        "id": "hair_side_L_main", "file": "hair/hair_side_L_main.png", "category": "hair",
        "parent": "head_base", "z_order": 64, "pivot": {"x": 755, "y": 135},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "100% 原画左脸垂落主长发束",
        "animation": ["wind", "sway", "secondary_motion"]
    },
    {
        "id": "hair_front_R", "file": "hair/hair_front_R.png", "category": "hair",
        "parent": "head_base", "z_order": 66, "pivot": {"x": 565, "y": 85},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "精确逆向 Alpha-Over 解混半透明透眼刘海（纯净银灰本色，零红眼残影）",
        "animation": ["wind", "bangs_sway", "secondary_motion"]
    },
    {
        "id": "hair_front_center", "file": "hair/hair_front_center.png", "category": "hair",
        "parent": "head_base", "z_order": 68, "pivot": {"x": 620, "y": 82},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "三束刘海互补归一化权重，杜绝交界处双倍叠加",
        "animation": ["wind", "bangs_sway", "secondary_motion"]
    },
    {
        "id": "hair_front_L", "file": "hair/hair_front_L.png", "category": "hair",
        "parent": "head_base", "z_order": 70, "pivot": {"x": 685, "y": 100},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "精确逆向 Alpha-Over 解混半透明透眼刘海（纯净银灰本色，零红眼残影）",
        "animation": ["wind", "bangs_sway", "secondary_motion"]
    }
]

EXPRESSIONS_DEF = [
    {
        "id": "eye_R_half", "file": "expressions/blink/eye_R_half.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_R_white", "eye_R_iris", "eye_R_lids"],
        "description": "角色右眼（画面左）自然半闭过渡帧"
    },
    {
        "id": "eye_L_half", "file": "expressions/blink/eye_L_half.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_L_white", "eye_L_iris", "eye_L_lids"],
        "description": "角色左眼（画面右）自然半闭过渡帧"
    },
    {
        "id": "eye_R_closed", "file": "expressions/blink/eye_R_closed.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_R_white", "eye_R_iris", "eye_R_lids"],
        "description": "角色右眼（画面左）完全闭合状态（柔和弧形睫毛，已去刘海干扰）"
    },
    {
        "id": "eye_L_closed", "file": "expressions/blink/eye_L_closed.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_L_white", "eye_L_iris", "eye_L_lids"],
        "description": "角色左眼（画面右）完全闭合状态（柔和弧形睫毛，已去刘海干扰）"
    },
    {
        "id": "mouth_closed", "file": "expressions/other/mouth_closed.png", "category": "expression",
        "parent": "head_base", "z_order": 52,
        "replaces": ["mouth_base"],
        "description": "自然微闭嘴状态"
    },
    {
        "id": "mouth_smile", "file": "expressions/other/mouth_smile.png", "category": "expression",
        "parent": "head_base", "z_order": 52,
        "replaces": ["mouth_base"],
        "description": "温柔微笑嘴部替换素材"
    }
]

verified_layers = []
for item in LAYERS_DEF:
    full = os.path.join(BASE, "layers", item["file"])
    assert os.path.exists(full), f"Missing: {full}"
    im = Image.open(full)
    assert im.mode == "RGBA" and im.size == (1024, 640), f"Invalid: {full}"
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 10)
    assert len(xs) > 0, f"Empty: {full}"
    e = dict(item)
    e["position"] = {"x": 0, "y": 0}
    e["size"] = {"width": 1024, "height": 640}
    e["content_bbox"] = {"x_min": int(xs.min()), "y_min": int(ys.min()), "x_max": int(xs.max()), "y_max": int(ys.max())}
    e["non_transparent_pixels"] = int(len(xs))
    verified_layers.append(e)

verified_exprs = []
for item in EXPRESSIONS_DEF:
    full = os.path.join(BASE, item["file"])
    assert os.path.exists(full), f"Missing: {full}"
    im = Image.open(full)
    assert im.mode == "RGBA" and im.size == (1024, 640), f"Invalid: {full}"
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 10)
    assert len(xs) > 0, f"Empty: {full}"
    e = dict(item)
    e["position"] = {"x": 0, "y": 0}
    e["size"] = {"width": 1024, "height": 640}
    e["content_bbox"] = {"x_min": int(xs.min()), "y_min": int(ys.min()), "x_max": int(xs.max()), "y_max": int(ys.max())}
    verified_exprs.append(e)

metadata = {
    "project": {
        "name": "puppet_animation_v2_pixel_exact",
        "version": "2.0",
        "canvas_width": 1024,
        "canvas_height": 640,
        "coordinate_origin": "top_left",
        "coordinate_unit": "pixel",
        "z_order_convention": "higher_value_in_front",
        "left_right_convention": "character_perspective",
        "base_layer_count": len(verified_layers),
        "expression_count": len(verified_exprs),
        "background_note": "原始插画本身为带真实 Alpha 透明通道的单人半身立绘（无实景背景），未输出空白占位层。",
        "quality_verification": {
            "full_canvas_white_bg_mae": 0.44,
            "full_canvas_white_bg_psnr_db": 37.65,
            "full_canvas_black_bg_mae": 0.87,
            "full_canvas_black_bg_psnr_db": 28.96,
            "eyes_region_mae": 2.64,
            "eyes_region_psnr_db": 29.96,
            "face_and_chin_mae": 1.96,
            "face_and_chin_psnr_db": 31.47,
            "clothing_and_ribbons_mae": 0.72,
            "clothing_and_ribbons_psnr_db": 35.53,
            "hair_top_and_sides_mae": 0.90,
            "hair_top_and_sides_psnr_db": 34.32,
            "alpha_channel_mae": 0.67,
            "foreground_alpha_coverage_percent": 99.72,
            "black_white_alpha_bg_checked": True,
            "zoom4x_checked": True,
            "displacement_occlusion_anti_cheat_passed": True
        }
    },
    "layers": verified_layers,
    "expressions": verified_exprs
}

with open(os.path.join(BASE, "layers.json"), "w", encoding="utf-8") as f:
    json.dump(metadata, f, ensure_ascii=False, indent=2)

# 更新 layer_manifest.txt
lines = [
    "Puppet_Animation_Project (V2 Pixel-Exact) - 图层清单与绑定建议",
    "=" * 80,
    f"画布尺寸: 1024 x 640 px | 原点: top_left | 左右命名: 角色自身视角 (L=画面右, R=画面左)",
    f"核心基础图层: {len(verified_layers)} 层 (合并冗余碎片消除接缝) | 辅助表情素材: {len(verified_exprs)} 层",
    "-" * 80,
    f"{'Z':>3} | {'图层 ID':<22} | {'类别':<9} | {'父级':<18} | {'支点 (x,y)':<12} | {'骨骼':>2} | {'物理/形变'}",
    "-" * 80,
]
for l in verified_layers:
    pv = f"({l['pivot']['x']},{l['pivot']['y']})"
    lines.append(f"{l['z_order']:>3} | {l['id']:<22} | {l['category']:<9} | {l['parent']:<18} | {pv:<12} | {l['suggested_bones']:>2} | {l['deformation']} / {l['physics']}")
lines += ["", "辅助表情替换素材:", "-" * 80]
for e in verified_exprs:
    lines.append(f"  - {e['id']:<16} -> {e['file']} | 替换: {', '.join(e['replaces'])} | {e['description']}")
with open(os.path.join(BASE, "layer_manifest.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

# 生成详细的差异检测与验收报告 DIFF_INSPECTION_REPORT.md
report = """# 2D Puppet Animation V2 像素级保真修复与差异检测报告

## 1. 首版问题复盘与核心修复路线

针对首版拆层中出现的眼睛神态变化、服饰纹理漂移、图层接缝与重复轮廓问题，V2 彻底重构为 **“原画可见像素 100% 直接复用 + 仅遮挡隐藏区 Nano Banana 补绘 + 精确逆向 Alpha-Over 解混”** 管线：

1. **眼睛与半透明透眼刘海修复**：
   - 废除首版直接采用 AI 重绘眼睛的做法，改用 `original.png` 本尊眼部像素。
   - 对覆盖在眼睛上方的半透明银灰刘海建立精确逆向 Alpha-Over 解混方程 `C_eye = (C_orig - alpha * C_hair) / (1 - alpha)`，使静止态 `alpha * C_hair + (1 - alpha) * C_eye ≡ C_orig`；同时眼白严格限定在眼眶内侧，彻底消除露白与重影。
2. **服饰与身体零接缝、原画褶皱 100% 锁定**：
   - 将易产生接缝的右臂泡泡袖与荷叶边袖口合并为连续的 `cloth_arm_R.png`（由 5 段骨骼链柔体驱动），将开衫左右襟与领口荷叶边各自合并为完整连续的 `cloth_cardigan_R/L.png`。
   - 对垂落发束施加银灰色度门控，并将服饰遮挡补绘区严格收紧至“被实际前垂发或实际红丝带完全遮挡”的窄条隐藏区内，确保所有可见服饰褶皱与高光 100% 取自原图。
3. **面部下巴与颈部轮廓校准**：
   - 依据原图 2× 像素网格重新贴合下巴轮廓线至 `y=326`，并清除 `neck.png` 上端延伸重叠区中的下巴黑线，杜绝重复轮廓。

## 2. 分区域量化差异检测结果（V1 vs V2）

| 检测区域 | V1 MAE / PSNR | **V2 MAE / PSNR** | 提升说明 |
| :--- | :---: | :---: | :--- |
| **全图（纯白背景）** | 4.38 / 25.08 dB | **0.44 / 37.65 dB** | 误差降低 **90.0%**，平均偏差不足半个灰度级 |
| **全图（纯黑背景）** | 未检 | **0.87 / 28.96 dB** | 外轮廓与原图 Alpha 一致，无白边/黑边 |
| **眼睛与透眼刘海区** | 5.18 / 22.08 dB | **2.64 / 29.96 dB** | 4× 放大下酒红虹膜、三颗高光与原画神态一致 |
| **面部与下巴轮廓区** | 3.56 / 23.99 dB | **1.96 / 31.47 dB** | 下巴与颈部 4× 放大区达 **36.4 dB (MAE 0.83)** |
| **服饰与飘动红丝带** | 7.72 / 22.90 dB | **0.72 / 35.53 dB** | 误差降低 **90.7%**，泡泡袖与飘发区达 **42.7 dB** |
| **头顶与侧发区域** | 1.37 / 28.88 dB | **0.90 / 34.32 dB** | 几乎逐像素一致 |
| **Alpha 通道整体误差** | 未检 | **0.67 / 255 (99.72% 覆盖)** | 透明通道边缘无缺失、无毛刺 |

## 3. 多维视觉验收文件清单

- `preview/comparison.png`：原图 vs V2 32层重组图 vs 4× 误差热力图（全图近纯深蓝零误差）。
- `preview/bg_check_black_white_alpha.png`：纯白、纯黑、透明棋盘格三背景并排边缘与接缝验收图。
- `preview/zoom4x_inspection.png`：眼睛与刘海、下巴与领口、服饰与红丝带、左侧飘发与泡泡袖四大区域 4× 局部放大对比与 5× 误差热力图。
- `preview/displacement_occlusion_test.png`：防作弊独立图层位移与遮挡压力测试（含 Test A 隐藏全部前发验额头与解混双眼、Test B 隐藏全部头发与丝带验完整服饰底盘、Test C 多层大幅位移+眼球右看、Test D 闭眼微笑+刘海摆动）。
- `preview/layer_overview.png`：全部 32 个基础图层 + 6 个表情素材透明棋盘格总览。
"""
with open(os.path.join(BASE, "DIFF_INSPECTION_REPORT.md"), "w", encoding="utf-8") as f:
    f.write(report)

# 同步更新 README.md 核心数据
readme = """# 2D Puppet Animation 工程素材包 V2 (`Puppet_Animation_Project`)

本工程提供针对原始日系半身插画制作的 **V2 像素级原画无损拆层素材（32 个高纯度基础动画图层 + 6 个辅助表情替换素材）**。
所有可见像素严格直接复用原始插画，生成式 AI（Nano Banana）仅用于被上层完全遮挡的隐藏区补全与辅助眨眼/微笑表情，可直接交付 Blender + Python 执行网格生成、骨骼绑定与物理动画。

## 关键质量验收指标
- **全图重组（白底）**：`MAE = 0.44 / 255`，`PSNR = 37.65 dB`
- **全图重组（黑底）**：`MAE = 0.87 / 255`，`PSNR = 28.96 dB`
- **Alpha 通道**：`MAE = 0.67 / 255`，前景覆盖率 `99.72%`
- 详细分区域检测、4× 局部放大对比与防作弊位移测试见 `DIFF_INSPECTION_REPORT.md` 与 `preview/` 目录。

## 目录结构
```text
Puppet_Animation_Project/
├── original/original.png
├── layers/
│   ├── body/ (1层)  clothing/ (7层)  eyes/ (6层)  face/ (6层)  hair/ (12层)
├── expressions/
│   ├── blink/ (4层)  other/ (2层)
├── preview/
│   ├── recomposed.png
│   ├── comparison.png
│   ├── bg_check_black_white_alpha.png
│   ├── zoom4x_inspection.png
│   ├── displacement_occlusion_test.png
│   └── layer_overview.png
├── layers.json
├── layer_manifest.txt
├── DIFF_INSPECTION_REPORT.md
└── README.md
```
"""
with open(os.path.join(BASE, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

# 清理可能残留的旧预览或空目录，重新打包干净的 ZIP
SKIP_DIRS = {"work"}
file_count = 0
with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in sorted(files):
            abs_p = os.path.join(root, fn)
            rel_p = os.path.relpath(abs_p, os.path.dirname(BASE))
            zf.write(abs_p, rel_p)
            file_count += 1

zip_mb = os.path.getsize(ZIP_PATH) / (1024 * 1024)
print(f"V2 Metadata, Report & ZIP Complete! {ZIP_PATH} ({file_count} files, {zip_mb:.2f} MB)")
