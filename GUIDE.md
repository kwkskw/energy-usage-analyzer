# 项目周指引（Day 21–25）· energy-usage-analyzer

> 前置要求：`python check.py` 已通过 Day 1–20（至少通过了 Day 13–16、20）。
> 你将实现 7 个函数，让 `analyze.py` 从“骨架”变成能生成报告的完整小项目。
> **所有代码由你自己写进 `energy-usage-analyzer/analyze.py`。** 参考答案在 `solutions/project/analyze_ref.py`，只用于对答案。

## 0. 先认识项目

```powershell
cd "D:\本地deep seek\python-winter-camp"
python check_project.py 1     # 现在会看到 load_rows 还没有实现
```

项目读取真实数据：**Steel Industry Energy Consumption**（UCI，CC BY 4.0）。数据是韩国大宇钢铁厂 2018 年每 15 分钟的用电记录，共 35,040 行、11 列。字段说明见 `data/DATA_SOURCE.md`。

先自己用编辑器打开 `data/Steel_industry_data.csv` 看几行，或在 Python 里：

```python
import csv
with open("energy-usage-analyzer/data/Steel_industry_data.csv", "r",
          encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    print(reader.fieldnames)
    for i, row in zip(range(3), reader):
        print(row)
```

**三个必须注意的数据细节**：

1. 文件带 BOM：`open(..., encoding="utf-8-sig")`。如果只写 `utf-8`，`record["date"]` 会 `KeyError`。
2. 日期是 `DD/MM/YYYY HH:MM`，不是月/日/年；解析格式 `"%d/%m/%Y %H:%M"`。
3. 文件的行**不是完全按时间排序**的（1 月 1 日 00:00 在第 96 行，12 月 31 日 00:00 在最后一行）。求起止时间用 `min`/`max`，不要用 `rows[0]`/`rows[-1]`。

`analyze.py` 里已经写好了 `main()`（读参数、调用你的函数、写报告）。你只需要完成标着 TODO 的函数。

每天完成后运行 `python check_project.py <步数>`。检查脚本只读取你的函数返回值，**不会改你的代码**；第 4 步会用你的程序生成 `report/report.md`。

---

## Day 21 · 读数据：`load_rows(path)`

**任务**：用 `csv.DictReader` 读取 CSV，返回记录列表。每条记录是恰好包含以下 6 个键的字典：

```python
{
    "time": datetime(2018, 1, 1, 0, 15),   # 由 "01/01/2018 00:15" 解析
    "usage": 3.17,                          # float(record["Usage_kWh"])
    "co2": 0.0,                             # float(record["CO2(tCO2)"])
    "load_type": "Light_Load",              # record["Load_Type"]
    "week_status": "Weekday",               # record["WeekStatus"]
    "day_of_week": "Monday",                # record["Day_of_week"]
}
```

**步骤**：
1. 建一个空列表 `rows = []`。
2. `with open(path, "r", encoding="utf-8-sig", newline="") as file:`。
3. 对 `csv.DictReader(file)` 每个 `record`，用 `rows.append({...})` 加入规范化后的字典；日期用 `datetime.strptime(record["date"], "%d/%m/%Y %H:%M")`。
4. 返回 `rows`。

**验收**：`python check_project.py 1`。会检查：长度 35040；第一条和最后一条的字段值；键恰好是 6 个。

**卡点提示**：若出现 `KeyError: 'date'`，检查 BOM（`utf-8-sig`）；若 `ValueError: unconverted data remains`，检查日期格式；若 `KeyError: 'CO2(tCO2)'`，注意括号和小写 `t` 的写法。

---

## Day 22 · 概览与月度：`summarize(rows)`、`monthly_totals(rows)`

### `summarize(rows)`

返回恰好 8 个键的字典：

```python
{
    "rows": 35040,
    "start": "2018-01-01 00:00",
    "end": "2018-12-31 23:45",
    "total_usage": 959636.71,
    "total_co2": 403.81,
    "avg_usage": 27.39,
    "peak_usage": 157.18,
    "peak_time": "2018-11-22 09:45",
}
```

**步骤**：
1. `total_usage = sum(row["usage"] for row in rows)`（或写循环）；`total_co2` 同理。
2. `start = min(row["time"] for row in rows)`，`end = max(...)`；格式化用 `.strftime("%Y-%m-%d %H:%M")`。
3. `peak = max(rows, key=lambda row: row["usage"])`，得到峰值记录；`peak["usage"]`、`peak["time"]`。
4. 返回字典：总量/均值用 `round(..., 2)`；`avg_usage = round(total_usage / len(rows), 2)`。注意平均值的计算顺序：先算未 round 的总和再除，最后 round。

### `monthly_totals(rows)`

返回 `{月份整数: 当月总用电量}`，值 `round(..., 2)`，覆盖 1–12 月。用循环 + `totals.get(month, 0.0)` 累加：

```python
totals = {}
for row in rows:
    month = row["time"].month
    totals[month] = totals.get(month, 0.0) + row["usage"]
return {month: round(totals[month], 2) for month in sorted(totals)}
```

**验收**：`python check_project.py 2`。预期 1 月 `126238.29`、2 月 `91497.34`、……、9 月 `57883.07`、……、12 月 `59436.78`。

---

## Day 23 · 分组分析：`load_type_stats`、`weekday_vs_weekend`、`top_days`

### `load_type_stats(rows)`

返回：

```python
{
    "Light_Load":   {"count": 18072, "total_usage": 155892.81, "avg_usage": 8.63},
    "Medium_Load":  {"count": 9696,  "total_usage": 372766.54, "avg_usage": 38.45},
    "Maximum_Load": {"count": 7272,  "total_usage": 430977.36, "avg_usage": 59.27},
}
```

做法：两个字典 `totals`、`counts`；每行按 `row["load_type"]` 累加 `usage`、计数；最后遍历 `totals` 构造嵌套字典并 `round(..., 2)`。

### `weekday_vs_weekend(rows)`

按 `row["week_status"]` 分组求平均，返回 `{"Weekday": 33.62, "Weekend": 11.73}`。仍用“总和字典 + 计数字典”，最后相除 `round(..., 2)`。

### `top_days(rows, n=5)`

按自然日汇总：

```python
daily = {}
for row in rows:
    day = row["time"].strftime("%Y-%m-%d")
    daily[day] = daily.get(day, 0.0) + row["usage"]
ranked = sorted(daily.items(), key=lambda pair: pair[1], reverse=True)[:n]
return [(day, round(total, 2)) for day, total in ranked]
```

记得先处理 `n <= 0` 返回 `[]`。预期前 5：

| 日期 | 当日总用电量 (kWh) |
|---|---:|
| 2018-01-18 | 7353.84 |
| 2018-01-19 | 7175.10 |
| 2018-01-26 | 7069.29 |
| 2018-02-22 | 6161.20 |
| 2018-01-31 | 6141.44 |

**验收**：`python check_project.py 3`。

---

## Day 24 · 写报告：`build_report(rows)` 并生成 `report/report.md`

这是你的“展示层”。函数返回一个 Markdown 字符串，必须包含以下 **7 个二级标题，顺序一致**：

```
## 数据概览
## 月度用电趋势
## 负荷类型分析
## 工作日与周末
## 用电最高的 5 天
## 结论与建议
## 数据来源与局限
```

正文必须包含的关键数字（用 `f"{value:.2f}"`，不加千分位逗号）：

- 概览：`35040`、`2018-01-01 00:00`、`2018-12-31 23:45`、`959636.71`、`403.81`、`27.39`、`157.18`、`2018-11-22 09:45`
- 月度：12 个月各自的用电量（例如 `126238.29`），并写出最高月份（1 月）与最低月份（9 月）
- 负荷类型：三种类型的 `count`、`total_usage`、`avg_usage`（例如 `8.63`、`38.45`、`59.27`；`16.2%`、`38.8%`、`44.9%` 可自行计算）
- 工作日/周末：`33.62`、`11.73`
- 最高 5 天：5 个日期与电量（如 `2018-01-18`、`7353.84`）
- 数据来源与局限：提到 UCI、DOI `10.24432/C52G8C`，写至少两条局限

### 建议写法

```python
def build_report(rows):
    info = summarize(rows)
    monthly = monthly_totals(rows)
    stats = load_type_stats(rows)
    week = weekday_vs_weekend(rows)
    top = top_days(rows, 5)

    lines = []
    lines.append("# 钢铁工厂用电数据分析报告")
    lines.append("")
    lines.append("## 数据概览")
    lines.append("")
    lines.append(f"- 总用电量：{info['total_usage']:.2f} kWh")
    # ……继续用一个列表逐段 append……
    return "\n".join(lines)
```

Markdown 表格可以这样写：

```python
lines.append("| 月份 | 总用电量 (kWh) |")
lines.append("|---:|---:|")
for month in sorted(monthly):
    lines.append(f"| {month:02d} 月 | {monthly[month]:.2f} |")
```

**结论与建议**要写你自己的发现，2–4 条，每条尽量是“数字 + 解释”。可以参考这些问题：

- 最高月份是最低月份的多少倍？说明什么？
- `Maximum_Load` 只有约两成记录，却占了多少用电量？这对节能管理意味着什么？
- 工作日和周末的平均用电差多少？可能和什么有关？要证明需要什么数据？
- 最高 5 天的日期集中在哪些月份？可能和季节、生产计划有什么关系？
- 可以给出 1–2 条建议，但要注明“基于这份数据只能提出假设，还需要什么数据验证”。

**运行程序生成报告**：

```powershell
python energy-usage-analyzer/analyze.py
```

或者：

```powershell
cd energy-usage-analyzer
python analyze.py
```

**验收**：`python check_project.py 4`（它会检查报告内容并再次运行程序确认可用）。如果检查失败，按提示修改 `build_report`。

---

## Day 25 · 复盘与整体验收

1. 运行 `python check_project.py`，确认第 1–4 步全部通过。
2. 打开 `energy-usage-analyzer/report/report.md`，对照下面的“数字速查表”检查你的报告是否有错字/错数。
3. 自己从 README 的“快速开始”复制命令，在一个新的 PowerShell 窗口里跑通（验证不依赖隐藏步骤）。
4. 做一次“删掉重写”挑战：把 `analyze.py` 复制成 `practice_rewrite.py`，不看答案重写 `summarize` 和 `monthly_totals`，再运行对比结果。写不出来就翻回 Day 22。
5. 把 `analyze.py` 通读一遍，在每个函数上方写一句你自己的话（不是堆注释），为 Day 29 的讲解做准备。
6. 到 `progress.md` 的 Day 21–25 打勾，写第 5 周复盘。

### 数字速查表（核对用）

| 指标 | 数值 |
|---|---:|
| 记录数 | 35040 |
| 起止时间 | 2018-01-01 00:00 至 2018-12-31 23:45 |
| 总用电量 | 959636.71 kWh |
| 总 CO2（按数据列） | 403.81 tCO2 |
| 平均每 15 分钟用电量 | 27.39 kWh |
| 最大单条用电量 / 时间 | 157.18 kWh / 2018-11-22 09:45 |
| 最高月份 / 最低月份 | 1 月 126238.29 / 9 月 57883.07 |
| Light_Load | 18072 条，总量 155892.81，均值 8.63 |
| Medium_Load | 9696 条，总量 372766.54，均值 38.45 |
| Maximum_Load | 7272 条，总量 430977.36，均值 59.27 |
| Weekday / Weekend 平均值 | 33.62 / 11.73 |
| 最高 5 天 | 2018-01-18、2018-01-19、2018-01-26、2018-02-22、2018-01-31 |

### 如果卡住了

- 先看 `python check_project.py <步数>` 的提示——它会告诉你期望什么、实际得到了什么。
- 回看 `practice/solutions/day14.py`、`day16.py`、`day20.py` 的写法（只参考自己卡住的部分）。
- 对照 `solutions/project/analyze_ref.py` 的函数实现，但请**看完合上后自己敲**；`build_report` 的完整参考也在里面。
- 还是不通，把报错按 README 第六节的格式发来。

### 可选加分项（不是通过检查的必要条件）

- 用 `matplotlib` 画月度柱状图或负荷类型饼图，保存到 `report/` 并在 README 里引用。
- 增加 `tests/`：用 `unittest` 为 `summarize`、`monthly_totals` 各写一个测试。
- 增加一个 `--top-n` 参数控制 Top 天数，并同步修改 `main()` 与报告。
- 写一篇 300 字以内的项目复盘（问题—探索—结果—局限）。
