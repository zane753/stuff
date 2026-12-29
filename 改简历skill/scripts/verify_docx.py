#!/usr/bin/env python3
"""校验对标简历/自己的简历 docx：固定四块结构、机筛必须词命中率、
每条经历的能力模型为纯四字真言（【四字】〔硬实力｜所属大类｜T档〕／〔软实力｜所属大类〕）、
无抽象能力名冒充能力模型、无 AI 独立标签、无经历段公式与禁用词、
二次转义检查；可选用 --category-map 把第 2 步一手 JD 版表 6 导出的
「四字真言→所属大类」逐条比对，防止按词面猜类；可选用 --target-ats
做第二层命中校验（三段实习经历合起来须覆盖中实习目标岗位 ATS 要求的
全部硬／软实力大类）。

用法：
    python verify_docx.py <docx路径> [--tier T1] [--must "关键词1,关键词2"] [--category-map 映射.json] [--target-ats 目标岗位ATS.json] [--json]

--tier 取值：
    T0   只报 T0 顶配词（最高位标尺/差距清单用，不要求全命中，仅作提示）
    T1   对标简历主体（默认）
    T2   自己的简历主体
    all  三层合并检查

--must：第 2 步表 5 中标记为「必须」的机筛关键词，逗号分隔；给出命中数与 0-100 匹配比。
退出码：0=通过，1=发现问题。
"""
import argparse
import json
import re
import sys
import zipfile

# T 梯队词库按「职责动词 + 授权边界 + 背的指标」三件套归档；以本轮 JD 原文核对为准
T_TERMS = {
    "T0": [
        "损益", "定价策略", "take rate", "incrementality", "MMM", "GEO",
        "holistic traffic planning", "品牌盈利能力", "市场份额", "溢价分析",
    ],
    "T1": [
        "整合营销", "全域整合营销", "媒介投放", "效果媒介管理", "市场洞察", "消费者洞察",
        "经营复盘", "货盘规划", "货盘", "备货预测", "库存健康", "生命周期运营",
        "投产比", "ROI", "GMV", "LTV", "A/B 测试", "数字货架", "retailer media",
    ],
    "T2": [
        "内容产出", "脚本分镜", "活动执行", "竞品调研", "数据复盘", "达人对接",
        "卖点提炼", "活动报名", "内容排期", "结案报告", "转化率", "完播率",
    ],
}

# 第 2 步 ATS 能力模型必须是四字且归入硬实力/软实力；AI 不单列
HARD_SKILLS = ["内容生产", "流量增长", "用户运营", "交易转化", "业务运营", "数据分析"]
SOFT_SKILLS = ["问题识别", "异常处理", "项目管理", "协同推动", "交付稳定", "快速学习"]
AI_STANDALONE_LABELS = ["AI工作流", "AI 工作流", "AI提效", "AI 提效", "【AI"]

# 正文固定四块（2026-12-27 用户明确）
SECTIONS = ["实习经历", "校园经历", "职业技能", "个人评价"]

FORBIDDEN = [
    "三段是同一件事",
    "从执行权到建议权到决策权",
    "能力概述（卖货增长线怎么成长）",
    "人设定位：",
    "三级跳",
    "成长型",
    "18 家面馆", "十八家面馆", "会员券包", "核销 1,800",
    "P&amp;L",
    "中等规格", "取中等",  # T 度已取代模糊的"中等"说法
    "产品与业务运营",  # 非四字，须用表 6 的四字形式
    "判断→动作→数据结果",  # 经历段不套公式
]


def read_docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    # 直接拼接 <w:t> 文本节点，不做额外反转义，便于发现 P&amp;L 之类二次转义
    return "".join(re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", xml, re.S))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", help="待校验 docx 路径")
    ap.add_argument("--tier", choices=["T0", "T1", "T2", "all"], default="T1",
                    help="按哪一层梯队校验主体词（默认 T1=对标简历）")
    ap.add_argument("--must", default="", help="第 2 步机筛「必须」关键词，逗号分隔")
    ap.add_argument("--category-map", default="",
                    help="第 2 步一手 JD 版表 6 导出的 JSON：{四字真言: 所属大类}，逐条比对")
    ap.add_argument("--target-ats", default="",
                    help='中实习目标岗位 ATS JSON：{"hard": [...], "soft": [...]}；'
                         '三段实习经历合起来须覆盖其中全部大类（第二层命中）')
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = ap.parse_args()

    text = read_docx_text(args.docx)
    tiers = ["T0", "T1", "T2"] if args.tier == "all" else [args.tier]
    # T0 是"最高位标尺/差距清单"，只作提示不 blocking；T1/T2 为主体词库，缺失则未通过
    missing_by_tier = {t: [k for k in T_TERMS[t] if k not in text] for t in tiers}
    blocking_missing = [k for t in tiers if t != "T0" for k in missing_by_tier[t]]
    found_forbidden = [k for k in FORBIDDEN if k in text]
    ai_label_hits = [k for k in AI_STANDALONE_LABELS if k in text]
    # 能力模型只能是四字真言：硬实力【四字】〔硬实力｜所属大类｜T档〕，软实力【四字】〔软实力｜所属大类〕
    entries = list(re.finditer(
        r"([①②③④⑤⑥⑦⑧⑨⑩])(【([^】]+)】)\s*(〔([^〕]+)〕)?", text))
    unlabeled = [m.group(2) for m in entries if not m.group(4)]
    not_four = [m.group(2) for m in entries if len(m.group(3)) != 4]
    category_counts = {"硬实力": 0, "软实力": 0}
    tier_counts = {t: 0 for t in ["T0", "T1", "T2", "T3"]}
    missing_category = []
    invalid_category = []
    hard_missing_tier = []
    soft_with_tier = []
    entry_pairs = []  # (四字真言, 所属大类)
    # 第二层只统计「实习经历」段内的三段经历（软硬大类覆盖）
    i_start = text.find("实习经历")
    i_end = text.find("校园经历", i_start + 1) if i_start >= 0 else -1
    intern_text = text[i_start:i_end] if i_start >= 0 and i_end > i_start else text
    intern_hard = set()
    intern_soft = set()
    for m in entries:
        body = m.group(5)
        if not body:
            continue
        parts = [p.strip() for p in body.split("｜")]
        cat = parts[0]
        if cat in ("硬实力", "软实力") and len(parts) >= 2 and parts[1]:
            entry_pairs.append((m.group(3), parts[1]))
            if m.start() >= i_start and (i_end < 0 or m.end() <= i_end):
                (intern_hard if cat == "硬实力" else intern_soft).add(parts[1])
        if cat == "硬实力":
            category_counts["硬实力"] += 1
            if len(parts) < 2 or not parts[1]:
                missing_category.append(m.group(2))
            elif parts[1] not in HARD_SKILLS:
                invalid_category.append(m.group(2) + "→" + parts[1])
            if len(parts) < 3 or not re.fullmatch(r"T[0-3]", parts[2]):
                hard_missing_tier.append(m.group(2))
            else:
                tier_counts[parts[2]] += 1
        elif cat == "软实力":
            category_counts["软实力"] += 1
            if len(parts) < 2 or not parts[1]:
                missing_category.append(m.group(2))
            elif parts[1] not in SOFT_SKILLS:
                invalid_category.append(m.group(2) + "→" + parts[1])
            if len(parts) > 2:
                soft_with_tier.append(m.group(2))
        else:
            invalid_category.append(m.group(2) + "→" + cat)

    # 与第 2 步一手 JD 版表 6 导出的「四字→大类」映射逐条比对（防按词面猜类）
    category_map = {}
    if args.category_map:
        with open(args.category_map, encoding="utf-8") as f:
            category_map = json.load(f)
    category_mismatch = [
        f"{lab}：标「{cat}」，表6为「{category_map[lab]}」"
        for lab, cat in entry_pairs
        if lab in category_map and category_map[lab] != cat
    ]

    # 第二层：三段实习经历合起来对中实习目标岗位 ATS 的覆盖度
    target_ats = {}
    missing_target_hard = []
    missing_target_soft = []
    if args.target_ats:
        with open(args.target_ats, encoding="utf-8") as f:
            target_ats = json.load(f)
        missing_target_hard = [k for k in target_ats.get("hard", []) if k not in intern_hard]
        missing_target_soft = [k for k in target_ats.get("soft", []) if k not in intern_soft]

    missing_sections = [s for s in SECTIONS if s not in text]
    must_terms = [k.strip() for k in args.must.split(",") if k.strip()]
    missing_must = [k for k in must_terms if k not in text]
    must_hit = len(must_terms) - len(missing_must)
    match_ratio = round(must_hit / len(must_terms) * 100, 1) if must_terms else None
    # 自己的简历（--tier T2）不得出现 T0 授权词：对标 T0 必须降一档改写（SKILL.md 表 12）
    t0_leak = [k for k in T_TERMS["T0"] if k in text] if args.tier == "T2" else []
    # 自己的简历（--tier T2）硬实力不得标 T0；两份简历硬实力均须标 T 档、软实力不标
    t0_tagged = [m.group(2) for m in entries
                 if m.group(5) and "｜T0" in m.group(5)] if args.tier == "T2" else []
    ok = (not blocking_missing and not found_forbidden and not ai_label_hits
          and not unlabeled and not not_four and not invalid_category
          and not missing_category and not hard_missing_tier and not soft_with_tier
          and not t0_tagged and not category_mismatch
          and not missing_target_hard and not missing_target_soft
          and not missing_sections and not missing_must and not t0_leak)
    result = {
        "docx": args.docx,
        "tier": args.tier,
        "chars": len(text),
        "missing_by_tier": missing_by_tier,
        "t0_gap_hint": missing_by_tier.get("T0", []),
        "missing_main_terms": blocking_missing,
        "t0_leak_in_self_resume": t0_leak,
        "forbidden_hits": found_forbidden,
        "ai_standalone_label_hits": ai_label_hits,
        "entry_count": len(entries),
        "unlabeled_entries": unlabeled,
        "not_four_char_mantra": not_four,
        "abstract_model_labels": invalid_category,
        "missing_category": missing_category,
        "hard_missing_tier": hard_missing_tier,
        "soft_with_tier": soft_with_tier,
        "tier_counts_on_hard": tier_counts,
        "t0_tagged_in_self_resume": t0_tagged,
        "category_map_mismatch": category_mismatch,
        "target_ats_hard_covered": sorted(intern_hard),
        "target_ats_soft_covered": sorted(intern_soft),
        "missing_target_ats_hard": missing_target_hard,
        "missing_target_ats_soft": missing_target_soft,
        "category_counts": category_counts,
        "missing_sections": missing_sections,
        "must_hit": must_hit,
        "must_total": len(must_terms),
        "missing_must": missing_must,
        "match_ratio": match_ratio,
        "pass": ok,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("字数:", result["chars"], "| 校验梯队:", args.tier)
        for t in tiers:
            print(f"  {t} 缺失:", missing_by_tier[t] or "无")
        print("主体词缺失:", blocking_missing or "无")
        if args.tier == "T2":
            print("自己的简历 T0 授权词泄漏:", t0_leak or "无")
        print("禁用词命中:", found_forbidden or "无")
        print("AI 独立能力标签命中:", ai_label_hits or "无")
        print("四块结构缺失:", missing_sections or "无")
        print(f"经历条数: {len(entries)} | 未标软硬: {unlabeled or '无'} | 非四字真言: {not_four or '无'} | 非法/抽象大类: {invalid_category or '无'}")
        print("软硬大类计数:", category_counts, "| 缺所属大类:", missing_category or "无")
        if category_map:
            print(f"大类与表6映射不一致（对照 {len(category_map)} 词）:", category_mismatch or "无")
        if target_ats:
            print(f"第二层·目标岗位ATS（三段实习合起来）: 硬 {len(target_ats.get('hard', [])) - len(missing_target_hard)}/{len(target_ats.get('hard', []))}、"
                  f"软 {len(target_ats.get('soft', [])) - len(missing_target_soft)}/{len(target_ats.get('soft', []))} | "
                  f"缺硬: {missing_target_hard or '无'} | 缺软: {missing_target_soft or '无'}")
        print("硬实力 T 档分布:", tier_counts, "| 硬实力缺 T 档:", hard_missing_tier or "无",
              "| 软实力误标 T 档:", soft_with_tier or "无")
        if args.tier == "T2":
            print("自己的简历 T0 标注:", t0_tagged or "无")
        if must_terms:
            print(f"机筛必须词命中: {must_hit}/{len(must_terms)}（{match_ratio}/100）| 缺失:", missing_must or "无")
        print("结论:", "通过" if ok else "未通过")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
