#!/usr/bin/env python3
"""Validate a LibTV shot specification JSON before generating.

Usage:
    python validate_prompt_spec.py shot.json
    python validate_prompt_spec.py --example   # print a minimal valid example

Checks required slots, asset role separation, start/process/end motion,
and explicit keep/exclude declarations. No third-party dependencies.
"""

import json
import sys
from pathlib import Path

REF_TYPES = {"reference_video", "depth_video", "whitebox"}
OWNED_TYPES = {"character", "scene", "prop"}
REF_ROLE_FORBIDDEN = ["决定人物", "决定最终", "外观", "材质", "服装", "脸型", "色调"]
ORIGIN_EXCLUDE_HINTS = ["原片", "白模灰", "标识", "文字", "额外人物", "简化面孔"]


def validate(spec: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    for key in ("story", "goal", "assets", "action", "motion", "must_keep", "exclude"):
        if key not in spec:
            errors.append(f"缺少必填字段: {key}")

    if isinstance(spec.get("story"), str) and not spec["story"].strip():
        errors.append("story 不能为空")
    if isinstance(spec.get("goal"), str) and not spec["goal"].strip():
        errors.append("goal 不能为空")
    if isinstance(spec.get("action"), str) and not spec["action"].strip():
        errors.append("action 不能为空；每镜头只设一个主要动作")

    assets = spec.get("assets")
    if isinstance(assets, list):
        types = set()
        for i, item in enumerate(assets):
            if not isinstance(item, dict) or not item.get("type") or not item.get("role"):
                errors.append(f"assets[{i}] 必须同时包含 type 与 role")
                continue
            t = str(item["type"])
            r = str(item["role"])
            types.add(t)
            if t in REF_TYPES:
                for word in REF_ROLE_FORBIDDEN:
                    if word in r:
                        errors.append(
                            f"assets[{i}] ({t}) 的 role 含外观职责词「{word}」；"
                            "参考类素材只提供镜头/运动/空间信息"
                        )
        if not (types & OWNED_TYPES):
            errors.append("assets 至少需声明 character / scene / prop 之一作为自有外观来源")
    elif assets is not None:
        errors.append("assets 必须是数组")

    motion = spec.get("motion")
    if isinstance(motion, dict):
        for stage in ("start", "process", "end"):
            if not str(motion.get(stage, "")).strip():
                errors.append(f"motion.{stage} 必须说明人物、相机或物件状态")
    elif motion is not None:
        errors.append("motion 必须是对象，含 start/process/end")

    for key in ("must_keep", "exclude"):
        val = spec.get(key)
        if val is not None and (not isinstance(val, list) or not val):
            errors.append(f"{key} 必须是非空数组")

    excludes = " ".join(map(str, spec.get("exclude", [])))
    if not any(h in excludes for h in ORIGIN_EXCLUDE_HINTS):
        warnings.append("exclude 未显式排除原片人物/标识或白模灰材质，建议补充")

    if spec.get("method") not in (None, "L1", "L2", "L3"):
        warnings.append("method 建议取 L1 / L2 / L3 以便归档")

    return errors, warnings


EXAMPLE = {
    "method": "L1",
    "story": "女信使进入废弃车站，发现旧信箱缝隙亮起微光",
    "goal": "让观众先注意到异常微光，再看见信使的反应",
    "assets": [
        {"type": "character", "role": "决定人物身份、脸型、发型与服装"},
        {"type": "scene", "role": "决定废弃车站空间、材质与偏冷光线"},
        {"type": "prop", "role": "决定旧信箱形状、颜色与缝隙细节"},
        {"type": "reference_video", "role": "仅提供景别变化、相机视角与推进节奏"},
    ],
    "action": "向信箱迈出一步后停住，视线落在缝隙",
    "motion": {
        "start": "相机在人物身后中景，人物位于画面左侧，信箱在右前方",
        "process": "人物迈一步停住，镜头缓慢推进",
        "end": "同时保留人物侧脸与信箱暖色微光",
    },
    "must_keep": ["角色身份与服装一致", "车站布局连续", "冷环境与暖微光对比"],
    "exclude": ["不沿用原片人物、服装、标识或文字", "不增加额外人物或多余道具"],
}


def main() -> int:
    if "--example" in sys.argv:
        print(json.dumps(EXAMPLE, ensure_ascii=False, indent=2))
        return 0
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"文件不存在: {path}", file=sys.stderr)
        return 2
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"JSON 解析失败: {exc}", file=sys.stderr)
        return 2
    if not isinstance(spec, dict):
        print("JSON 顶层必须是对象", file=sys.stderr)
        return 2

    errors, warnings = validate(spec)
    for w in warnings:
        print(f"[WARN] {w}")
    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        print(f"校验未通过：{len(errors)} 项错误")
        return 1
    print("校验通过：剧情、目标、素材职责、动作、起止状态与保留/排除项均完整")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
