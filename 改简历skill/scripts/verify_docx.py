#!/usr/bin/env python3
"""校验对标简历/自己的简历 docx：固定四块结构、机筛必须词命中率、
每条经历的〔硬实力／软实力｜四字能力〕标注齐全且大类不错配、
12 个四字能力全部有落点、无 AI 独立标签、无经历段公式与禁用词、
二次转义检查。

用法：
    python verify_docx.py <docx路径> [--tier T1] [--must "关键词1,关键词2"] [--json]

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
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = ap.parse_args()

    text = read_docx_text(args.docx)
    tiers = ["T0", "T1", "T2"] if args.tier == "all" else [args.tier]
    # T0 是"最高位标尺/差距清单"，只作提示不 blocking；T1/T2 为主体词库，缺失则未通过
    missing_by_tier = {t: [k for k in T_TERMS[t] if k not in text] for t in tiers}
    blocking_missing = [k for t in tiers if t != "T0" for k in missing_by_tier[t]]
    found_forbidden = [k for k in FORBIDDEN if k in text]
    ai_label_hits = [k for k in AI_STANDALONE_LABELS if k in text]
    # 每条经历必须逐条标注〔硬实力｜X〕或〔软实力｜X〕
    entries = list(re.finditer(r"([①②③④⑤⑥⑦⑧⑨⑩]【[^】]+】)\s*(〔(硬实力|软实力)｜([^〕]+)〕)?", text))
    unlabeled = [m.group(1) for m in entries if not m.group(2)]
    mismatched = []
    for m in entries:
        if m.group(4):
            cat, skill = m.group(3), m.group(4)
            if (cat == "硬实力" and skill not in HARD_SKILLS) or (cat == "软实力" and skill not in SOFT_SKILLS):
                mismatched.append(m.group(2))
    labeled = [(m.group(3), m.group(4)) for m in entries if m.group(2)]
    covered = {s for _, s in labeled}
    missing_model = [k for k in HARD_SKILLS + SOFT_SKILLS if k not in covered]
    hard_counts = {k: sum(1 for c, s in labeled if c == "硬实力" and s == k) for k in HARD_SKILLS}
    soft_counts = {k: sum(1 for c, s in labeled if c == "软实力" and s == k) for k in SOFT_SKILLS}

    missing_sections = [s for s in SECTIONS if s not in text]
    must_terms = [k.strip() for k in args.must.split(",") if k.strip()]
    missing_must = [k for k in must_terms if k not in text]
    must_hit = len(must_terms) - len(missing_must)
    match_ratio = round(must_hit / len(must_terms) * 100, 1) if must_terms else None
    ok = (not blocking_missing and not found_forbidden and not ai_label_hits
          and not unlabeled and not mismatched and not missing_model
          and not missing_sections and not missing_must)
    result = {
        "docx": args.docx,
        "tier": args.tier,
        "chars": len(text),
        "missing_by_tier": missing_by_tier,
        "t0_gap_hint": missing_by_tier.get("T0", []),
        "missing_main_terms": blocking_missing,
        "forbidden_hits": found_forbidden,
        "ai_standalone_label_hits": ai_label_hits,
        "entry_count": len(entries),
        "unlabeled_entries": unlabeled,
        "category_mismatches": mismatched,
        "missing_model_skills": missing_model,
        "hard_skill_label_counts": hard_counts,
        "soft_skill_label_counts": soft_counts,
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
        print("禁用词命中:", found_forbidden or "无")
        print("AI 独立能力标签命中:", ai_label_hits or "无")
        print("四块结构缺失:", missing_sections or "无")
        print(f"经历条数: {len(entries)} | 未标软硬实力: {unlabeled or '无'} | 大类错配: {mismatched or '无'}")
        print("12 个四字能力缺失落点:", missing_model or "无")
        print("硬实力标注计数:", hard_counts)
        print("软实力标注计数:", soft_counts)
        if must_terms:
            print(f"机筛必须词命中: {must_hit}/{len(must_terms)}（{match_ratio}/100）| 缺失:", missing_must or "无")
        print("结论:", "通过" if ok else "未通过")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
