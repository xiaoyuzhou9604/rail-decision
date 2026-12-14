# -*- coding: utf-8 -*-
"""模块三：工程业财联动审查（对内控造价）

核心能力：合同造价审查 + 超概算预警 + 围标串标特征识别。
将成本管控关口从"事后结算"前移至"事前/事中干预"。

金额单位：万元。
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# 招标文件排他性条款关键词（示例规则库）
EXCLUSIVE_KEYWORDS = [
    "唯一", "指定品牌", "独家", "原厂", "不得低于", "必须选用",
    "专利产品", "特定供应商", "排斥", "限定产地", "非某不取",
]

# 示例合同/招标文本（含排他性条款，仅演示）
SAMPLE_CONTRACT = """
某铁路建设项目甲供物资采购招标文件（节选）
1. 本项目钢轨须选用某钢铁集团生产的原厂产品，不得采用其他品牌替代。
2. 信号系统设备必须选用特定供应商的专利产品，不接受同等功能的其他厂商。
3. 接触网零部件应满足相关技术标准，投标人须具备相应资质。
4. 本标段水泥、钢材等大宗物资由招标人集中采购，投标人不得自行采购。
5. 牵引变压器采用唯一指定品牌，投标报价不得低于该品牌指导价。
6. 施工单位须具备铁路工程施工总承包特级资质。
"""


def scan_exclusive(text: str) -> pd.DataFrame:
    """扫描招标文本中的排他性条款（关键词规则）。"""
    rows = []
    for i, line in enumerate(text.split("\n")):
        line = line.strip()
        if not line:
            continue
        hits = [k for k in EXCLUSIVE_KEYWORDS if k in line]
        if hits:
            rows.append({"条款": line, "命中关键词": "、".join(hits), "风险等级": "黄"})
    return pd.DataFrame(rows)


def detect_bid_rigging(bids: pd.DataFrame) -> dict:
    """围标串标特征检测（多维）：报价离散度、相同报价、报价规律、陪标特征。"""
    quotes = np.sort(bids["报价(万元)"].values)
    n = len(quotes)
    mean = np.mean(quotes) if n else 0.0
    cv = float(np.std(quotes) / mean) if mean > 0 else 0.0
    min_gap = float(np.min(np.diff(quotes))) if n > 1 else 0.0
    min_gap_ratio = min_gap / mean if mean > 0 else 0.0

    signals = []
    if cv < 0.03:
        signals.append("整体报价高度一致")
    if min_gap_ratio < 0.01:
        signals.append("存在几乎相同报价")
    if n > 3:
        diffs = np.diff(quotes)
        core = diffs[:-1] if len(diffs) > 1 else diffs
        diff_cv = float(np.std(core) / np.mean(core)) if np.mean(core) > 0 else 0.0
        if diff_cv < 0.3:
            signals.append("报价呈规律排列")
    if n >= 2 and quotes[-2] > 0:
        high_ratio = float(quotes[-1] / quotes[-2])
        if high_ratio > 1.15:
            signals.append("存在异常高报价(疑似陪标)")

    rigging = len(signals) >= 2
    return {
        "投标家数": int(n),
        "报价变异系数CV": round(cv, 4),
        "最小报价差占比": round(min_gap_ratio, 4),
        "风险信号": "、".join(signals) if signals else "无",
        "风险信号数": int(len(signals)),
        "是否疑似围标": "是" if rigging else "否",
        "风险等级": "红" if rigging else "绿",
    }


def check_overbudget(budget: pd.DataFrame, threshold_yellow: float = 0.05,
                     threshold_red: float = 0.10) -> pd.DataFrame:
    """超概算预警：分项实际 vs 概算。"""
    df = budget.copy()
    df["超支率"] = df["实际(万元)"] / df["概算(万元)"] - 1
    df["风险等级"] = np.where(df["超支率"] > threshold_red, "红",
                    np.where(df["超支率"] > threshold_yellow, "黄", "绿"))
    return df


def audit(contract_text: str = SAMPLE_CONTRACT, bids: pd.DataFrame = None,
          budget: pd.DataFrame = None) -> dict:
    """综合审查：排他性条款 + 围标特征 + 超概算预警。"""
    excl = scan_exclusive(contract_text)

    if bids is None:
        bids = pd.DataFrame({
            "供应商": ["A", "B", "C", "D", "E"],
            "报价(万元)": [9850, 9880, 9860, 12000, 9870],  # A/B/C/E 报价异常接近
        })
    bid_result = detect_bid_rigging(bids)

    if budget is None:
        budget = pd.DataFrame({
            "分项": ["路基", "桥梁", "隧道", "站房", "四电", "铺轨"],
            "概算(万元)": [50000, 80000, 30000, 60000, 40000, 25000],
            "实际(万元)": [51000, 86000, 29500, 69000, 41000, 26000],
        })
    overbudget = check_overbudget(budget)

    changes = generate_change_sample()
    change_abnormal = detect_change_abnormal(changes)

    return {
        "排他性条款": excl,
        "围标检测": bid_result,
        "超概算预警": overbudget,
        "变更签证": changes,
        "变更签证异常": change_abnormal,
        "风险条数合计": int(len(excl)) + (1 if bid_result["风险等级"] != "绿" else 0)
                       + int(len(overbudget[overbudget["风险等级"] != "绿"]))
                       + int(len(change_abnormal)),
    }


def overbudget_figure(overbudget: pd.DataFrame) -> go.Figure:
    """概算 vs 实际对比 + 超支率标注。"""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=overbudget["分项"], y=overbudget["概算(万元)"],
                         name="概算", marker_color="#2a7de1"))
    fig.add_trace(go.Bar(x=overbudget["分项"], y=overbudget["实际(万元)"],
                         name="实际", marker_color="#e34a33"))
    fig.update_layout(title="分项概算 vs 实际（万元）", barmode="group",
                      height=400, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def generate_change_sample() -> pd.DataFrame:
    """生成示例设计变更签证数据，植入一例金额突变（桥梁二标 500 万）。"""
    return pd.DataFrame({
        "标段": ["路基一标", "桥梁二标", "隧道三标", "站房四标", "四电五标",
                 "路基一标", "桥梁二标", "隧道三标", "站房四标", "四电五标",
                 "路基一标", "桥梁二标"],
        "变更类型": ["设计变更", "现场签证", "材料替换", "设计变更", "现场签证",
                     "材料替换", "设计变更", "现场签证", "设计变更", "现场签证",
                     "设计变更", "现场签证"],
        "金额(万元)": [120, 80, 60, 90, 70, 110, 500, 85, 95, 75, 130, 100],
    })


def detect_change_abnormal(changes: pd.DataFrame, z_thresh: float = 2.5) -> pd.DataFrame:
    """变更签证金额突变检测：z-score 超阈值。"""
    mean = changes["金额(万元)"].mean()
    std = changes["金额(万元)"].std()
    if std == 0:
        return pd.DataFrame()
    z = (changes["金额(万元)"] - mean) / std
    out = changes[z.abs() > z_thresh].copy()
    out["异常类型"] = "变更金额突变"
    out["风险等级"] = "黄"
    return out


def change_figure(changes: pd.DataFrame, abnormal: pd.DataFrame) -> go.Figure:
    """变更签证金额分布，异常点标红。"""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=changes["标段"], y=changes["金额(万元)"],
                         name="变更金额", marker_color="#2a7de1"))
    if len(abnormal):
        fig.add_trace(go.Scatter(
            x=abnormal["标段"], y=abnormal["金额(万元)"], mode="markers",
            name="异常突变", marker=dict(color="#ff5252", size=14, symbol="x")))
    fig.update_layout(title="设计变更签证金额分布（万元）", height=400,
                      margin=dict(l=10, r=10, t=50, b=10))
    return fig
