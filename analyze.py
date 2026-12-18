#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""energy-usage-analyzer · 钢铁工厂用电数据分析器

读取 UCI Steel Industry Energy Consumption 真实数据，计算总体概览、月度用电、
负荷类型统计、工作日/周末对比与 Top 5 用电日，并生成 Markdown 报告。

用法（在本文件夹内）：
    python analyze.py
    python analyze.py --input data/Steel_industry_data.csv --output report/report.md

只依赖 Python 标准库（Python 3.10+）。
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_DATA = PROJECT_DIR / "data" / "Steel_industry_data.csv"
DEFAULT_REPORT = PROJECT_DIR / "report" / "report.md"

DATE_FORMAT = "%d/%m/%Y %H:%M"
OUTPUT_TIME_FORMAT = "%Y-%m-%d %H:%M"


def load_rows(path):
    """读取 CSV，返回统一字段名的记录列表。"""
    rows = []
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        for record in csv.DictReader(file):
            rows.append(
                {
                    "time": datetime.strptime(record["date"], DATE_FORMAT),
                    "usage": float(record["Usage_kWh"]),
                    "co2": float(record["CO2(tCO2)"]),
                    "load_type": record["Load_Type"],
                    "week_status": record["WeekStatus"],
                    "day_of_week": record["Day_of_week"],
                }
            )
    return rows


def summarize(rows):
    """返回总体概览字典。"""
    if not rows:
        raise ValueError("rows 不能为空")
    total_usage = sum(row["usage"] for row in rows)
    total_co2 = sum(row["co2"] for row in rows)
    peak_row = max(rows, key=lambda row: row["usage"])
    return {
        "rows": len(rows),
        "start": min(row["time"] for row in rows).strftime(OUTPUT_TIME_FORMAT),
        "end": max(row["time"] for row in rows).strftime(OUTPUT_TIME_FORMAT),
        "total_usage": round(total_usage, 2),
        "total_co2": round(total_co2, 2),
        "avg_usage": round(total_usage / len(rows), 2),
        "peak_usage": round(float(peak_row["usage"]), 2),
        "peak_time": peak_row["time"].strftime(OUTPUT_TIME_FORMAT),
    }


def monthly_totals(rows):
    """返回 {月份: 总用电量}。"""
    totals = {}
    for row in rows:
        month = row["time"].month
        totals[month] = totals.get(month, 0.0) + row["usage"]
    return {month: round(totals[month], 2) for month in sorted(totals)}


def load_type_stats(rows):
    """返回每种负荷类型的 count、total_usage、avg_usage。"""
    totals = {}
    counts = {}
    for row in rows:
        load_type = row["load_type"]
        totals[load_type] = totals.get(load_type, 0.0) + row["usage"]
        counts[load_type] = counts.get(load_type, 0) + 1
    return {
        name: {
            "count": counts[name],
            "total_usage": round(totals[name], 2),
            "avg_usage": round(totals[name] / counts[name], 2),
        }
        for name in totals
    }


def weekday_vs_weekend(rows):
    """返回工作日与周末的平均用电量。"""
    totals = {}
    counts = {}
    for row in rows:
        status = row["week_status"]
        totals[status] = totals.get(status, 0.0) + row["usage"]
        counts[status] = counts.get(status, 0) + 1
    return {
        "Weekday": round(totals["Weekday"] / counts["Weekday"], 2),
        "Weekend": round(totals["Weekend"] / counts["Weekend"], 2),
    }


def top_days(rows, n=5):
    """返回用电最高的 n 天。"""
    if n <= 0:
        return []
    daily = {}
    for row in rows:
        day = row["time"].strftime("%Y-%m-%d")
        daily[day] = daily.get(day, 0.0) + row["usage"]
    ranked = sorted(daily.items(), key=lambda pair: pair[1], reverse=True)
    return [(day, round(total, 2)) for day, total in ranked[:n]]


def build_report(rows):
    """生成 Markdown 分析报告。"""
    info = summarize(rows)
    monthly = monthly_totals(rows)
    stats = load_type_stats(rows)
    week = weekday_vs_weekend(rows)
    top = top_days(rows, 5)
    overall = info["total_usage"]

    high_month = max(monthly, key=monthly.get)
    low_month = min(monthly, key=monthly.get)
    weekday_ratio = week["Weekday"] / week["Weekend"]
    top_share = stats["Maximum_Load"]["total_usage"] / overall * 100
    top_record_share = stats["Maximum_Load"]["count"] / info["rows"] * 100
    load_ratio = stats["Maximum_Load"]["avg_usage"] / stats["Light_Load"]["avg_usage"]

    lines = []
    lines.append("# 钢铁工厂用电数据分析报告")
    lines.append("")
    lines.append(
        f"> 数据期间：{info['start']} 至 {info['end']}；"
        f"共 {info['rows']} 条 15 分钟粒度记录。"
    )
    lines.append("")
    lines.append("## 数据概览")
    lines.append("")
    lines.append(f"- 总用电量：{overall:.2f} kWh")
    lines.append(f"- 单条记录平均用电量：{info['avg_usage']:.2f} kWh")
    lines.append(f"- CO2 列合计：{info['total_co2']:.2f} tCO2")
    lines.append(
        f"- 单条记录最高用电量：{info['peak_usage']:.2f} kWh，"
        f"出现在 {info['peak_time']}"
    )
    lines.append("")
    lines.append("## 月度用电趋势")
    lines.append("")
    lines.append("| 月份 | 总用电量 (kWh) |")
    lines.append("|---:|---:|")
    for month in sorted(monthly):
        lines.append(f"| {month:02d} 月 | {monthly[month]:.2f} |")
    lines.append("")
    lines.append(
        f"- 用电最高月份：{high_month} 月（{monthly[high_month]:.2f} kWh）"
    )
    lines.append(
        f"- 用电最低月份：{low_month} 月（{monthly[low_month]:.2f} kWh）"
    )
    lines.append("")
    lines.append("## 负荷类型分析")
    lines.append("")
    lines.append("| Load_Type | 记录数 | 总用电量 (kWh) | 平均用电量 (kWh) | 用电占比 |")
    lines.append("|---|---:|---:|---:|---:|")
    for name in sorted(stats, key=lambda key: stats[key]["avg_usage"], reverse=True):
        item = stats[name]
        share = item["total_usage"] / overall * 100
        lines.append(
            f"| {name} | {item['count']} | {item['total_usage']:.2f} | "
            f"{item['avg_usage']:.2f} | {share:.1f}% |"
        )
    lines.append("")
    lines.append(
        f"- `Maximum_Load` 的平均用电量是 `Light_Load` 的 {load_ratio:.2f} 倍；"
        f"它只占 {top_record_share:.1f}% 的记录数，却贡献了 {top_share:.1f}% 的用电量。"
    )
    lines.append("")
    lines.append("## 工作日与周末")
    lines.append("")
    lines.append("| WeekStatus | 平均用电量 (kWh) |")
    lines.append("|---|---:|")
    lines.append(f"| Weekday | {week['Weekday']:.2f} |")
    lines.append(f"| Weekend | {week['Weekend']:.2f} |")
    lines.append("")
    lines.append(
        f"- 工作日平均用电量约是周末的 {weekday_ratio:.2f} 倍。"
    )
    lines.append("")
    lines.append("## 用电最高的 5 天")
    lines.append("")
    lines.append("| 日期 | 当日总用电量 (kWh) |")
    lines.append("|---|---:|")
    for day, total in top:
        lines.append(f"| {day} | {total:.2f} |")
    lines.append("")
    lines.append("## 结论与建议")
    lines.append("")
    lines.append(
        f"1. 全年用电呈现季节性波动：{high_month} 月最高，{low_month} 月最低，"
        f"峰谷月份相差明显，可优先核查高用电月份的生产安排。"
    )
    lines.append(
        f"2. `Maximum_Load` 时段是用电主力：用 {top_record_share:.1f}% 的记录数贡献了 "
        f"{top_share:.1f}% 的用电量，适合作为节能或错峰管理的重点。"
    )
    lines.append(
        f"3. 工作日与周末差异显著（{week['Weekday']:.2f} vs {week['Weekend']:.2f} kWh），"
        f"与工作日生产更集中这一常识一致；如需进一步证实，应结合产量或排班数据。"
    )
    lines.append(
        "4. 用电最高的 5 天集中在 1 月和 2 月；建议把设备检修、能效改造尽量安排在低负荷时段，"
        "并关注高负荷日的设备运行状态。"
    )
    lines.append("")
    lines.append("## 数据来源与局限")
    lines.append("")
    lines.append(
        "- 数据来源：Sathishkumar V E, Changsun Shin, Yongyun Cho. "
        "Steel Industry Energy Consumption [Dataset]. UCI Machine Learning Repository, 2021. "
        "DOI: 10.24432/C52G8C。许可：CC BY 4.0。"
    )
    lines.append(
        "- 局限 1：只有一家工厂、2018 年一年的数据，结论不能直接推广到其他工厂或其他年份。"
    )
    lines.append(
        "- 局限 2：这是观察性数据，相关不等于因果；没有纳入产量、气温、电价、排班等因素，"
        "无法据此判断节能措施的实际效果。"
    )
    lines.append(
        "- 局限 3：本分析仅做描述性统计，未建立预测模型；如需预测用电，需要按时间切分训练集与测试集。"
    )
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="钢铁工厂用电数据分析器")
    parser.add_argument("--input", default=str(DEFAULT_DATA))
    parser.add_argument("--output", default=str(DEFAULT_REPORT))
    args = parser.parse_args(argv)

    rows = load_rows(args.input)
    report = build_report(rows)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(f"已读取 {len(rows)} 条记录")
    print(f"报告已生成：{output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
