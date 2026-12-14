# -*- coding: utf-8 -*-
"""模块一：运营态势总览大屏（宏观可视化层）

提供四个可视化要素的绘图函数：
- KPI 数字（由 app.py 用 st.metric 展示）
- 高铁网络拓扑图（scatter_geo）
- 省际对标（choropleth 地图热力 + 柱状）
- 运营趋势（客货运量时间序列）

所有数据均为"示例估算数据"，仅用于演示，口径需以官方统计为准。
"""
import json
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
GEOJSON_PATH = os.path.join(DATA_DIR, "china_provinces.json")

# ---------------------------------------------------------------------------
# 内置示例数据：全国省级铁路里程（估算，单位：公里 / 万平方公里）
# 字段：rail_km 铁路营业里程, hsr_km 高铁里程, area 省域面积
# ---------------------------------------------------------------------------
PROVINCES = {
    "北京市": (1300, 400, 1.64), "天津市": (1500, 400, 1.19),
    "河北省": (8000, 2100, 18.88), "山西省": (6500, 2000, 15.67),
    "内蒙古自治区": (14500, 1000, 118.3), "辽宁省": (6600, 2300, 14.8),
    "吉林省": (5400, 1000, 18.74), "黑龙江省": (7800, 1300, 47.3),
    "上海市": (700, 300, 0.63), "江苏省": (4731, 2594, 10.72),
    "浙江省": (3600, 2187, 10.55), "安徽省": (5737, 2773, 14.01),
    "福建省": (4000, 1900, 12.4), "江西省": (5000, 2300, 16.69),
    "山东省": (7500, 3047, 15.79), "河南省": (6800, 2200, 16.7),
    "湖北省": (5300, 2100, 18.59), "湖南省": (5900, 2400, 21.18),
    "广东省": (5965, 2960, 17.97), "广西壮族自治区": (5300, 2000, 23.76),
    "海南省": (1000, 400, 3.54), "重庆市": (2800, 1200, 8.24),
    "四川省": (5900, 2000, 48.6), "贵州省": (4000, 1800, 17.6),
    "云南省": (5000, 1300, 39.4), "西藏自治区": (1500, 0, 122.84),
    "陕西省": (6000, 2200, 20.56), "甘肃省": (5500, 1700, 42.58),
    "青海省": (3000, 1300, 72.23), "宁夏回族自治区": (1700, 800, 6.64),
    "新疆维吾尔自治区": (9000, 1500, 166),
}

# 江苏高铁主要站点（经纬度，近似）
HSR_STATIONS = {
    "徐州东": (117.29, 34.27), "连云港": (119.20, 34.60),
    "宿迁": (118.29, 33.96), "淮安东": (119.03, 33.60),
    "盐城": (120.19, 33.35), "扬州东": (119.44, 32.39),
    "泰州": (119.92, 32.45), "南通西": (120.95, 32.05),
    "南京南": (118.80, 31.97), "镇江": (119.42, 32.20),
    "常州北": (119.95, 31.81), "无锡东": (120.36, 31.49),
    "苏州北": (120.64, 31.39),
}

# 江苏高铁主要干线（站点连接）
HSR_LINES = [
    ("徐州东", "南京南"), ("南京南", "常州北"), ("常州北", "无锡东"),
    ("无锡东", "苏州北"), ("南京南", "镇江"), ("镇江", "常州北"),
    ("徐州东", "连云港"), ("连云港", "淮安东"), ("淮安东", "扬州东"),
    ("扬州东", "镇江"), ("徐州东", "宿迁"), ("宿迁", "淮安东"),
    ("淮安东", "盐城"), ("盐城", "南通西"), ("南京南", "扬州东"),
    ("扬州东", "泰州"), ("泰州", "南通西"),
]


def load_macro_data() -> pd.DataFrame:
    """返回省级宏观数据 DataFrame（优先读 CSV，缺失时用内置示例）。"""
    csv_path = os.path.join(DATA_DIR, "macro.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
    else:
        df = pd.DataFrame(
            [{"province": k, "rail_km": v[0], "hsr_km": v[1], "area": v[2]}
             for k, v in PROVINCES.items()]
        )
    df["density"] = df["rail_km"] / df["area"]  # 路网密度：公里/万平方公里
    return df


def load_geojson() -> dict:
    with open(GEOJSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def kpi_values(df: pd.DataFrame) -> dict:
    """KPI 卡片数值。全国总量为公开数据(2024)，江苏取自省级数据。"""
    js = df[df["province"] == "江苏省"]
    js_rail = int(js["rail_km"].iloc[0]) if len(js) else 0
    js_hsr = int(js["hsr_km"].iloc[0]) if len(js) else 0
    return {
        "全国铁路里程": "162,000 km",
        "全国高铁里程": "48,000 km",
        "江苏铁路里程": f"{js_rail:,} km",
        "江苏高铁里程": f"{js_hsr:,} km",
    }


def network_figure() -> go.Figure:
    """江苏高铁网络拓扑图。"""
    fig = go.Figure()
    for s, e in HSR_LINES:
        fig.add_trace(go.Scattergeo(
            lon=[HSR_STATIONS[s][0], HSR_STATIONS[e][0]],
            lat=[HSR_STATIONS[s][1], HSR_STATIONS[e][1]],
            mode="lines",
            line=dict(width=2, color="#2a7de1"),
            hoverinfo="skip",
            showlegend=False,
        ))
    fig.add_trace(go.Scattergeo(
        lon=[v[0] for v in HSR_STATIONS.values()],
        lat=[v[1] for v in HSR_STATIONS.values()],
        text=list(HSR_STATIONS.keys()),
        mode="markers+text",
        textposition="top center",
        marker=dict(size=6, color="#e34a33"),
        hoverinfo="text",
        showlegend=False,
    ))
    fig.update_geos(
        projection_type="natural earth",
        center=dict(lon=119.5, lat=32.9),
        projection_scale=18,
        showland=True, landcolor="#1a2740",
        showocean=True, oceancolor="#0a1220",
        showcoastlines=True, coastlinecolor="#3a4a63",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        title="轨道上的江苏 · 高铁网络示意",
        height=480, margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


METRIC_LABELS = {
    "rail_km": "铁路营业里程(km)",
    "hsr_km": "高铁里程(km)",
    "density": "路网密度(km/万km²)",
}


def choropleth_figure(df: pd.DataFrame, geojson: dict,
                      metric: str = "rail_km") -> go.Figure:
    """全国铁路指标 choropleth 地图热力（指标可切换）。"""
    fig = px.choropleth(
        df, geojson=geojson,
        locations="province", featureidkey="properties.name",
        color=metric,
        color_continuous_scale="Viridis",
        labels={metric: METRIC_LABELS.get(metric, metric)},
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(
        title=f"全国{METRIC_LABELS.get(metric, metric)}分布（示例估算）",
        height=480, margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def ranking_table(df: pd.DataFrame, metric: str = "rail_km",
                  top: int = 5) -> pd.DataFrame:
    """按指标排名，返回 Top 与 Bottom 合并表。"""
    sub = df.sort_values(metric, ascending=False)
    top_df = sub.head(top).copy()
    top_df["排名"] = range(1, top + 1)
    bottom_df = sub.tail(top).iloc[::-1].copy()
    bottom_df["排名"] = range(len(df) - top + 1, len(df) + 1)
    out = pd.concat([top_df, bottom_df], ignore_index=True)
    return out[["排名", "province", metric]].rename(
        columns={metric: METRIC_LABELS.get(metric, metric)})


def benchmark_figure(df: pd.DataFrame) -> go.Figure:
    """江苏 vs 标杆省份对标（3D 柱状图，可拖拽旋转）。"""
    provs = ["江苏省", "浙江省", "广东省", "山东省", "安徽省"]
    sub = df[df["province"].isin(provs)]
    n = len(provs)
    fig = go.Figure()
    fig.add_trace(go.Scatter3d(
        x=list(range(n)), y=[0] * n, z=sub["rail_km"].tolist(),
        mode="markers", name="铁路里程(km)",
        marker=dict(size=sub["rail_km"] / 180, color="#2a7de1", opacity=0.88,
                    sizemode="diameter"),
        text=provs, hovertemplate="<b>%{text}</b><br>铁路 %{z} km<extra></extra>",
    ))
    fig.add_trace(go.Scatter3d(
        x=list(range(n)), y=[1] * n, z=sub["hsr_km"].tolist(),
        mode="markers", name="高铁里程(km)",
        marker=dict(size=sub["hsr_km"] / 180, color="#e34a33", opacity=0.88,
                    sizemode="diameter"),
        text=provs, hovertemplate="<b>%{text}</b><br>高铁 %{z} km<extra></extra>",
    ))
    fig.update_layout(
        scene=dict(
            xaxis=dict(title="", tickvals=list(range(n)), ticktext=provs,
                       tickfont=dict(size=11, color="#dfe6ee")),
            yaxis=dict(title="", tickvals=[0, 1], ticktext=["铁路", "高铁"],
                       tickfont=dict(size=11, color="#dfe6ee")),
            zaxis=dict(title="里程(km)",                        tickfont=dict(color="#dfe6ee")),
            camera=dict(eye=dict(x=1.7, y=1.7, z=1.0)),
            bgcolor="rgba(0,0,0,0)",
        ),
        title="省际对标：铁路与高铁里程（3D）",
        height=520, margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    return fig


def trend_figure() -> go.Figure:
    """江苏铁路客货运量趋势（2024年为公开数据，2023年由增长率反推，更早为估算）。"""
    years = [2019, 2020, 2021, 2022, 2023, 2024]
    passenger = [22000, 17000, 20000, 16000, 28192, 31435]
    freight = [7000, 7500, 8000, 8200, 8377, 9014]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=passenger, name="客运量(万人)",
                             mode="lines+markers", line=dict(color="#2a7de1")))
    fig.add_trace(go.Scatter(x=years, y=freight, name="货运量(万吨)",
                             mode="lines+markers", line=dict(color="#e34a33")))
    fig.update_layout(
        title="江苏铁路客货运量趋势（2024年为公开数据）",
        height=380, margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


# ---------------------------------------------------------------------------
# 江苏铁路集团全景大屏：专属数据与图表（示例估算）
# ---------------------------------------------------------------------------
# (线路, 类型, 里程km, 时速, 开通年份, 投资亿元, 状态)
# 已建成为集团"九路"（里程为估算，线路名真实）；在建为集团控股/参股项目
JS_LINES = [
    # 已建成"九路"（里程/时速为公开数据，投资为估算）
    ("连盐铁路", "铁路", 234, 200, 2018, 260, "已建成"),
    ("青连铁路(江苏段)", "铁路", 8, 200, 2018, 20, "已建成"),
    ("徐宿淮盐铁路", "高铁", 313, 250, 2019, 380, "已建成"),
    ("连淮扬镇铁路", "高铁", 305, 250, 2020, 400, "已建成"),
    ("沪苏通铁路", "铁路", 143, 200, 2020, 230, "已建成"),
    ("盐通铁路", "高铁", 158, 350, 2020, 260, "已建成"),
    ("连徐高铁", "高铁", 185, 350, 2021, 280, "已建成"),
    ("沪宁沿江高铁", "高铁", 278, 350, 2023, 500, "已建成"),
    ("沪苏湖高铁", "高铁", 163, 350, 2024, 380, "已建成"),
    # 在建（江苏段口径，里程/投资为公开数据）
    ("宁淮城际铁路", "高铁", 151, 350, None, 261, "在建"),
    ("南京上元门过江通道", "铁路", 20, 200, None, 292, "在建"),
    ("盐泰锡常宜铁路", "高铁", 311, 350, None, 899, "在建"),
    ("北沿江高铁", "高铁", 365, 350, None, 1164, "在建"),
    ("通苏嘉甬高铁", "高铁", 135, 350, None, 438, "在建"),
]


def js_lines_df() -> pd.DataFrame:
    return pd.DataFrame(JS_LINES, columns=["线路", "类型", "里程(km)", "时速",
                                           "开通年份", "投资(亿元)", "状态"])


def jiangsu_kpi_values() -> dict:
    """江苏铁路集团核心 KPI（2024年公开数据）。"""
    return {
        "铁路总里程": "4,731 km",
        "高铁里程": "2,594 km",
        "年客运量(控股)": "6,505 万人次",
        "在建项目": "11 个",
        "总资产": "3,461 亿元",
        "资产负债率": "41%",
    }


def investment_figure() -> go.Figure:
    """江苏各线路投资分布（按建设状态着色）。"""
    df = js_lines_df().sort_values("投资(亿元)")
    color_map = {"已建成": "#00d4ff", "在建": "#ffab00", "拟建": "#7a8ba0"}
    fig = go.Figure(go.Bar(
        x=df["投资(亿元)"], y=df["线路"], orientation="h",
        marker_color=[color_map[s] for s in df["状态"]],
        text=df["状态"], textposition="outside",
    ))
    fig.update_layout(title="江苏铁路线路投资分布（亿元）", height=420,
                      margin=dict(l=10, r=40, t=50, b=10),
                      xaxis_title="投资(亿元)")
    return fig


def line_type_figure() -> go.Figure:
    """线路类型构成（按里程）。"""
    df = js_lines_df()
    agg = df.groupby("类型")["里程(km)"].sum().reset_index()
    fig = px.pie(agg, names="类型", values="里程(km)", hole=0.45,
                 title="路网结构 · 按里程(km)")
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def project_dataframe() -> pd.DataFrame:
    """在建/拟建项目清单。"""
    df = js_lines_df()
    return df[df["状态"] != "已建成"][["线路", "类型", "里程(km)", "时速",
                                       "投资(亿元)", "状态"]].reset_index(drop=True)


# 江苏铁路主要站点（经纬度）
JS_STATIONS = {
    "徐州": (117.28, 34.20), "连云港": (119.22, 34.60), "宿迁": (118.28, 33.96),
    "淮安": (119.02, 33.60), "盐城": (120.16, 33.35), "扬州": (119.41, 32.39),
    "泰州": (119.92, 32.45), "南通": (120.86, 32.01), "南京": (118.80, 32.06),
    "镇江": (119.42, 32.19), "常州": (119.95, 31.81), "无锡": (120.30, 31.57),
    "苏州": (120.58, 31.30),
}

# 江苏铁路线路（站点序列 + 状态）
JS_ROUTES = [
    ("连徐高铁", ["徐州", "连云港"], "已建成"),
    ("连盐铁路", ["连云港", "盐城"], "已建成"),
    ("徐宿淮盐铁路", ["徐州", "宿迁", "淮安", "盐城"], "已建成"),
    ("连淮扬镇铁路", ["连云港", "淮安", "扬州", "镇江"], "已建成"),
    ("盐通铁路", ["盐城", "南通"], "已建成"),
    ("沪苏通铁路", ["南通", "苏州"], "已建成"),
    ("沪宁沿江高铁", ["南京", "镇江", "常州", "无锡", "苏州"], "已建成"),
    ("沪苏湖高铁", ["苏州", "无锡"], "已建成"),
    ("宁淮城际", ["南京", "淮安"], "在建"),
    ("北沿江高铁", ["南京", "泰州", "南通"], "在建"),
    ("通苏嘉甬高铁", ["南通", "苏州"], "在建"),
    ("盐泰锡常宜铁路", ["盐城", "泰州", "无锡", "常州"], "在建"),
]


def jiangsu_network_figure() -> go.Figure:
    """江苏铁路管网图：已建成（实线）+ 在建（虚线），站点清晰。"""
    fig = go.Figure()
    for name, stops, status in JS_ROUTES:
        lons = [JS_STATIONS[s][0] for s in stops]
        lats = [JS_STATIONS[s][1] for s in stops]
        color = "#00d4ff" if status == "已建成" else "#ffab00"
        dash = "solid" if status == "已建成" else "dash"
        fig.add_trace(go.Scattergeo(
            lon=lons, lat=lats, mode="lines",
            line=dict(width=3 if status == "已建成" else 2.2, color=color, dash=dash),
            name=f"{name}（{status}）", text=name,
            hovertemplate="<b>%{text}</b><extra></extra>",
        ))
    fig.add_trace(go.Scattergeo(
        lon=[v[0] for v in JS_STATIONS.values()],
        lat=[v[1] for v in JS_STATIONS.values()],
        text=list(JS_STATIONS.keys()),
        mode="markers+text",
        textposition="top center",
        textfont=dict(size=13, color="#ffffff", family="PingFang SC"),
        marker=dict(size=9, color="#e34a33", line=dict(width=2, color="#ffffff")),
        name="站点", hovertemplate="<b>%{text}</b><extra></extra>",
    ))
    fig.update_geos(
        projection_type="natural earth",
        center=dict(lon=119.2, lat=33.0),
        projection_scale=22,
        showland=True, landcolor="#16233a",
        showocean=True, oceancolor="#0a1220",
        showcoastlines=True, coastlinecolor="#3a4a63",
        showlakes=True, lakecolor="#0a1220",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        height=620, margin=dict(l=10, r=10, t=60, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1, font=dict(size=10)),
    )
    return fig


# 三大产业格局（江苏铁路集团）
INDUSTRIES = [
    {"名称": "铁路主业", "定位": "全省铁路投资·建设·运营",
     "业务": ["铁路投融资", "铁路建设", "铁路运营", "委托运输"], "颜色": "#00d4ff"},
    {"名称": "平行产业", "定位": "大金融 · 土地综合开发",
     "业务": ["京沪高铁战略配售", "华宝基金股权", "东兴证券定增", "铁路科创园"], "颜色": "#7b2ff7"},
    {"名称": "延伸产业", "定位": "站场多经 · 物流 · 装备 · 新兴",
     "业务": ["站场多经", "仓储物流", "装备制造", "新合益(专精特新)"], "颜色": "#00e676"},
]
