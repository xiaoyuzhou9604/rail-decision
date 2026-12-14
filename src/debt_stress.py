# -*- coding: utf-8 -*-
"""模块四：资本开支与债务推演（向上防风险）

核心能力：动态现金流模型 + 债务压力测试（沙盘推演）。
从投资/融资/运营参数出发，推演分年现金流、资产负债率走势与资金缺口，
并对比不同融资工具组合下的财务后果。

单位约定：金额均为"亿元"；客流"万人次/年"；票价"元/人次"。
"""
import numpy as np
import numpy_financial as npf
import pandas as pd
import plotly.graph_objects as go

# 客流爬坡系数（运营第 1~10 年，之后稳定在 1.0）
RAMP = [0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95, 1.00]


def build_cashflow(total_invest=300.0, equity_ratio=0.5, debt_rate=0.032,
                   debt_years=25, build_years=5, operate_years=25,
                   passenger=3000.0, avg_fare=45.0, opex_ratio=0.5,
                   other_income_ratio=0.10):
    """构建分年现金流表。

    返回 DataFrame，字段：
    year, invest_out(投资流出), revenue(收入), opex(运营成本),
    debt_service(还本付息), net_cf(净现金流), debt_balance(债务余额),
    leverage(资产负债率)
    """
    n = build_years + operate_years
    total_debt = total_invest * (1 - equity_ratio)
    equity = total_invest * equity_ratio

    # 建设期分年投资比例（默认均摊，可外扩）
    build_ratio = np.full(build_years, 1.0 / build_years)

    # 运营期等额本息年还款额
    annual_debt_service = npf.pmt(debt_rate, debt_years, -total_debt)

    rows = []
    debt_balance = 0.0
    for y in range(n):
        phase = "建设期" if y < build_years else "运营期"
        if y < build_years:
            invest_out = total_invest * build_ratio[y]
            revenue = opex = debt_service = 0.0
            debt_balance += total_debt * build_ratio[y]  # 建设期逐年举债
        else:
            invest_out = 0.0
            k = y - build_years
            ramp = RAMP[k] if k < len(RAMP) else 1.0
            pax = passenger * ramp
            passenger_rev = pax * avg_fare / 10000.0  # 亿元
            revenue = passenger_rev * (1 + other_income_ratio)
            opex = passenger_rev * opex_ratio
            debt_service = annual_debt_service
            debt_balance = max(debt_balance - (annual_debt_service - debt_balance * debt_rate), 0.0)
        net_cf = revenue - invest_out - opex - debt_service
        leverage = debt_balance / (debt_balance + equity) if (debt_balance + equity) > 0 else 0.0
        rows.append({
            "year": y + 1, "phase": phase, "invest_out": round(invest_out, 2),
            "revenue": round(revenue, 2), "opex": round(opex, 2),
            "debt_service": round(debt_service, 2), "net_cf": round(net_cf, 2),
            "debt_balance": round(debt_balance, 2), "leverage": round(leverage, 4),
        })
    return pd.DataFrame(rows)


def gap_analysis(df: pd.DataFrame) -> dict:
    """资金缺口分析。

    区分两个概念：
    - 运营期累计缺口：运营期收入覆盖不了成本与还本付息的累计缺口（需补贴/反哺的规模）
    - 全生命周期净现金流：含建设期投资，反映项目能否回收投资
    """
    op = df[df["phase"] == "运营期"]
    negative_years = op[op["net_cf"] < 0]
    op_gap = float(op["net_cf"].sum())
    return {
        "运营期缺口年份数": int(len(negative_years)),
        "运营期累计缺口(亿元)": round(min(op_gap, 0.0), 2),
        "最大单年缺口(亿元)": round(float(negative_years["net_cf"].min()), 2) if len(negative_years) else 0.0,
        "全生命周期净现金流(亿元)": round(float(df["net_cf"].sum()), 2),
    }


def leverage_figure(df: pd.DataFrame) -> go.Figure:
    """资产负债率走势。"""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["year"], y=df["leverage"] * 100, name="资产负债率(%)",
        mode="lines", line=dict(color="#e34a33", width=2),
        fill="tozeroy", fillcolor="rgba(227,74,51,0.12)",
    ))
    fig.add_hline(y=60, line_dash="dash", line_color="#999",
                  annotation_text="预警线 60%")
    fig.update_layout(title="资产负债率走势（单线）", height=380,
                      margin=dict(l=10, r=10, t=50, b=10),
                      yaxis_title="资产负债率(%)", xaxis_title="年份")
    return fig


def cashflow_figure(df: pd.DataFrame) -> go.Figure:
    """分年现金流（3D 柱状：收入 / 投资流出 / 还本付息）。"""
    years = df["year"].tolist()
    fig = go.Figure()
    fig.add_trace(go.Scatter3d(
        x=years, y=[0] * len(df), z=df["revenue"].tolist(),
        mode="markers", name="收入",
        marker=dict(size=8, color="#00e676", opacity=0.85),
        hovertemplate="第%{x}年 收入 %{z}亿<extra></extra>",
    ))
    fig.add_trace(go.Scatter3d(
        x=years, y=[1] * len(df), z=(-df["invest_out"]).tolist(),
        mode="markers", name="投资流出",
        marker=dict(size=8, color="#7a8ba0", opacity=0.85),
        hovertemplate="第%{x}年 投资 %{z}亿<extra></extra>",
    ))
    fig.add_trace(go.Scatter3d(
        x=years, y=[2] * len(df), z=(-df["debt_service"]).tolist(),
        mode="markers", name="还本付息",
        marker=dict(size=8, color="#ff5252", opacity=0.85),
        hovertemplate="第%{x}年 还本付息 %{z}亿<extra></extra>",
    ))
    fig.update_layout(
        scene=dict(
            xaxis=dict(title="年份", tickfont=dict(color="#dfe6ee")),
            yaxis=dict(title="", tickvals=[0, 1, 2],
                       ticktext=["收入", "投资", "还本付息"],
                       tickfont=dict(color="#dfe6ee")),
            zaxis=dict(title="亿元", tickfont=dict(color="#dfe6ee")),
            camera=dict(eye=dict(x=1.6, y=1.6, z=0.9)),
            bgcolor="rgba(0,0,0,0)",
        ),
        title="全生命周期现金流（3D）",
        height=480, margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    return fig


def scenario_compare(scenarios: dict) -> go.Figure:
    """多融资方案对比：不同融资工具组合下的资产负债率峰值与运营期累计缺口。"""
    names, peak_lev, cum_gap = [], [], []
    for name, params in scenarios.items():
        df = build_cashflow(**params)
        gap = gap_analysis(df)
        names.append(name)
        peak_lev.append(round(float(df["leverage"].max()) * 100, 1))
        cum_gap.append(abs(gap["运营期累计缺口(亿元)"]))
    fig = go.Figure()
    fig.add_trace(go.Bar(x=names, y=peak_lev, name="资产负债率峰值(%)",
                         marker_color="#e34a33"))
    fig.add_trace(go.Bar(x=names, y=cum_gap, name="累计缺口(亿元)",
                         marker_color="#2a7de1"))
    fig.update_layout(title="融资方案对比：资产负债率峰值 vs 累计缺口",
                      barmode="group", height=400,
                      margin=dict(l=10, r=10, t=50, b=10))
    return fig


def monte_carlo(n: int = 500, seed: int = 42, **params) -> pd.DataFrame:
    """蒙特卡洛模拟：债务利率、客流的不确定性 → 缺口与负债率分布。

    利率按正态分布波动（标准差 20%），客流按正态分布波动（标准差 15%），
    重复 n 次推演，得到结果分布而非单一确定值。
    """
    rng = np.random.default_rng(seed)
    base_rate = params.get("debt_rate", 0.035)
    base_pax = params.get("passenger", 3000.0)
    rows = []
    for _ in range(n):
        rate = max(0.01, float(rng.normal(base_rate, abs(base_rate) * 0.2)))
        pax = max(100.0, float(rng.normal(base_pax, base_pax * 0.15)))
        p = dict(params)
        p["debt_rate"] = rate
        p["passenger"] = pax
        df = build_cashflow(**p)
        gap = gap_analysis(df)
        rows.append({
            "负债率峰值": round(float(df["leverage"].max()), 4),
            "运营期缺口(亿元)": gap["运营期累计缺口(亿元)"],
        })
    return pd.DataFrame(rows)


def monte_carlo_figure(mc_df: pd.DataFrame) -> go.Figure:
    """蒙特卡洛结果：缺口分布直方图 + 关键分位数标注。"""
    gap = mc_df["运营期缺口(亿元)"]
    p10, p50, p90 = np.percentile(gap, [10, 50, 90])
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=gap, nbinsx=40, name="缺口分布",
                               marker_color="#00d4ff", opacity=0.85))
    for pv, name, color in [(p10, "P10", "#00e676"), (p50, "P50", "#ffab00"),
                            (p90, "P90", "#ff5252")]:
        fig.add_vline(x=pv, line_dash="dash", line_color=color,
                      annotation_text=f"{name}={pv:.1f}")
    fig.update_layout(title="运营期累计缺口 · 概率分布（蒙特卡洛）",
                      height=400, xaxis_title="缺口(亿元)", yaxis_title="频次")
    return fig


def sensitivity_tornado(base_params: dict, pct: float = 0.2) -> go.Figure:
    """敏感性分析（龙卷风图）：关键变量 ±pct 对运营期累计缺口的影响幅度。"""
    variables = {
        "总投资": "total_invest",
        "债务利率": "debt_rate",
        "客流": "passenger",
        "票价": "avg_fare",
        "资本金比例": "equity_ratio",
        "运营成本比": "opex_ratio",
    }
    # 用于 clamp 的默认基准（取 base_params 现值）
    rows = []
    for name, key in variables.items():
        default = base_params.get(key, 0)
        if default == 0:
            continue
        lo = dict(base_params)
        hi = dict(base_params)
        lo[key] = default * (1 - pct)
        hi[key] = default * (1 + pct)
        # 边界约束
        if key == "equity_ratio":
            lo[key] = max(0.2, lo[key]); hi[key] = min(0.7, hi[key])
        if key == "opex_ratio":
            lo[key] = max(0.2, lo[key]); hi[key] = min(0.9, hi[key])
        if key == "debt_rate":
            lo[key] = max(0.01, lo[key])
        lo_gap = abs(gap_analysis(build_cashflow(**lo))["运营期累计缺口(亿元)"])
        hi_gap = abs(gap_analysis(build_cashflow(**hi))["运营期累计缺口(亿元)"])
        rows.append({"变量": name, "低": round(lo_gap, 1), "高": round(hi_gap, 1),
                     "幅度": abs(hi_gap - lo_gap)})
    df = pd.DataFrame(rows).sort_values("幅度")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=df["变量"], x=(df["高"] - df["低"]), base=df["低"],
        orientation="h", marker=dict(color="#00d4ff"),
        text=[f"{lo:.1f} ~ {hi:.1f}" for lo, hi in zip(df["低"], df["高"])],
        textposition="outside", name="缺口范围(亿元)",
    ))
    fig.update_layout(title="敏感性分析（龙卷风图）：关键变量 ±20% 对缺口的影响",
                      height=400, xaxis_title="运营期累计缺口(亿元)")
    return fig


def _steady_state(params: dict) -> dict:
    """从业务参数推导财务稳态值（满负荷运营年的业财传导量）。"""
    total_invest = params.get("total_invest", 300.0)
    equity_ratio = params.get("equity_ratio", 0.3)
    debt_rate = params.get("debt_rate", 0.035)
    debt_years = params.get("debt_years", 25)
    passenger = params.get("passenger", 3000.0)
    avg_fare = params.get("avg_fare", 45.0)
    opex_ratio = params.get("opex_ratio", 0.5)
    other_income_ratio = params.get("other_income_ratio", 0.10)

    total_debt = total_invest * (1 - equity_ratio)
    passenger_rev = passenger * avg_fare / 10000.0   # 亿元
    other_rev = passenger_rev * other_income_ratio
    opex = passenger_rev * opex_ratio
    debt_service = npf.pmt(debt_rate, debt_years, -total_debt)
    return {
        "总投资": total_invest, "资本金": total_invest * equity_ratio,
        "债务融资": total_debt, "客运收入": passenger_rev,
        "其他收入": other_rev, "运营成本": opex,
        "还本付息": debt_service, "客流": passenger, "票价": avg_fare,
        "资本金比例": equity_ratio, "利率": debt_rate, "运营成本比": opex_ratio,
        "资产负债率峰值": 1 - equity_ratio,
    }


def biz_fin_waterfall(params: dict) -> go.Figure:
    """业财传导瀑布图：业务收入 → 财务成本 → 年度资金缺口。"""
    s = _steady_state(params)
    labels = ["客运收入<br>(业·客流×票价)", "其他收入<br>(业·商业开发)",
              "运营成本<br>(财)", "还本付息<br>(财)", "年度净现金流<br>(财·缺口)"]
    values = [s["客运收入"], s["其他收入"], -s["运营成本"], -s["还本付息"], 0]
    fig = go.Figure(go.Waterfall(
        orientation="v", measure=["absolute", "relative", "relative", "relative", "total"],
        x=labels, y=values,
        text=[f"{v:+.2f}" for v in values], textposition="outside",
        connector={"line": {"color": "rgba(255,255,255,0.3)"}},
        increasing={"marker": {"color": "#00e676"}},
        decreasing={"marker": {"color": "#ff5252"}},
        totals={"marker": {"color": "#00d4ff"}},
    ))
    fig.update_layout(title="业财传导 · 年度现金流瀑布（亿元）", height=420,
                      margin=dict(l=10, r=10, t=50, b=10))
    return fig


def biz_fin_table(params: dict) -> pd.DataFrame:
    """业财联动表：业务指标（业）→ 财务结果（财）的映射。"""
    s = _steady_state(params)
    return pd.DataFrame([
        ["总投资", f"{s['总投资']:.0f} 亿元", "债务融资(70%)", f"{s['债务融资']:.0f} 亿元"],
        ["客流 × 票价", f"{s['客流']:.0f} 万 × {s['票价']:.0f} 元", "客运收入", f"{s['客运收入']:.2f} 亿元/年"],
        ["运营成本比", f"{s['运营成本比']*100:.0f}%", "运营成本", f"{s['运营成本']:.2f} 亿元/年"],
        ["资本金比例", f"{s['资本金比例']*100:.0f}%", "资产负债率峰值", f"{s['资产负债率峰值']*100:.0f}%"],
        ["债务利率", f"{s['利率']*100:.1f}%", "年还本付息", f"{s['还本付息']:.2f} 亿元/年"],
        ["年度净现金流", "—", "资金缺口", f"{s['客运收入']+s['其他收入']-s['运营成本']-s['还本付息']:.2f} 亿元/年"],
    ], columns=["业务指标（业）", "业务数值", "财务传导（财）", "财务结果"])


# ---------------------------------------------------------------------------
# 多线路组合：集团层面债务全景（示例线路，模拟数据）
# ---------------------------------------------------------------------------
GROUP_LINES = [
    # 宁淮城际铁路（151公里，总投资261.07亿，资本金50%）
    {"total_invest": 261.07, "equity_ratio": 0.5, "debt_rate": 0.032, "debt_years": 30,
     "build_years": 8, "operate_years": 30, "passenger": 1200, "avg_fare": 50, "opex_ratio": 0.5},
    # 南京上元门过江通道（20.4公里，总投资292.12亿，资本金50%）
    {"total_invest": 292.12, "equity_ratio": 0.5, "debt_rate": 0.032, "debt_years": 30,
     "build_years": 6, "operate_years": 30, "passenger": 800, "avg_fare": 30, "opex_ratio": 0.55},
    # 盐泰锡常宜铁路（311公里，总投资899.13亿，资本金50%）
    {"total_invest": 899.13, "equity_ratio": 0.5, "debt_rate": 0.032, "debt_years": 30,
     "build_years": 6, "operate_years": 30, "passenger": 2200, "avg_fare": 50, "opex_ratio": 0.5},
]


def group_cashflow(lines: list = None) -> pd.DataFrame:
    """多线路叠加：合并集团层面现金流与资产负债率。"""
    lines = lines or GROUP_LINES
    dfs = [build_cashflow(**p) for p in lines]
    n = max(len(d) for d in dfs)
    total_equity = sum(p["total_invest"] * p["equity_ratio"] for p in lines)
    rows = []
    for y in range(n):
        invest = revenue = opex = debt_service = debt_balance = 0.0
        for d in dfs:
            if y < len(d):
                r = d.iloc[y]
                invest += r["invest_out"]
                revenue += r["revenue"]
                opex += r["opex"]
                debt_service += r["debt_service"]
                debt_balance += r["debt_balance"]
        net_cf = revenue - invest - opex - debt_service
        leverage = debt_balance / (debt_balance + total_equity) if (debt_balance + total_equity) > 0 else 0.0
        rows.append({"year": y + 1, "invest_out": round(invest, 1),
                     "revenue": round(revenue, 1), "opex": round(opex, 1),
                     "debt_service": round(debt_service, 1), "net_cf": round(net_cf, 1),
                     "debt_balance": round(debt_balance, 1), "leverage": round(leverage, 4)})
    return pd.DataFrame(rows)


def group_summary(lines: list = None) -> dict:
    """集团债务全景关键指标。"""
    df = group_cashflow(lines)
    lines = lines or GROUP_LINES
    total_invest = sum(p["total_invest"] for p in lines)
    return {
        "线路数": len(lines),
        "总投资(亿元)": round(total_invest, 0),
        "资产负债率峰值": round(float(df["leverage"].max()) * 100, 1),
        "累计净现金流(亿元)": round(float(df["net_cf"].sum()), 1),
    }


def group_leverage_figure(lines: list = None) -> go.Figure:
    """集团层面资产负债率走势（多线路叠加）。"""
    df = group_cashflow(lines)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["year"], y=df["leverage"] * 100,
                             name="集团资产负债率(%)", mode="lines",
                             line=dict(color="#e34a33", width=2),
                             fill="tozeroy", fillcolor="rgba(227,74,51,0.12)"))
    fig.add_hline(y=60, line_dash="dash", line_color="#999",
                  annotation_text="预警线 60%")
    fig.update_layout(title="集团资产负债率走势（多线路叠加）", height=400,
                      margin=dict(l=10, r=10, t=50, b=10),
                      yaxis_title="资产负债率(%)", xaxis_title="年份")
    return fig
