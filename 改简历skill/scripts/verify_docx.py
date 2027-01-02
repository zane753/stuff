#!/usr/bin/env python3
"""校验对标简历/自己的简历 docx：固定四块结构、机筛必须词命中率、
每条经历的能力模型为纯四字真言（硬实力为主条：〔硬实力｜所属大类｜T档〕，
软实力并入硬实力：〔硬实力｜所属大类｜T档＋软实力｜所属大类〕，
不得单列软实力条、每条最多 1 个软实力、软实力总量少于硬实力条数）、
无抽象能力名冒充能力模型、无 AI 独立标签、无经历段公式与禁用词、
二次转义检查、经历正文顿号检查（v1.13.0，--strict-style 下阻塞）；可选用 --category-map 把第 2 步一手 JD 版表 6 导出的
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
    "判断→动作→数据结果",  # 旧公式已作废，现行文档三连击＝用户 S+T/A/R 原公式见口径 25
    # v1.49.0 口径 26：商品称呼用国内通用叫法、自证授权插叙不入正文
    "潜力品", "验证品", "过度的品", "各品×",
    "自主分配已批预算",
        "潜力款", "过度的款",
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
    ap.add_argument("--strict-style", action="store_true",
                    help="把经历正文顿号等文风检查计入阻塞（v1.13.0：正文禁顿号）")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = ap.parse_args()

    text = read_docx_text(args.docx)
    tiers = ["T0", "T1", "T2"] if args.tier == "all" else [args.tier]
    # T0 是"最高位标尺/差距清单"，只作提示不 blocking；T1/T2 为主体词库，缺失则未通过
    # --tier all＝不分层校验（词库尚未按业务线拆分，跨线复用旧词库会误报），只作提示
    missing_by_tier = {t: [k for k in T_TERMS[t] if k not in text] for t in tiers}
    blocking_missing = [] if args.tier == "all" else [k for t in tiers if t != "T0" for k in missing_by_tier[t]]
    found_forbidden = [k for k in FORBIDDEN if k in text]
    ai_label_hits = [k for k in AI_STANDALONE_LABELS if k in text]
    # 能力模型只能是四字真言：硬实力为主条【四字】〔硬实力｜所属大类｜T档〕，
    # 软实力并入硬实力条【四字】〔硬实力｜所属大类｜T档＋软实力｜所属大类〕；
    # 不单列软实力条、每条最多 1 个软实力、软实力总量少于硬实力条数
    entries = list(re.finditer(
        r"([①②③④⑤⑥⑦⑧⑨⑩])(【([^】]+)】)\s*(〔([^〕]+)〕)?([^①②③④⑤⑥⑦⑧⑨⑩]*)", text))
    unlabeled = [m.group(2) for m in entries if not m.group(4)]
    not_four = [m.group(2) for m in entries if len(m.group(3)) != 4]
    category_counts = {"硬实力": 0, "软实力": 0}
    tier_counts = {t: 0 for t in ["T0", "T1", "T2", "T3"]}
    missing_category = []
    invalid_category = []
    hard_missing_tier = []
    soft_with_tier = []
    standalone_soft = []
    soft_per_entry_over = []
    soft_missing_category = []
    entry_pairs = []  # (四字真言, 硬实力大类)
    attached_soft = []  # (四字真言, 软实力大类)
    hard_entries = []  # (序号+真言, 硬实力大类, T档)
    # 第二层只统计「实习经历」段内的三段经历（软硬大类覆盖）
    i_start = text.find("实习经历")
    i_end = text.find("校园经历", i_start + 1) if i_start >= 0 else -1
    intern_hard = set()
    intern_soft = set()
    for m in entries:
        body = m.group(5)
        if not body:
            continue
        in_intern = m.start() >= i_start and (i_end < 0 or m.start() < i_end)
        segs = [seg.strip() for seg in body.split("＋") if seg.strip()]
        hard_part = None
        soft_parts = []
        for seg in segs:
            parts = [sp.strip() for sp in seg.split("｜")]
            if parts[0] == "硬实力":
                if hard_part is not None:
                    invalid_category.append(m.group(2) + "→硬实力重复")
                hard_part = parts
            elif parts[0] == "软实力":
                soft_parts.append(parts)
            else:
                invalid_category.append(m.group(2) + "→" + parts[0])
        if hard_part is None:
            standalone_soft.append(m.group(2))
            continue
        category_counts["硬实力"] += 1
        if len(hard_part) < 2 or not hard_part[1]:
            missing_category.append(m.group(2))
        elif hard_part[1] not in HARD_SKILLS:
            invalid_category.append(m.group(2) + "→" + hard_part[1])
        else:
            entry_pairs.append((m.group(3), hard_part[1]))
            if in_intern:
                intern_hard.add(hard_part[1])
        if len(hard_part) != 3 or not re.fullmatch(r"T[0-3]", hard_part[2]):
            hard_missing_tier.append(m.group(2))
        else:
            tier_counts[hard_part[2]] += 1
            hard_entries.append((m.group(2), hard_part[1], hard_part[2]))
        if len(soft_parts) > 1:
            soft_per_entry_over.append(m.group(2))
        for sp in soft_parts:
            category_counts["软实力"] += 1
            if len(sp) < 2 or not sp[1]:
                soft_missing_category.append(m.group(2))
            elif sp[1] not in SOFT_SKILLS:
                invalid_category.append(m.group(2) + "→" + sp[1])
            else:
                attached_soft.append((m.group(3), sp[1]))
                if in_intern:
                    intern_soft.add(sp[1])
            if len(sp) > 2:
                soft_with_tier.append(m.group(2))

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

    # 文风检查（v1.13.0→v1.52.0 修复：此前 group(5) 是〔〕标注内容、检查虚过，现改检查正文组）：
    # 经历条正文（「：」之后）禁顿号与「及」；标签行与证据行机筛关键词枚举不受限；扫描止于「职业技能」节
    def entry_body(m):
        tail = m.group(6) or ""
        cut = tail.find("职业技能")
        return tail[:cut] if cut >= 0 else tail
    body_dunhao = []
    body_ji = []
    for m in entries:
        tail = entry_body(m)
        cidx = tail.find("：")
        if cidx >= 0:
            if "、" in tail[cidx + 1:]:
                body_dunhao.append(m.group(2))
            if "及" in tail[cidx + 1:]:
                body_ji.append(m.group(2))
    authority_hits = [k for k in ["统筹编排", "统筹规划", "统筹调度", "排定活动节奏", "统筹"] if k in text]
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
    t0_tagged = [lab for lab, _cat, tier in hard_entries if tier == "T0"] if args.tier == "T2" else []
    # 软实力为主条附着：总量须少于硬实力条数（硬实力为主、软实力不需要太多）
    soft_overloaded = len(attached_soft) > category_counts["硬实力"]
    ok = (not blocking_missing and not found_forbidden and not ai_label_hits
          and not unlabeled and not not_four and not invalid_category
          and not missing_category and not hard_missing_tier and not soft_with_tier
          and not standalone_soft and not soft_per_entry_over and not soft_missing_category
          and not soft_overloaded
          and not t0_tagged and not category_mismatch
          and not missing_target_hard and not missing_target_soft
          and not missing_sections and not missing_must and not t0_leak
          and (not body_dunhao or not args.strict_style))
    result = {
        "docx": args.docx,
        "tier": args.tier,
        "chars": len(text),
        "missing_by_tier": missing_by_tier,
        "t0_gap_hint": missing_by_tier.get("T0", []),
        "missing_main_terms": blocking_missing,
        "t0_leak_in_self_resume": t0_leak,
        "forbidden_hits": found_forbidden,
        "body_ji_hits": body_ji,
        "authority_word_hits": authority_hits,
        "ai_standalone_label_hits": ai_label_hits,
        "entry_count": len(entries),
        "unlabeled_entries": unlabeled,
        "not_four_char_mantra": not_four,
        "abstract_model_labels": invalid_category,
        "missing_category": missing_category,
        "hard_missing_tier": hard_missing_tier,
        "soft_with_tier": soft_with_tier,
        "standalone_soft_entries": standalone_soft,
        "soft_multiple_per_entry": soft_per_entry_over,
        "soft_missing_category": soft_missing_category,
        "soft_attached_count": len(attached_soft),
        "soft_overloaded": soft_overloaded,
        "soft_attached": [f"{lab}＋{cat}" for lab, cat in attached_soft],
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
        "body_dunhao": body_dunhao,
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
        print("正文「及」残留（口径27，暂提示）:", body_ji or "无")
        print("执行层高授权词残留（口径27，暂提示）:", authority_hits or "无")
        print("AI 独立能力标签命中:", ai_label_hits or "无")
        print("四块结构缺失:", missing_sections or "无")
        print(f"经历条数: {len(entries)} | 未标软硬: {unlabeled or '无'} | 非四字真言: {not_four or '无'} | 非法/抽象大类: {invalid_category or '无'}")
        print("软硬大类计数:", category_counts, "| 缺硬实力大类:", missing_category or "无")
        print("软实力附着:", f"硬实力条 {category_counts['硬实力']} 条、附软实力 {len(attached_soft)} 处 | 独立软实力条: {standalone_soft or '无'} | 单条多软: {soft_per_entry_over or '无'} | 缺软类: {soft_missing_category or '无'} | 软实力总量超标: {'是' if soft_overloaded else '否'}")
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
        print("正文顿号命中（--strict-style 下阻塞）:", body_dunhao or "无")
        print("结论:", "通过" if ok else "未通过")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
