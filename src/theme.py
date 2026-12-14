# -*- coding: utf-8 -*-
"""全局视觉主题：深色数据驾驶舱风格（增强版）。

集中管理配色与样式，供 app.py 与各绘图模块统一调用。
"""
import plotly.graph_objects as go

# 配色
BG = "#070b14"
CYAN = "#00d4ff"
PURPLE = "#7b2ff7"
GREEN = "#00e676"
ORANGE = "#ffab00"
RED = "#ff5252"
TEXT = "#dfe6ee"
DIM = "#7a8ba0"
GRID = "rgba(255,255,255,0.06)"

CSS = """
<style>
/* ============ 全局背景：深邃星空渐变 + 科技网格 ============ */
.stApp {
    background:
        linear-gradient(rgba(0,212,255,0.022) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0,212,255,0.022) 1px, transparent 1px),
        radial-gradient(ellipse 60% 40% at 15% 0%, rgba(0,212,255,0.10) 0%, transparent 55%),
        radial-gradient(ellipse 50% 40% at 85% 0%, rgba(123,47,247,0.10) 0%, transparent 55%),
        radial-gradient(ellipse 70% 50% at 50% 110%, rgba(0,120,180,0.10) 0%, transparent 60%),
        linear-gradient(160deg, #070b14 0%, #0a1220 45%, #0d1626 100%);
    background-size: 44px 44px, 44px 44px, auto, auto, auto, auto;
}

/* 扫描线：从顶部缓慢扫到底部 */
.stApp::after {
    content: "";
    position: fixed; left: 0; right: 0; top: -4px;
    height: 3px;
    background: linear-gradient(90deg, transparent, rgba(0,212,255,0.35), transparent);
    box-shadow: 0 0 14px rgba(0,212,255,0.3);
    animation: app-scanline 9s linear infinite;
    pointer-events: none; z-index: 9999;
}
@keyframes app-scanline {
    0% { top: -4px; }
    100% { top: 100%; }
}

/* ============ 侧边栏 ============ */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(10,18,32,0.94), rgba(8,14,26,0.97));
    border-right: 1px solid rgba(0,212,255,0.18);
    backdrop-filter: blur(12px);
    box-shadow: 6px 0 26px rgba(0,0,0,0.5);
}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
    color: #dfe6ee !important; border-left: none !important; text-shadow: none !important;
}

/* 隐藏默认 header */
[data-testid="stHeader"] { background: transparent; }

/* ============ 标题 ============ */
h1 {
    color: #fff !important;
    font-size: 28px !important;
    letter-spacing: 2px;
    text-shadow:
        0 1px 0 rgba(255,255,255,0.14),
        0 2px 4px rgba(0,0,0,0.65),
        0 0 22px rgba(0,212,255,0.45);
    border-left: 4px solid #00d4ff;
    padding-left: 16px;
    background: linear-gradient(90deg, rgba(0,212,255,0.06), transparent 70%);
    border-radius: 4px;
    box-shadow: 0 8px 20px -12px rgba(0,212,255,0.5);
}
h2 {
    color: #00d4ff !important;
    letter-spacing: 1.5px;
    text-shadow: 0 0 14px rgba(0,212,255,0.35);
    font-weight: 700;
}
h3 { color: #b8e6ff !important; letter-spacing: 1px; }

[data-testid="stCaptionContainer"], .stCaption { color: #6b7d93 !important; }

/* ============ 左侧导航（radio 卡片化） ============ */
[data-testid="stRadio"] label {
    display: flex; align-items: center;
    padding: 8px 12px; margin-bottom: 5px;
    border-radius: 12px;
    border: 1px solid rgba(0,212,255,0.18);
    border-top: 1px solid rgba(255,255,255,0.09);
    background: linear-gradient(160deg, rgba(22,38,58,0.7), rgba(12,20,32,0.6));
    cursor: pointer;
    transition: all .25s;
    letter-spacing: 1px;
    box-shadow:
        0 1px 0 rgba(255,255,255,0.06) inset,
        0 -1px 0 rgba(0,0,0,0.42) inset,
        0 6px 14px rgba(0,0,0,0.35);
}
[data-testid="stRadio"] label:hover {
    border-color: rgba(0,212,255,0.55);
    background: rgba(0,212,255,0.08);
    transform: translateX(4px);
    box-shadow:
        0 1px 0 rgba(255,255,255,0.08) inset,
        0 -1px 0 rgba(0,0,0,0.42) inset,
        0 10px 22px rgba(0,0,0,0.5);
}
[data-testid="stRadio"] input[type="radio"] { display: none; }
[data-testid="stRadio"] label p, [data-testid="stRadio"] label div,
[data-testid="stRadio"] label span {
    color: #dfe6ee !important; font-size: 13px; font-weight: 500;
}
[data-testid="stRadio"] label:has(input:checked) {
    border-color: #00d4ff;
    background: linear-gradient(135deg, rgba(0,212,255,0.18), rgba(123,47,247,0.18));
    box-shadow: 0 0 20px rgba(0,212,255,0.35);
}
[data-testid="stRadio"] label:has(input:checked) p,
[data-testid="stRadio"] label:has(input:checked) div,
[data-testid="stRadio"] label:has(input:checked) span {
    color: #00d4ff !important; font-weight: 700;
    text-shadow: 0 0 12px rgba(0,212,255,0.5);
}

/* ============ Tab ============ */
[data-testid="stTabs"] [role="tablist"] {
    gap: 6px;
    border-bottom: 1px solid rgba(0,212,255,0.15);
}
[data-testid="stTabs"] button {
    color: #7a8ba0; font-weight: 600; letter-spacing: 0.5px;
    border-radius: 8px 8px 0 0;
    transition: all .2s;
}
[data-testid="stTabs"] button:hover { color: #a8d8ff; background: rgba(0,212,255,0.06); }
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #00d4ff !important;
    border-bottom: 3px solid #00d4ff !important;
    text-shadow: 0 0 12px rgba(0,212,255,0.6);
    background: rgba(0,212,255,0.06);
}

/* ============ 按钮 ============ */
.stButton button, .stDownloadButton button {
    background: linear-gradient(160deg, rgba(0,212,255,0.18), rgba(123,47,247,0.16));
    border: 1px solid rgba(0,212,255,0.4);
    border-top: 1px solid rgba(255,255,255,0.15);
    color: #00d4ff; border-radius: 10px; font-weight: 600;
    box-shadow:
        0 1px 0 rgba(255,255,255,0.1) inset,
        0 -2px 0 rgba(0,0,0,0.32) inset,
        0 6px 14px rgba(0,0,0,0.42);
    transition: all .25s;
}
.stButton button:hover, .stDownloadButton button:hover {
    border-color: #00d4ff; color: #fff;
    box-shadow:
        0 1px 0 rgba(255,255,255,0.14) inset,
        0 -2px 0 rgba(0,0,0,0.32) inset,
        0 10px 24px rgba(0,0,0,0.55),
        0 0 26px rgba(0,212,255,0.4);
    transform: translateY(-2px);
}

/* ============ 输入控件 ============ */
[data-testid="stNumberInput"] input, [data-testid="stTextInput"] input {
    background: rgba(13,27,42,0.6) !important;
    border: 1px solid rgba(0,212,255,0.25) !important;
    color: #dfe6ee !important; border-radius: 8px;
}
[data-testid="stNumberInput"] input:focus, [data-testid="stTextInput"] input:focus {
    border-color: #00d4ff !important; box-shadow: 0 0 10px rgba(0,212,255,0.25);
}
/* slider 轨道与滑块 */
[data-testid="stSlider"] [role="slider"] {
    background: #00d4ff; box-shadow: 0 0 10px rgba(0,212,255,0.6);
}

/* ============ 折叠面板 ============ */
[data-testid="stExpander"] {
    background: rgba(13,27,42,0.45);
    border: 1px solid rgba(0,212,255,0.18);
    border-radius: 12px;
}
[data-testid="stExpander"] summary { color: #a8d8ff; }

/* ============ Plotly 图表容器：立体卡片化 ============ */
[data-testid="stPlotlyChart"] {
    background: linear-gradient(165deg, rgba(20,34,52,0.65), rgba(12,20,32,0.45));
    border: 1px solid rgba(0,212,255,0.16);
    border-top: 1px solid rgba(255,255,255,0.10);
    border-radius: 14px;
    padding: 6px;
    box-shadow:
        0 1px 0 rgba(255,255,255,0.07) inset,
        0 -2px 0 rgba(0,0,0,0.38) inset,
        0 12px 28px rgba(0,0,0,0.45),
        0 0 24px rgba(0,212,255,0.07);
    transition: box-shadow .3s, transform .3s;
}
[data-testid="stPlotlyChart"]:hover {
    transform: translateY(-2px);
    box-shadow:
        0 1px 0 rgba(255,255,255,0.09) inset,
        0 -2px 0 rgba(0,0,0,0.38) inset,
        0 18px 38px rgba(0,0,0,0.6),
        0 0 34px rgba(0,212,255,0.16);
}

/* ============ 数据表格 ============ */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(0,212,255,0.14);
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 0 20px rgba(0,212,255,0.05);
}
[data-testid="stDataFrame"] [role="columnheader"] {
    background: rgba(0,212,255,0.08);
    color: #00d4ff; font-weight: 700;
}

/* ============ 提示框 ============ */
[data-testid="stAlert"] {
    background: rgba(13,27,42,0.6);
    border-left: 3px solid #00d4ff;
    border-radius: 10px;
}

/* ============ 滚动条 ============ */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: rgba(10,18,32,0.6); }
::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #00d4ff, #7b2ff7);
    border-radius: 8px;
}

/* ============ 分隔线 ============ */
hr, [data-testid="stDivider"] {
    border-color: rgba(0,212,255,0.12);
}

/* ============ KPI 卡片 ============ */
.kpi-card {
    position: relative;
    background: linear-gradient(160deg, #17293f 0%, #101c2e 45%, #0b1524 100%);
    border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent);
    border-radius: 16px;
    padding: 18px 22px;
    overflow: hidden;
    box-shadow:
        0 1px 0 rgba(255,255,255,0.10) inset,
        0 -2px 0 rgba(0,0,0,0.5) inset,
        0 12px 28px rgba(0,0,0,0.55),
        0 4px 14px rgba(0,212,255,0.10);
    transform: perspective(900px) rotateX(1.5deg);
    transform-origin: center bottom;
    transition: transform .3s cubic-bezier(.2,.7,.3,1), box-shadow .3s;
}
.kpi-card:hover {
    transform: perspective(900px) rotateX(0deg) translateY(-8px) scale(1.02);
    box-shadow:
        0 1px 0 rgba(255,255,255,0.16) inset,
        0 -2px 0 rgba(0,0,0,0.5) inset,
        0 22px 46px rgba(0,0,0,0.7),
        0 6px 22px rgba(0,212,255,0.24);
}
.kpi-glow {
    position: absolute; top: -55%; right: -25%;
    width: 130px; height: 130px; border-radius: 50%;
    background: radial-gradient(circle, var(--accent) 0%, transparent 70%);
    opacity: 0.16; pointer-events: none;
}
.kpi-label {
    font-size: 12px; color: #7a8ba0; letter-spacing: 2px;
    margin-bottom: 10px; text-transform: uppercase;
}
.kpi-value {
    font-size: 27px; font-weight: 800; color: var(--accent);
    text-shadow: 0 0 20px rgba(0,212,255,0.55);
    font-variant-numeric: tabular-nums; line-height: 1.15;
}
.kpi-sub { font-size: 12px; color: #4a5a6e; margin-top: 8px; letter-spacing: 0.5px; }
.kpi-bar {
    position: absolute; left: 0; right: 0; bottom: 0; height: 3px;
    background: linear-gradient(90deg, var(--accent), transparent 80%);
}

/* ============ 风险指示灯面板 ============ */
.risk-panel {
    display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px;
}
.risk-item {
    display: flex; flex-direction: column; align-items: center; gap: 8px;
    padding: 16px 12px;
    background: linear-gradient(160deg, #17293f 0%, #0b1524 100%);
    border: 1px solid rgba(255,255,255,0.07);
    border-top: 1px solid rgba(255,255,255,0.10);
    border-radius: 14px;
    box-shadow: 0 1px 0 rgba(255,255,255,0.06) inset,
                0 -2px 0 rgba(0,0,0,0.4) inset,
                0 10px 22px rgba(0,0,0,0.45);
    transition: transform .25s;
}
.risk-item:hover { transform: translateY(-3px); }
.risk-light {
    width: 14px; height: 14px; border-radius: 50%;
    background: var(--c); box-shadow: 0 0 14px var(--c);
}
.risk-pulse { animation: risk-pulse 1.4s ease-in-out infinite; }
@keyframes risk-pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 10px var(--c); }
    50% { opacity: 0.45; box-shadow: 0 0 24px var(--c); }
}
.risk-name { font-size: 12px; color: #8fa3b8; letter-spacing: 1px; }
.risk-value { font-size: 20px; font-weight: 700; color: #fff; text-shadow: 0 0 12px rgba(255,255,255,0.2); }
.risk-sub { font-size: 11px; color: #5a6b7e; }

/* ============ KPI 数字渐入动画 ============ */
.kpi-value {
    animation: kpi-num-in 0.8s ease-out both;
}
@keyframes kpi-num-in {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

/* ============ 图表 shimmer 加载动效 ============ */
[data-testid="stPlotlyChart"] {
    position: relative; overflow: hidden;
}
[data-testid="stPlotlyChart"]::before {
    content: "";
    position: absolute; inset: 0;
    background: linear-gradient(100deg, transparent 30%, rgba(0,212,255,0.06) 50%, transparent 70%);
    animation: chart-shimmer 2.4s ease-in-out infinite;
    pointer-events: none; z-index: 1;
}
@keyframes chart-shimmer {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
}

/* ============ 页面切换淡入 ============ */
.block-container {
    animation: page-fade 0.5s ease-out;
}
@keyframes page-fade {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>


"""


def kpi_card(label: str, value: str, sub: str = "", color: str = CYAN) -> str:
    """返回一个科技感 KPI 卡片的 HTML。"""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return (
        f'<div class="kpi-card" style="--accent:{color}">'
        f'<div class="kpi-glow"></div>'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'{sub_html}'
        f'<div class="kpi-bar"></div>'
        f'</div>'
    )


def apply_plotly_theme(fig: go.Figure) -> go.Figure:
    """给 Plotly 图表套深色科技主题。"""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(13,27,42,0.28)",
        font=dict(color=TEXT, size=13),
        title=dict(font=dict(color=TEXT, size=16), x=0.01, xanchor="left"),
        legend=dict(font=dict(color=TEXT), bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=20, r=20, t=55, b=20),
        hoverlabel=dict(bgcolor="#0d1b2a", bordercolor="rgba(0,212,255,0.4)",
                        font=dict(color=TEXT)),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, showline=False,
                     title_font=dict(color=DIM))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, showline=False,
                     title_font=dict(color=DIM))
    return fig
