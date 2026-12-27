#!/usr/bin/env python3
"""Read-only audit of portfolio material folders.

Reports file categories and suggests semantic names following:
    作品类型_项目名称_画面风格_版本编号.ext

Never moves, renames, or deletes any file.
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

VIDEO_EXT = {".mp4", ".mov", ".webm", ".m4v", ".avi", ".mkv"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".svg"}
DOC_EXT = {".md", ".txt", ".docx", ".pdf", ".json", ".csv"}

BAD_PATTERNS = (
    "新建文件夹", "最终版", "最终", "再改", "副本", "备份", "未命名",
    "final", "copy", "temp", "tmp", "untitled", "新建",
)
TYPE_HINTS = (
    "AI短剧", "AI微电影", "AI广告片", "AI漫剧", "品牌视觉", "课程案例", "个人实验作品",
)


def category_of(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in VIDEO_EXT:
        return "视频素材"
    if ext in IMAGE_EXT:
        return "图片素材"
    if ext in DOC_EXT:
        return "文档素材"
    return "其他"


def is_nonsemantic(stem: str) -> bool:
    if re.fullmatch(r"[\d\s_-]+", stem):
        return True
    low = stem.lower()
    return any(p.lower() in low for p in BAD_PATTERNS)


def guess_type(path: Path) -> str:
    haystack = f"{path.parent.name} {path.stem}"
    for hint in TYPE_HINTS:
        if hint.lower() in haystack.lower():
            return hint
    return "待定类型"


def suggest_name(path: Path) -> str:
    stem = re.sub(r"[\s_]+", "_", path.stem).strip("_")
    stem = re.sub(r"(?i)(final|最终版?|再改一下?|副本|copy\d*|新建文件夹)", "", stem).strip("_- ")
    if not stem or is_nonsemantic(stem):
        stem = "项目名称待补"
    return f"{guess_type(path)}_{stem}_画面风格待定_V01{path.suffix.lower()}"


def audit(root: Path) -> int:
    if not root.is_dir():
        print(f"错误：目录不存在或不是文件夹：{root}", file=sys.stderr)
        return 2

    files = sorted(p for p in root.rglob("*") if p.is_file())
    by_cat = defaultdict(list)
    issues = []
    for path in files:
        cat = category_of(path)
        by_cat[cat].append(path)
        if is_nonsemantic(path.stem):
            issues.append((path, suggest_name(path)))

    print(f"# 素材只读审计报告：{root}")
    print(f"文件总数：{len(files)}")
    for cat in ("视频素材", "图片素材", "文档素材", "其他"):
        print(f"- {cat}：{len(by_cat[cat])}")
    print()
    if not issues:
        print("未发现明显无语义文件名。")
        return 0

    print(f"## 需整理的文件名（{len(issues)} 项，仅建议、不改动文件）")
    for path, suggestion in issues:
        print(f"- {path.relative_to(root)}  →  {suggestion}")
    print()
    print("提示：移动或重命名前请先向用户说明操作逻辑，并保留原始文件。")
    return 0


def main() -> int:
    if len(sys.argv) != 2:
        print("用法：python audit_materials.py <素材目录>", file=sys.stderr)
        return 1
    return audit(Path(sys.argv[1]))


if __name__ == "__main__":
    sys.exit(main())
