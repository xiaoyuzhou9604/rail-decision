# -*- coding: utf-8 -*-
"""模块六：产业布局分析（平行产业 + 延伸产业）

平行产业：大金融（股权投资组合）+ 土地综合开发（TOD）
延伸产业：站场多经、仓储物流、装备制造、存量资源开发

数据均为模拟演示，仅用于展示分析框架。
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 平行产业 · 金融投资组合（模拟）
FINANCIAL = [
    {"项目": "京沪高铁战略配售", "投资(亿元)": 30, "市值(亿元)": 45},
    {"项目": "华宝基金股权", "投资(亿元)": 15, "市值(亿元)": 20},
    {"项目": "东兴证券定增", "投资(亿元)": 20, "市值(亿元)": 22},
    {"项目": "铁路科创园", "投资(亿元)": 25, "市值(亿元)": 30},
]

# 平行产业 · 土地综合开发（模拟）
LAND = [
    {"项目": "站点TOD综合开发", "投入(亿元)": 50, "收益(亿元)": 80, "反哺铁路(亿元)": 20},
    {"项目": "站城融合开发", "投入(亿元)": 30, "收益(亿元)": 45, "反哺铁路(亿元)": 10},
]

# 延伸产业 · 多元业务营收（模拟，2024）
EXTENSION = [
    {"业务": "仓储物流", "营收(亿元)": 8},
    {"业务": "装备制造", "营收(亿元)": 6},
    {"业务": "站场多经", "营收(亿元)": 4},
    {"业务": "存量资源开发", "营收(亿元)": 3},
    {"业务": "其他", "营收(亿元)": 2},
]

# 延伸产业营收趋势（模拟，2020-2024）
EXTENSION_TREND = [
    {"年份": 2020, "仓储物流": 4, "装备制造": 3, "站场多经": 2, "存量资源": 1},
    {"年份": 2021, "仓储物流": 5, "装备制造": 4, "站场多经": 2.5, "存量资源": 1.5},
    {"年份": 2022, "仓储物流": 6, "装备制造": 5, "站场多经": 3, "存量资源": 2},
    {"年份": 2023, "仓储物流": 7, "装备制造": 5.5, "站场多经": 3.5, "存量资源": 2.5},
    {"年份": 2024, "仓储物流": 8, "装备制造": 6, "站场多经": 4, "存量资源": 3},
]


def financial_df() -> pd.DataFrame:
    df = pd.DataFrame(FINANCIAL)
    df["收益率"] = (df["市值(亿元)"] / df["投资(亿元)"] - 1) * 100
    df["盈亏(亿元)"] = df["市值(亿元)"] - df["投资(亿元)"]
    return df


def profit_loss_figure() -> go.Figure:
    """金融投资盈亏分析：各项目浮盈/浮亏。"""
    df = financial_df()
    colors = ["#00e676" if x >= 0 else "#ff5252" for x in df["盈亏(亿元)"]]
    fig = go.Figure(go.Bar(
        x=df["项目"], y=df["盈亏(亿元)"],
        marker_color=colors,
        text=[f"{v:+.1f}" for v in df["盈亏(亿元)"]],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>盈亏 %{y}亿<extra></extra>",
    ))
    fig.add_hline(y=0, line_color="#999", line_dash="dash")
    fig.update_layout(title="金融投资盈亏分析（亿元，模拟）", height=400,
                      margin=dict(l=10, r=10, t=50, b=10),
                      yaxis_title="浮盈/浮亏(亿元)")
    return fig


def land_df() -> pd.DataFrame:
    """土地开发财务测算表。"""
    df = pd.DataFrame(LAND)
    df["净收益(亿元)"] = df["收益(亿元)"] - df["投入(亿元)"]
    df["投入产出比"] = (df["收益(亿元)"] / df["投入(亿元)"]).round(2)
    df["反哺率(%)"] = (df["反哺铁路(亿元)"] / df["收益(亿元)"] * 100).round(1)
    return df


def financial_kpi() -> dict:
    df = financial_df()
    total_invest = df["投资(亿元)"].sum()
    total_value = df["市值(亿元)"].sum()
    return {
        "投资项目数": f"{len(df)} 个",
        "总投资额": f"{total_invest:.0f} 亿元",
        "总市值": f"{total_value:.0f} 亿元",
        "综合收益率": f"{(total_value/total_invest-1)*100:.1f}%",
    }


def financial_figure() -> go.Figure:
    """金融投资组合：投资 vs 市值（3D 散点）。"""
    df = financial_df()
    n = len(df)
    fig = go.Figure()
    fig.add_trace(go.Scatter3d(
        x=list(range(n)), y=[0] * n, z=df["投资(亿元)"].tolist(),
        mode="markers", name="投资额",
        marker=dict(size=12, color="#2a7de1"),
        text=df["项目"], hovertemplate="<b>%{text}</b><br>投资 %{z}亿<extra></extra>",
    ))
    fig.add_trace(go.Scatter3d(
        x=list(range(n)), y=[1] * n, z=df["市值(亿元)"].tolist(),
        mode="markers", name="市值",
        marker=dict(size=12, color="#00e676"),
        text=df["项目"], hovertemplate="<b>%{text}</b><br>市值 %{z}亿<extra></extra>",
    ))
    fig.update_layout(
        scene=dict(
            xaxis=dict(title="", tickvals=list(range(n)), ticktext=df["项目"],
                       tickfont=dict(size=10, color="#dfe6ee")),
            yaxis=dict(title="", tickvals=[0, 1], ticktext=["投资", "市值"],
                       tickfont=dict(color="#dfe6ee")),
            zaxis=dict(title="亿元", tickfont=dict(color="#dfe6ee")),
            camera=dict(eye=dict(x=1.7, y=1.7, z=0.9)),
            bgcolor="rgba(0,0,0,0)",
        ),
        title="金融投资组合：投资额 vs 市值（3D）",
        height=460, margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    return fig


def land_figure() -> go.Figure:
    """土地综合开发：投入 / 收益 / 反哺。"""
    df = pd.DataFrame(LAND)
    fig = go.Figure()
    for key, name, color in [("投入(亿元)", "投入", "#7a8ba0"),
                             ("收益(亿元)", "收益", "#00e676"),
                             ("反哺铁路(亿元)", "反哺铁路", "#00d4ff")]:
        fig.add_trace(go.Bar(x=df["项目"], y=df[key], name=name,
                             marker_color=color))
    fig.update_layout(title="土地综合开发：投入 / 收益 / 反哺（亿元）",
                      barmode="group", height=420,
                      margin=dict(l=10, r=10, t=50, b=10))
    return fig


def extension_df() -> pd.DataFrame:
    df = pd.DataFrame(EXTENSION)
    df["占比"] = df["营收(亿元)"] / df["营收(亿元)"].sum() * 100
    return df


def extension_figure() -> go.Figure:
    """延伸产业营收结构（环形图）。"""
    df = extension_df()
    fig = px.pie(df, names="业务", values="营收(亿元)", hole=0.45,
                 title="延伸产业营收结构（亿元）")
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def extension_trend_figure() -> go.Figure:
    """延伸产业营收趋势（2020-2024）。"""
    df = pd.DataFrame(EXTENSION_TREND)
    fig = go.Figure()
    for col, color in [("仓储物流", "#00d4ff"), ("装备制造", "#7b2ff7"),
                       ("站场多经", "#00e676"), ("存量资源", "#ffab00")]:
        fig.add_trace(go.Scatter(x=df["年份"], y=df[col], name=col,
                                 mode="lines+markers", line=dict(color=color)))
    fig.update_layout(title="延伸产业营收趋势（亿元，模拟）", height=400,
                      margin=dict(l=10, r=10, t=50, b=10),
                      xaxis_title="年份", yaxis_title="营收(亿元)")
    return fig


# 三大产业详细介绍（江苏铁路集团官网业务信息）
INDUSTRY_DETAIL = {
    "铁路主业": {
        "定位": "全省铁路投资 · 建设 · 运营",
        "简介": "集团核心主业，负责全省铁路投资、建设、运营，"
                "推动“轨道上的江苏”建设，实现人享其行、物畅其流。"
                "已建成“九路两桥”，全省铁路里程 4731 公里、高铁 2594 公里，居全国前列。",
        "业务": ["铁路投融资", "铁路建设", "铁路运营", "委托运输管理"],
    },
    "平行产业": {
        "定位": "大金融 · 土地综合开发",
        "简介": "发挥“蓄水池”作用，增强自身造血功能，反哺铁路主业。"
                "通过股权投资与土地开发获取溢出效益。",
        "业务": {
            "大金融": ["京沪高铁战略配售", "华宝基金股权收购", "东兴证券定向增发",
                      "资产证券化（REITs / ABS）", "商业银行股权投资"],
            "土地综合开发": ["站城融合规划", "土地整理与开发", "江苏铁路科创园（5A 甲级）",
                            "龙西地块开发", "光储充一体式充电站"],
        },
    },
    "延伸产业": {
        "定位": "站场多经 · 仓储物流 · 装备制造",
        "简介": "发展与铁路上下游密切相关的产业，释放价值、提升效益，"
                "分类开发闲置土地、停车场、房产等存量资源。",
        "业务": {
            "站场多经": ["车站商铺", "广告传媒", "停车场经营", "存量资源开发"],
            "仓储物流": ["现代物流园区", "铁路多式联运", "集装箱多式联运"],
            "装备制造": ["新合益（专精特新“小巨人”）", "液压缸活塞杆", "精密细长轴"],
        },
    },
}
