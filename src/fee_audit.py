# -*- coding: utf-8 -*-
"""模块二：委托运输费智能核验（对外争利益）

核心能力：清算规则知识库 + 异常波动监测。
对委托运输费清算单据做三类检测，输出异常清单与核减测算，为年度清算谈判
提供量化依据。

金额单位：万元。
"""
import numpy as np
import pandas as pd
import plotly.express as px

# 费用项基准分摊系数（示例规则库）
BASE_RATIO = {
    "线路使用费": 0.20,
    "接触网使用费": 0.15,
    "机车牵引费": 0.30,
    "车站服务费": 0.10,
    "调度指挥费": 0.10,
    "其他": 0.15,
}

LINES = ["京沪高铁江苏段", "沪宁城际", "宁杭高铁", "徐连高铁", "连镇铁路"]
ITEMS = list(BASE_RATIO.keys())
PERIODS = [f"{y}-{m:02d}" for y in (2023, 2024) for m in range(1, 13)]


def generate_sample_data(seed=42) -> pd.DataFrame:
    """生成示例清算单据，植入三类异常：重复计费、分摊系数超基准、金额突增。"""
    rng = np.random.default_rng(seed)
    rows = []
    for line in LINES:
        for item in ITEMS:
            base = rng.uniform(80, 400)  # 该费用项基准金额
            for period in PERIODS:
                ratio = BASE_RATIO[item]
                noise = rng.normal(1.0, 0.08)
                amount = base * ratio * noise
                rows.append({"线路": line, "费用项": item, "期间": period,
                             "金额(万元)": round(amount, 2), "分摊系数": ratio})
    df = pd.DataFrame(rows)

    # 植入异常 1：重复计费（京沪高铁江苏段·线路使用费·2024-06 出现两次）
    dup = df[(df["线路"] == "京沪高铁江苏段") & (df["费用项"] == "线路使用费")
             & (df["期间"] == "2024-06")].copy()
    df = pd.concat([df, dup], ignore_index=True)

    # 植入异常 2：分摊系数超基准（宁杭高铁·机车牵引费，基准 0.30 → 0.45）
    mask = (df["线路"] == "宁杭高铁") & (df["费用项"] == "机车牵引费")
    df.loc[mask, "分摊系数"] = 0.45
    df.loc[mask, "金额(万元)"] = df.loc[mask, "金额(万元)"] * 0.45 / 0.30

    # 植入异常 3：金额突增（徐连高铁·接触网使用费·2024-03 放大 5 倍）
    mask2 = (df["线路"] == "徐连高铁") & (df["费用项"] == "接触网使用费") & (df["期间"] == "2024-03")
    df.loc[mask2, "金额(万元)"] *= 5.0

    return df


def detect_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """重复计费检测：同一（线路、费用项、期间）出现多次。"""
    dup = df[df.duplicated(subset=["线路", "费用项", "期间"], keep=False)].copy()
    dup["异常类型"] = "重复计费"
    dup["风险等级"] = "红"
    return dup


def detect_ratio_abnormal(df: pd.DataFrame, tolerance: float = 0.2) -> pd.DataFrame:
    """分摊系数超基准检测：系数 > 基准 × (1 + tolerance)。"""
    rows = []
    for _, r in df.iterrows():
        base = BASE_RATIO.get(r["费用项"], 0)
        if base > 0 and r["分摊系数"] > base * (1 + tolerance):
            rows.append(r)
    if not rows:
        return pd.DataFrame()
    out = pd.DataFrame(rows).copy()
    out["异常类型"] = "分摊系数超基准"
    out["风险等级"] = "黄"
    return out


def detect_fluctuation(df: pd.DataFrame, z_thresh: float = 3.0) -> pd.DataFrame:
    """金额异常波动检测：按（线路、费用项）分组的 z-score 超阈值。"""
    g = df.groupby(["线路", "费用项"])["金额(万元)"]
    mean = g.transform("mean")
    std = g.transform("std").replace(0, np.nan)
    z = (df["金额(万元)"] - mean) / std
    flag = (z.abs() > z_thresh) & (z.abs() != np.inf)
    out = df[flag].copy()
    out["异常类型"] = "金额异常波动"
    out["风险等级"] = "黄"
    return out


def detect_yoy(df: pd.DataFrame, threshold: float = 0.30) -> pd.DataFrame:
    """同比异常：同一（线路、费用项）本年 vs 去年同月的金额变化率超阈值。"""
    d = df.copy()
    d["年"] = d["期间"].str[:4].astype(int)
    d["月"] = d["期间"].str[5:7]
    years = sorted(d["年"].unique())
    if len(years) < 2:
        return pd.DataFrame()
    cur, prev = years[-1], years[-2]
    cur_d = d[d["年"] == cur]
    prev_d = (d[d["年"] == prev][["线路", "费用项", "月", "金额(万元)"]]
              .rename(columns={"金额(万元)": "prev_amt"}))
    m = cur_d.merge(prev_d, on=["线路", "费用项", "月"], how="left")
    m["变化率"] = (m["金额(万元)"] - m["prev_amt"]) / m["prev_amt"].replace(0, np.nan)
    out = m[m["变化率"].abs() > threshold].copy()
    out["异常类型"] = "同比异常波动"
    out["风险等级"] = "黄"
    return out.drop(columns=["年", "月", "prev_amt", "变化率"])


def audit(df: pd.DataFrame) -> dict:
    """综合核验：合并四类异常，去重，输出清单与核减测算。"""
    parts = [detect_duplicates(df), detect_ratio_abnormal(df),
             detect_fluctuation(df), detect_yoy(df)]
    anomaly = pd.concat(parts, ignore_index=True)
    if len(anomaly):
        anomaly = anomaly.drop_duplicates(
            subset=["线路", "费用项", "期间", "金额(万元)"], keep="first")

    # 核减测算：红级（重复计费）全额核减；黄级按 50% 估算可核减空间
    red = anomaly[anomaly["风险等级"] == "红"] if len(anomaly) else anomaly.iloc[0:0]
    yellow = anomaly[anomaly["风险等级"] == "黄"] if len(anomaly) else anomaly.iloc[0:0]
    red_amount = float(red["金额(万元)"].sum())
    yellow_amount = float(yellow["金额(万元)"].sum())

    return {
        "异常清单": anomaly,
        "异常条数": int(len(anomaly)),
        "红级条数": int(len(red)),
        "黄级条数": int(len(yellow)),
        "可核减金额(万元)": round(red_amount + yellow_amount * 0.5, 2),
        "其中重复计费(万元)": round(red_amount, 2),
        "委托费总额(万元)": round(float(df["金额(万元)"].sum()), 2),
        "核减占比(%)": round((red_amount + yellow_amount * 0.5)
                            / max(df["金额(万元)"].sum(), 1.0) * 100, 2),
    }


def anomaly_figure(anomaly: pd.DataFrame) -> "px.bar":
    """异常项金额分布（按线路 × 风险等级）。"""
    if len(anomaly) == 0:
        return px.bar(title="未检测到异常")
    fig = px.bar(anomaly, x="线路", y="金额(万元)", color="风险等级",
                 barmode="group", title="异常费用分布（按线路）",
                 color_discrete_map={"红": "#e34a33", "黄": "#f0ad4e"})
    fig.update_layout(height=400, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def structure_figure(df: pd.DataFrame) -> "px.pie":
    """费用项结构分析：各费用项金额占比（环形图）。"""
    agg = df.groupby("费用项")["金额(万元)"].sum().reset_index()
    fig = px.pie(agg, names="费用项", values="金额(万元)", hole=0.45,
                 title="委托运输费 · 费用项结构占比")
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=400, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def trend_by_line_figure(df: pd.DataFrame) -> "px.line":
    """各线路委托费月度趋势。"""
    agg = df.groupby(["期间", "线路"])["金额(万元)"].sum().reset_index()
    fig = px.line(agg, x="期间", y="金额(万元)", color="线路",
                  title="各线路委托运输费月度趋势")
    fig.update_layout(height=400, margin=dict(l=10, r=10, t=50, b=10))
    return fig
