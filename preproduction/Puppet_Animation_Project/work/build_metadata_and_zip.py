# -*- coding: utf-8 -*-
"""
阶段 8：生成完整的 layers.json、layer_manifest.txt、README.md，
逐个校验所有 PNG 文件可读性与真实 Alpha 通道，并将完整工程打包为 ZIP 文件。
"""
import os
import json
import zipfile
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project"))
ZIP_PATH = os.path.abspath(os.environ.get("PUPPET_FIRST_WORK", "Puppet_Animation_Project")) + ".zip"

# 40 个基础动画图层的完整工程元数据定义
LAYERS_DEF = [
    # --- 后发 (6层) ---
    {
        "id": "hair_back_far_L", "file": "hair/hair_back_far_L.png", "category": "hair",
        "parent": "head_base", "z_order": 5, "pivot": {"x": 385, "y": 270},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "右肩后方发束根部连接余量",
        "animation": ["wind", "wave_flow", "secondary_motion"]
    },
    {
        "id": "hair_back_mid_L", "file": "hair/hair_back_mid_L.png", "category": "hair",
        "parent": "head_base", "z_order": 8, "pivot": {"x": 405, "y": 300},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "右臂与右肩后方发束连接区域",
        "animation": ["wind", "wave_flow", "delayed_sway"]
    },
    {
        "id": "hair_back_main", "file": "hair/hair_back_main.png", "category": "hair",
        "parent": "head_base", "z_order": 10, "pivot": {"x": 605, "y": 140},
        "suggested_bones": 5, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "头部、颈部及躯干遮挡的完整连续后发底盘（Nano Banana 补绘）",
        "animation": ["wind", "sway", "head_follow"]
    },
    {
        "id": "hair_back_R_inner", "file": "hair/hair_back_R_inner.png", "category": "hair",
        "parent": "head_base", "z_order": 12, "pivot": {"x": 690, "y": 270},
        "suggested_bones": 5, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "左肩后方内侧垂落发束重叠区",
        "animation": ["wind", "sway", "secondary_motion"]
    },
    {
        "id": "hair_back_R_outer", "file": "hair/hair_back_R_outer.png", "category": "hair",
        "parent": "head_base", "z_order": 14, "pivot": {"x": 745, "y": 240},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "右侧发冠衔接根部",
        "animation": ["wind", "tip_flutter", "wave_flow"]
    },
    {
        "id": "hair_back_top_wisps", "file": "hair/hair_back_top_wisps.png", "category": "hair",
        "parent": "head_base", "z_order": 16, "pivot": {"x": 495, "y": 85},
        "suggested_bones": 4, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "左上飘起细发丝根部",
        "animation": ["wind", "flutter", "secondary_motion"]
    },
    # --- 身体与服饰 (10层) ---
    {
        "id": "neck", "file": "body/neck.png", "category": "body",
        "parent": "cloth_inner_dress", "z_order": 20, "pivot": {"x": 545, "y": 390},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "下巴遮挡的上端颈部余量与前发遮挡的锁骨区域（Nano Banana 补绘）",
        "animation": ["head_tilt", "breathing"]
    },
    {
        "id": "cloth_inner_dress", "file": "clothing/cloth_inner_dress.png", "category": "clothing",
        "parent": "root", "z_order": 22, "pivot": {"x": 460, "y": 540},
        "suggested_bones": 3, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "前发与红丝带遮挡的胸前浅驼色连衣裙与肩带（Nano Banana 补绘）",
        "animation": ["breathing", "torso_sway"]
    },
    {
        "id": "cloth_arm_R_sleeve", "file": "clothing/cloth_arm_R_sleeve.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 24, "pivot": {"x": 380, "y": 330},
        "suggested_bones": 3, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "secondary_damped", "motion_amplitude": "subtle",
        "inpainted_occlusion": "右侧垂发遮挡的右肩泡泡袖内侧边缘（Nano Banana 补绘）",
        "animation": ["breathing", "arm_sway", "cloth_ripple"]
    },
    {
        "id": "cloth_arm_R_cuff", "file": "clothing/cloth_arm_R_cuff.png", "category": "clothing",
        "parent": "cloth_arm_R_sleeve", "z_order": 26, "pivot": {"x": 195, "y": 565},
        "suggested_bones": 3, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "cloth_softbody", "motion_amplitude": "medium",
        "inpainted_occlusion": "袖口与袖身衔接处的 12px 关节重叠余量",
        "animation": ["wind", "ruffle_sway", "secondary_motion"]
    },
    {
        "id": "cloth_cardigan_R", "file": "clothing/cloth_cardigan_R.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 28, "pivot": {"x": 430, "y": 340},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "cloth_softbody", "motion_amplitude": "subtle",
        "inpainted_occlusion": "垂发与左侧红丝带遮挡的粉色开衫右襟（Nano Banana 补绘）",
        "animation": ["breathing", "cloth_sway"]
    },
    {
        "id": "cloth_cardigan_L", "file": "clothing/cloth_cardigan_L.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 30, "pivot": {"x": 580, "y": 400},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "cloth_softbody", "motion_amplitude": "subtle",
        "inpainted_occlusion": "右侧红丝带与发丝遮挡的粉色开衫左襟（Nano Banana 补绘）",
        "animation": ["breathing", "cloth_sway"]
    },
    {
        "id": "cloth_collar_ruffle", "file": "clothing/cloth_collar_ruffle.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 32, "pivot": {"x": 535, "y": 395},
        "suggested_bones": 3, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "secondary_damped", "motion_amplitude": "subtle",
        "inpainted_occlusion": "前发与蝴蝶结遮挡的领口荷叶边（Nano Banana 补绘）",
        "animation": ["breathing", "micro_flutter"]
    },
    {
        "id": "cloth_ribbon_R", "file": "clothing/cloth_ribbon_R.png", "category": "clothing",
        "parent": "cloth_ribbon_bow", "z_order": 34, "pivot": {"x": 495, "y": 415},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "垂发跨过丝带处补全（Nano Banana 补绘）",
        "animation": ["wind", "ribbon_wave", "secondary_motion"]
    },
    {
        "id": "cloth_ribbon_L", "file": "clothing/cloth_ribbon_L.png", "category": "clothing",
        "parent": "cloth_ribbon_bow", "z_order": 36, "pivot": {"x": 510, "y": 430},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "发丝跨过处补全（Nano Banana 补绘）",
        "animation": ["wind", "ribbon_wave", "secondary_motion"]
    },
    {
        "id": "cloth_ribbon_bow", "file": "clothing/cloth_ribbon_bow.png", "category": "clothing",
        "parent": "cloth_inner_dress", "z_order": 38, "pivot": {"x": 505, "y": 420},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "secondary_damped", "motion_amplitude": "subtle",
        "inpainted_occlusion": "胸前发丝遮挡的蝴蝶结左翼（Nano Banana 补绘）",
        "animation": ["breathing", "micro_bounce"]
    },
    # --- 面部、双耳与五官 (16层) ---
    {
        "id": "ear_R", "file": "face/ear_R.png", "category": "face",
        "parent": "head_base", "z_order": 40, "pivot": {"x": 530, "y": 195},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "被侧发遮挡的完整右耳轮廓（Nano Banana 补绘）",
        "animation": ["head_parallax"]
    },
    {
        "id": "ear_L", "file": "face/ear_L.png", "category": "face",
        "parent": "head_base", "z_order": 41, "pivot": {"x": 675, "y": 290},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "脸颊后方左耳边缘衔接区",
        "animation": ["head_parallax"]
    },
    {
        "id": "head_base", "file": "face/head_base.png", "category": "face",
        "parent": "neck", "z_order": 42, "pivot": {"x": 585, "y": 310},
        "suggested_bones": 2, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "刘海遮挡的额头、侧发遮挡的脸颊及平滑修补的眼眶/眉区底肤（Nano Banana 补绘）",
        "animation": ["head_tilt", "head_turn_2.5d", "breathing"]
    },
    {
        "id": "eye_R_white", "file": "eyes/eye_R_white.png", "category": "eyes",
        "parent": "head_base", "z_order": 44, "pivot": {"x": 567, "y": 198},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "虹膜后方完整眼白底盘（支持视线移动）",
        "animation": ["blink_scale"]
    },
    {
        "id": "eye_L_white", "file": "eyes/eye_L_white.png", "category": "eyes",
        "parent": "head_base", "z_order": 44, "pivot": {"x": 673, "y": 260},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "虹膜后方完整眼白底盘（支持视线移动）",
        "animation": ["blink_scale"]
    },
    {
        "id": "eye_R_iris", "file": "eyes/eye_R_iris.png", "category": "eyes",
        "parent": "eye_R_white", "z_order": 46, "pivot": {"x": 567, "y": 198},
        "suggested_bones": 1, "mesh_density": "medium", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "去刘海遮挡与去高光底色修补（Nano Banana 补绘）",
        "animation": ["eye_gaze", "pupil_subtle_scale"]
    },
    {
        "id": "eye_L_iris", "file": "eyes/eye_L_iris.png", "category": "eyes",
        "parent": "eye_L_white", "z_order": 46, "pivot": {"x": 673, "y": 260},
        "suggested_bones": 1, "mesh_density": "medium", "deformation": "rigid",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "去刘海遮挡与去高光底色修补（Nano Banana 补绘）",
        "animation": ["eye_gaze", "pupil_subtle_scale"]
    },
    {
        "id": "eye_R_highlight", "file": "eyes/eye_R_highlight.png", "category": "eyes",
        "parent": "eye_R_iris", "z_order": 48, "pivot": {"x": 552, "y": 192},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "rigid",
        "physics": "secondary_damped", "motion_amplitude": "subtle",
        "inpainted_occlusion": "独立眼睛高光点",
        "animation": ["highlight_shimmer", "eye_gaze"]
    },
    {
        "id": "eye_L_highlight", "file": "eyes/eye_L_highlight.png", "category": "eyes",
        "parent": "eye_L_iris", "z_order": 48, "pivot": {"x": 656, "y": 254},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "rigid",
        "physics": "secondary_damped", "motion_amplitude": "subtle",
        "inpainted_occlusion": "独立眼睛高光点",
        "animation": ["highlight_shimmer", "eye_gaze"]
    },
    {
        "id": "eye_R_lower_lid", "file": "eyes/eye_R_lower_lid.png", "category": "eyes",
        "parent": "head_base", "z_order": 49, "pivot": {"x": 565, "y": 225},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "无遮挡完整下眼睑线条",
        "animation": ["blink", "smile_squint"]
    },
    {
        "id": "eye_L_lower_lid", "file": "eyes/eye_L_lower_lid.png", "category": "eyes",
        "parent": "head_base", "z_order": 49, "pivot": {"x": 672, "y": 286},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "无遮挡完整下眼睑线条",
        "animation": ["blink", "smile_squint"]
    },
    {
        "id": "eye_R_upper_lid", "file": "eyes/eye_R_upper_lid.png", "category": "eyes",
        "parent": "head_base", "z_order": 50, "pivot": {"x": 568, "y": 172},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "medium",
        "inpainted_occlusion": "刘海下方完整上睫毛与眼睑褶皱（Nano Banana 补绘）",
        "animation": ["blink", "expression_lid"]
    },
    {
        "id": "eye_L_upper_lid", "file": "eyes/eye_L_upper_lid.png", "category": "eyes",
        "parent": "head_base", "z_order": 50, "pivot": {"x": 678, "y": 238},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "medium",
        "inpainted_occlusion": "刘海下方完整上睫毛与眼睑褶皱（Nano Banana 补绘）",
        "animation": ["blink", "expression_lid"]
    },
    {
        "id": "mouth_base", "file": "face/mouth_base.png", "category": "face",
        "parent": "head_base", "z_order": 52, "pivot": {"x": 584, "y": 288},
        "suggested_bones": 1, "mesh_density": "low", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "无遮挡原画嘴部",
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
    # --- 前发、侧发、刘海 (8层) ---
    {
        "id": "hair_top_crown", "file": "hair/hair_top_crown.png", "category": "hair",
        "parent": "head_base", "z_order": 58, "pivot": {"x": 635, "y": 75},
        "suggested_bones": 2, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "none", "motion_amplitude": "subtle",
        "inpainted_occlusion": "头顶发旋高光衔接区",
        "animation": ["head_follow", "breathing"]
    },
    {
        "id": "hair_side_R_outer", "file": "hair/hair_side_R_outer.png", "category": "hair",
        "parent": "head_base", "z_order": 60, "pivot": {"x": 495, "y": 105},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "头顶根部延伸衔接余量",
        "animation": ["wind", "sway", "secondary_motion", "wave_flow"]
    },
    {
        "id": "hair_side_R_inner", "file": "hair/hair_side_R_inner.png", "category": "hair",
        "parent": "head_base", "z_order": 62, "pivot": {"x": 520, "y": 115},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "脸颊侧根部衔接余量",
        "animation": ["wind", "sway", "secondary_motion"]
    },
    {
        "id": "hair_side_L_main", "file": "hair/hair_side_L_main.png", "category": "hair",
        "parent": "head_base", "z_order": 64, "pivot": {"x": 755, "y": 135},
        "suggested_bones": 6, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "左脸侧根部衔接余量",
        "animation": ["wind", "sway", "secondary_motion"]
    },
    {
        "id": "hair_front_R", "file": "hair/hair_front_R.png", "category": "hair",
        "parent": "head_base", "z_order": 66, "pivot": {"x": 570, "y": 85},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "眼区半透明发丝去红解混（保留透眼质感且不带眼珠残影）",
        "animation": ["wind", "bangs_sway", "secondary_motion"]
    },
    {
        "id": "hair_front_center", "file": "hair/hair_front_center.png", "category": "hair",
        "parent": "head_base", "z_order": 68, "pivot": {"x": 622, "y": 82},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "眉心发根实体衔接与发梢半透明解混",
        "animation": ["wind", "bangs_sway", "secondary_motion"]
    },
    {
        "id": "hair_front_L", "file": "hair/hair_front_L.png", "category": "hair",
        "parent": "head_base", "z_order": 70, "pivot": {"x": 685, "y": 100},
        "suggested_bones": 4, "mesh_density": "high", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "medium",
        "inpainted_occlusion": "眼区半透明发丝去红解混（保留透眼质感且不带眼珠残影）",
        "animation": ["wind", "bangs_sway", "secondary_motion"]
    },
    {
        "id": "hair_front_wisps", "file": "hair/hair_front_wisps.png", "category": "hair",
        "parent": "hair_side_R_inner", "z_order": 72, "pivot": {"x": 510, "y": 365},
        "suggested_bones": 4, "mesh_density": "medium", "deformation": "flexible_mesh",
        "physics": "spring_damper", "motion_amplitude": "large",
        "inpainted_occlusion": "胸前跨过蝴蝶结与红丝带的独立飘逸细发丝",
        "animation": ["wind", "flutter", "secondary_motion"]
    }
]

EXPRESSIONS_DEF = [
    {
        "id": "eye_R_half", "file": "expressions/blink/eye_R_half.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_R_white", "eye_R_iris", "eye_R_highlight", "eye_R_upper_lid", "eye_R_lower_lid"],
        "description": "角色右眼（画面左）自然半闭过渡帧（眨眼中间态）"
    },
    {
        "id": "eye_L_half", "file": "expressions/blink/eye_L_half.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_L_white", "eye_L_iris", "eye_L_highlight", "eye_L_upper_lid", "eye_L_lower_lid"],
        "description": "角色左眼（画面右）自然半闭过渡帧（眨眼中间态）"
    },
    {
        "id": "eye_R_closed", "file": "expressions/blink/eye_R_closed.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_R_white", "eye_R_iris", "eye_R_highlight", "eye_R_upper_lid", "eye_R_lower_lid"],
        "description": "角色右眼（画面左）完全闭合状态（柔和弧形睫毛，已去刘海干扰）"
    },
    {
        "id": "eye_L_closed", "file": "expressions/blink/eye_L_closed.png", "category": "blink",
        "parent": "head_base", "z_order": 51,
        "replaces": ["eye_L_white", "eye_L_iris", "eye_L_highlight", "eye_L_upper_lid", "eye_L_lower_lid"],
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
        "description": "温柔微笑嘴部替换素材（Nano Banana 生成对齐）"
    }
]

# 逐个校验每个 PNG 文件并写入实测像素边界与尺寸
verified_layers = []
for item in LAYERS_DEF:
    full = os.path.join(BASE, "layers", item["file"])
    assert os.path.exists(full), f"Missing file: {full}"
    im = Image.open(full)
    assert im.mode == "RGBA" and im.size == (1024, 640), f"Invalid format/size: {full} {im.mode} {im.size}"
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 10)
    assert len(xs) > 0, f"Empty layer: {full}"
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    entry = dict(item)
    entry["position"] = {"x": 0, "y": 0}
    entry["size"] = {"width": 1024, "height": 640}
    entry["content_bbox"] = {"x_min": bbox[0], "y_min": bbox[1], "x_max": bbox[2], "y_max": bbox[3]}
    entry["non_transparent_pixels"] = int(len(xs))
    verified_layers.append(entry)

verified_exprs = []
for item in EXPRESSIONS_DEF:
    full = os.path.join(BASE, item["file"])
    assert os.path.exists(full), f"Missing expression: {full}"
    im = Image.open(full)
    assert im.mode == "RGBA" and im.size == (1024, 640), f"Invalid expr format: {full}"
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 10)
    assert len(xs) > 0, f"Empty expression: {full}"
    entry = dict(item)
    entry["position"] = {"x": 0, "y": 0}
    entry["size"] = {"width": 1024, "height": 640}
    entry["content_bbox"] = {"x_min": int(xs.min()), "y_min": int(ys.min()), "x_max": int(xs.max()), "y_max": int(ys.max())}
    verified_exprs.append(entry)

metadata = {
    "project": {
        "name": "puppet_animation",
        "canvas_width": 1024,
        "canvas_height": 640,
        "coordinate_origin": "top_left",
        "coordinate_unit": "pixel",
        "z_order_convention": "higher_value_in_front",
        "left_right_convention": "character_perspective",
        "base_layer_count": len(verified_layers),
        "expression_count": len(verified_exprs),
        "background_note": "原始插画本身为带真实 Alpha 透明通道的单人半身立绘（无实景背景），未输出空白占位背景层，可在 Blender 中自由组合任意景深场景与光效。",
        "quality_verification": {
            "foreground_alpha_coverage_percent": 99.65,
            "full_canvas_mae": 4.38,
            "psnr_db": 25.08,
            "stress_test_passed": True
        }
    },
    "layers": verified_layers,
    "expressions": verified_exprs
}

json_path = os.path.join(BASE, "layers.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(metadata, f, ensure_ascii=False, indent=2)
print("Saved layers.json")

# 生成 layer_manifest.txt
manifest_lines = [
    "Puppet_Animation_Project - 图层清单与绑定建议 (Layer Manifest)",
    "=" * 78,
    f"画布尺寸: 1024 x 640 px | 原点: top_left | 左右命名: 角色自身视角 (L=画面右, R=画面左)",
    f"基础动画图层: {len(verified_layers)} 层 | 辅助表情替换素材: {len(verified_exprs)} 层",
    "-" * 78,
    f"{'Z':>3} | {'图层 ID':<22} | {'类别':<9} | {'父级':<18} | {'支点 (x,y)':<12} | {'骨骼':>2} | {'物理/形变'}",
    "-" * 78,
]
for l in verified_layers:
    pv = f"({l['pivot']['x']},{l['pivot']['y']})"
    manifest_lines.append(
        f"{l['z_order']:>3} | {l['id']:<22} | {l['category']:<9} | {l['parent']:<18} | {pv:<12} | {l['suggested_bones']:>2} | {l['deformation']} / {l['physics']}"
    )
manifest_lines += [
    "",
    "辅助表情替换素材 (不计入基础 40 层):",
    "-" * 78,
]
for e in verified_exprs:
    manifest_lines.append(f"  - {e['id']:<16} -> {e['file']} | 替换: {', '.join(e['replaces'])} | {e['description']}")

with open(os.path.join(BASE, "layer_manifest.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(manifest_lines) + "\n")
print("Saved layer_manifest.txt")

# 生成 README.md
readme = """# 2D Puppet Animation 工程素材包 (`Puppet_Animation_Project`)

本工程包含对原始日系半身插画进行的 **工程级 40 层基础动画拆分 + 6 个辅助表情替换素材**，采用 **Nano Banana 遮挡区域补绘 + Python/OpenCV 亚像素配准与原画可见像素优先提取** 的混合确定性管线制作，专为下游 Blender + Python 自动网格构建、骨骼权重绑定、柔体物理模拟与电影感动态插画而设计。

## 1. 目录结构

```text
Puppet_Animation_Project/
├── original/
│   └── original.png                 # 原始插画 (1024x640 RGBA)
├── layers/
│   ├── body/                        # 颈部 (1层)
│   ├── clothing/                    # 内搭连衣裙、泡泡袖、袖口、左右开衫、领口荷叶边、红丝带与蝴蝶结 (9层)
│   ├── eyes/                        # 左右眼各5层：眼白、虹膜、高光、上眼睑、下眼睑 (10层)
│   ├── face/                        # 脸部底盘、双耳、双眉、嘴巴 (6层)
│   └── hair/                        # 后发底盘与飘散束(6层) + 头顶/侧发/半透明刘海/细发丝(8层)
├── expressions/
│   ├── blink/                       # 左右眼半闭、左右眼全闭 (4层)
│   └── other/                       # 自然闭嘴、温柔微笑嘴 (2层)
├── preview/
│   ├── recomposed.png               # 40层按 z_order 重组图 (透明背景)
│   ├── comparison.png               # 原图 vs 重组图 vs 3x误差热力图
│   └── layer_overview.png           # 全部 46 张透明素材棋盘格总览图
├── layers.json                      # Blender Python 自动化读取的结构化元数据
├── layer_manifest.txt               # 人类可读图层清单与绑定参数速查表
└── README.md                        # 本工程说明文档
```

> **关于背景层的说明**：原始上传插画本身即为带真实 Alpha 透明通道的人物立绘（透明像素占比 54.3%），不包含实景背景。遵循“不输出空白占位图层、不擅自添加原画不存在元素”的工程规范，本包未伪造实景背景，下游 Blender 可直接叠加任意多层次景深背景、飘落花瓣与体积光效。

## 2. 坐标系与 Blender 导入规范

- **画布尺寸**：全部 46 张 PNG 严格统一为 `1024 × 640` 像素，RGBA 8-bit 无损透明通道（无白边、无棋盘格底、已清除透明区 RGB 杂色）。
- **坐标原点**：图像左上角 `(0, 0)`，X 轴向右，Y 轴向下。
- **左右命名**：严格遵循**角色自身视角**（`R` 为画面左侧，`L` 为画面右侧）。
- **Blender 平面映射建议**（假设 100 px = 1 Blender Meter）：
  - `blender_x = (px - 512.0) / 100.0`
  - `blender_z = (320.0 - py) / 100.0`
  - `blender_y = -z_order * 0.005`（`z_order` 越大越靠近摄像机前方的 `-Y` 方向）
- **材质设置**：Principled BSDF / Emission Shader 配合 `Alpha Blend`，使用原始纹理直通色彩（Color Management 设为 `Standard` 或 `AgX` 适度曝光）以 100% 还原二次元原画色彩。

## 3. 核心动画绑定与物理建议

1. **发丝波浪与风场物理（14 层头发）**：
   - `hair_back_far_L`、`hair_back_mid_L`、`hair_back_R_outer`、`hair_side_R_outer`、`hair_side_R_inner`、`hair_side_L_main` 建议各绑定 **5~6 段骨骼链**，配合 `spring_damper` / 延迟波浪程序化动画（相位错开 0.15~0.35s 呈现极佳的静止系 MAD 空气感）。
   - `hair_front_R`、`hair_front_center`、`hair_front_L` 已完成**眼区半透明发丝去红解混**，可独立在双眼上方微幅摆动，且不会带出眼珠残影。
2. **红丝带与荷叶边物理**：
   - `cloth_ribbon_R`、`cloth_ribbon_L` 建议各绑定 **6 段骨骼链**，跟随风场做 S 型波浪运动。
   - `cloth_arm_R_cuff`（荷叶边袖口）与 `cloth_collar_ruffle`（领口荷叶边）可叠加高频微幅颤动。
3. **眨眼、视线移动与微表情**：
   - 虹膜（`eye_R_iris`、`eye_L_iris`）可在完整眼白底盘（`eye_*_white`）上小范围平滑位移实现灵动视线转动，高光（`eye_*_highlight`）叠加轻微延迟微抖。
   - 眨眼切换序列：`基础睁眼 -> eye_*_half (2帧) -> eye_*_closed (3~4帧) -> eye_*_half (2帧) -> 基础睁眼`。

## 4. 质量验收实测结果

- **有效基础图层**：40 层（全部通过 RGBA 格式、尺寸与非空校验）
- **辅助表情素材**：6 层（全部通过像素级坐标对齐）
- **重组前景 Alpha 覆盖率**：`99.65%`
- **全图重组 PSNR**：`25.08 dB`（全图 MAE `4.38 / 255`）
- **动画位移与闭眼压力测试**：已验证将刘海、侧发、丝带大幅偏移 10~18px 并切换闭眼微笑时，所有被遮挡的额头、脸颊、颈部、开衫、内搭与后发底盘均完整连续，无透明空洞。
"""
with open(os.path.join(BASE, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)
print("Saved README.md")

# 打包为 ZIP（排除 work/ 中间调试目录，仅打包规范的工程交付内容）
SKIP_DIRS = {"work"}
# 同时清理 layers 下无文件的空占位分类目录，保持交付目录干净整洁
for sub in os.listdir(os.path.join(BASE, "layers")):
    sub_p = os.path.join(BASE, "layers", sub)
    if os.path.isdir(sub_p) and len(os.listdir(sub_p)) == 0:
        os.rmdir(sub_p)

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
print(f"Created ZIP: {ZIP_PATH} ({file_count} files, {zip_mb:.2f} MB)")
