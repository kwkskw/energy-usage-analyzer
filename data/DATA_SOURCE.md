# 数据来源与许可

本仓库使用的数据文件是 `Steel_industry_data.csv`（未修改原始内容）。

| 项目 | 内容 |
|---|---|
| 数据集名称 | Steel Industry Energy Consumption（钢铁工业能源消耗） |
| 作者 | Sathishkumar V E, Changsun Shin, Yongyun Cho |
| 发布平台 | UCI Machine Learning Repository |
| 数据集页面 | https://archive.ics.uci.edu/dataset/851/steel+industry+energy+consumption |
| DOI | https://doi.org/10.24432/C52G8C |
| 许可协议 | Creative Commons Attribution 4.0 International（CC BY 4.0） |
| 文件 | `Steel_industry_data.csv`，2,731,389 字节 |
| SHA-256 | `9b1cee6f9cb9cd9df2b95814ca90a9a2ff15b7f5f1fba0fae3c643e82072eacc` |
| 规模 | 35,040 条记录，11 列；每 15 分钟一条，覆盖 2018 年全年 |

## 数据内容

数据来自韩国光阳（Gwangyang）的一家小型钢铁企业（UCI 页面说明来自 DAEWOO Steel Co. Ltd），记录其 2018 年每 15 分钟的用电情况。主要列：

| 列名 | 含义 |
|---|---|
| `date` | 日期时间，格式 `DD/MM/YYYY HH:MM` |
| `Usage_kWh` | 这段 15 分钟区间的用电量（kWh） |
| `CO2(tCO2)` | 数据给出的 CO2 列（单位按列名 tCO2） |
| `Lagging_Current_Reactive.Power_kVarh` 等 | 无功功率、功率因数等电气指标（本项目主分析未使用） |
| `NSM` | Number of Seconds from Midnight，距当天零点的秒数 |
| `WeekStatus` | `Weekday` 或 `Weekend` |
| `Day_of_week` | 星期几（英文） |
| `Load_Type` | 负荷类型：`Light_Load` / `Medium_Load` / `Maximum_Load` |

## 引用格式（APA）

> V E, S., Shin, C., & Cho, Y. (2021). Steel Industry Energy Consumption [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C52G8C

## 使用声明

- 本项目仅用于学习与展示数据分析流程，**不修改原始数据**。
- 按 CC BY 4.0 的要求，发布或再利用时请保留本来源说明与引用。
- 该数据集只包含**一家工厂、一年、15 分钟粒度**的数据；分析结论不能直接推广到其他工厂或其他年份，也不能从相关性直接推断因果关系。
- UCI 数据集页面注明该数据无缺失值；本项目在 `load_rows()` 中仍将数字列显式转为数值类型。
