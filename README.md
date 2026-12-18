# energy-usage-analyzer · 用电有数

用 Python 标准库分析一家钢铁工厂 2018 年每 15 分钟的用电数据，自动生成一份 Markdown 数据分析报告。

> 这是我 Python 寒假训练营的结业项目。
> 当前状态：已完成——运行 `python analyze.py` 即可重新生成报告。

## 这个项目回答什么问题

1. 这家工厂 2018 年一共用了多少电？单条记录的最高用电出现在什么时候？
2. 每个月的用电趋势如何？哪个月最高、哪个月最低？
3. 三种负荷类型（Light / Medium / Maximum）的用电量和平均用电量差别有多大？
4. 工作日和周末的用电水平差多少？
5. 用电总量最高的 5 天是哪几天？

## 数据

- 来源：UCI Machine Learning Repository，**Steel Industry Energy Consumption**
- 作者：Sathishkumar V E, Changsun Shin, Yongyun Cho（2021）
- DOI：[10.24432/C52G8C](https://doi.org/10.24432/C52G8C)
- 许可：CC BY 4.0（使用时请保留署名，详见 [`data/DATA_SOURCE.md`](data/DATA_SOURCE.md)）
- 数据文件：[`data/Steel_industry_data.csv`](data/Steel_industry_data.csv)
- 规模：35,040 行 × 11 列；2018-01-01 00:00 至 2018-12-31 23:45，每 15 分钟一条
- 主要字段：`date`（`DD/MM/YYYY HH:MM`）、`Usage_kWh`、`CO2(tCO2)`、`Load_Type`、`WeekStatus`、`Day_of_week`

本仓库只使用了其中的日期、用电量、CO2、负荷类型、工作日/周末等列；数据文件未做修改。

## 功能

- 读取 UTF-8 with BOM 的 CSV，把文本字段转成 `datetime` 和 `float`
- 计算总体概览、月度用电、负荷类型分组统计、工作日/周末对比、Top 5 用电日
- 自动生成带表格和结论的 Markdown 报告 `report/report.md`
- 仅依赖 Python 标准库（Python 3.10+），无需安装第三方包

## 快速开始

```powershell
cd energy-usage-analyzer
python analyze.py
```

看到 `报告已生成：...report/report.md` 后，用 VS Code 或任意 Markdown 查看器打开它。

也可以指定输入和输出路径：

```powershell
python analyze.py --input data/Steel_industry_data.csv --output report/report.md
```

## 输出示例

运行 `python analyze.py` 会生成/更新 [report/report.md](report/report.md)。关键结果：

```text
记录数：35040（2018-01-01 00:00 至 2018-12-31 23:45）
总用电量：959636.71 kWh
CO2 列合计：403.81 tCO2
单条记录平均用电量：27.39 kWh
单条记录最高用电量：157.18 kWh，2018-11-22 09:45
最高/最低月份：1 月 126238.29 kWh / 9 月 57883.07 kWh
```

## 项目结构

```text
energy-usage-analyzer/
├── analyze.py              # 主程序：读数据 → 计算 → 生成报告
├── README.md               # 项目说明
├── GUIDE.md                # Day 21–25 实现指引
├── .gitattributes           # 保留 CSV 的原始字节，文本统一换行
├── requirements.txt        # 本项目只用标准库，无需安装依赖
├── data/
│   ├── Steel_industry_data.csv   # 原始数据（35,040 行）
│   └── DATA_SOURCE.md            # 数据来源、引用格式与许可
└── report/
    └── report.md           # 运行 analyze.py 后生成的分析报告
```

## 核心发现

- 全年总用电量为 **959,636.71 kWh**；1 月最高（126,238.29 kWh），9 月最低（57,883.07 kWh），季节差异明显。
- `Maximum_Load` 只占 **20.8%** 的记录数，却贡献了 **44.9%** 的用电量（平均每条 59.27 kWh，约为 `Light_Load` 8.63 kWh 的 6.87 倍）。
- 工作日平均用电量 **33.62 kWh**，约为周末（11.73 kWh）的 **2.87 倍**；这与工作日生产更集中相符，但仍需产量或排班数据验证。
- 用电最高的 5 天集中在 1 月和 2 月，最高的一天是 2018-01-18（7,353.84 kWh）。

## 用到的 Python 知识

- 文件读写与 `csv.DictReader`（包括处理 UTF-8 BOM）
- `datetime.strptime` / `strftime` 解析和格式化日期
- 字典计数与分组、`sorted(..., key=...)` 排序
- 函数拆分、默认参数、返回值
- `argparse` 命令行参数
- 仅使用 Python 标准库，无第三方依赖

## 局限

- 只有一家工厂、2018 年一年的数据，结论不能直接推广到其他工厂或年份。
- 观察性数据，相关不等于因果；没有纳入产量、气温、电价、排班等因素。
- 目前只做描述性统计，没有建立预测模型。

## 引用与许可

如果你在作业、报告或博客中使用了本项目的数据，请引用：

> V E, S., Shin, C., & Cho, Y. (2021). Steel Industry Energy Consumption [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C52G8C

数据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可。详见 [`data/DATA_SOURCE.md`](data/DATA_SOURCE.md)。

本项目用于学习与展示；代码部分暂无额外许可声明，数据部分遵循上方的 CC BY 4.0 许可。
