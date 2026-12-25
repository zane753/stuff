#!/usr/bin/env python3
"""校验对标样本/可投简历 docx：按 T 梯队分层检查 ATS 词命中、禁用词清除、
七类硬实力标签计数、二次转义检查。

用法：
    python verify_docx.py <docx路径> [--tier T1] [--json]

--tier 取值：
    T0   只报 T0 顶配词（最高位标尺/差距清单用，不要求全命中，仅作提示）
    T1   对标样本主体（默认）
    T2   可投简历主体
    all  三层合并检查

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

HARD_SKILLS = ["内容生产", "交易转化", "用户运营", "产品与业务运营", "数据分析", "流量增长", "AI工作流"]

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
                    help="按哪一层梯队校验主体词（默认 T1=对标样本）")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = ap.parse_args()

    text = read_docx_text(args.docx)
    tiers = ["T0", "T1", "T2"] if args.tier == "all" else [args.tier]
    # T0 是"最高位标尺/差距清单"，只作提示不 blocking；T1/T2 为主体词库，缺失则未通过
    missing_by_tier = {t: [k for k in T_TERMS[t] if k not in text] for t in tiers}
    blocking_missing = [k for t in tiers if t != "T0" for k in missing_by_tier[t]]
    found_forbidden = [k for k in FORBIDDEN if k in text]
    skill_counts = {k: text.count(k) for k in HARD_SKILLS}
    result = {
        "docx": args.docx,
        "tier": args.tier,
        "chars": len(text),
        "missing_by_tier": missing_by_tier,
        "t0_gap_hint": missing_by_tier.get("T0", []),
        "missing_main_terms": blocking_missing,
        "forbidden_hits": found_forbidden,
        "hard_skill_counts": skill_counts,
        "pass": not blocking_missing and not found_forbidden,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("字数:", result["chars"], "| 校验梯队:", args.tier)
        for t in tiers:
            print(f"  {t} 缺失:", missing_by_tier[t] or "无")
        print("主体词缺失:", blocking_missing or "无")
        print("禁用词命中:", found_forbidden or "无")
        print("七类硬实力计数:", skill_counts)
        print("结论:", "通过" if result["pass"] else "未通过")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
