# -*- coding: utf-8 -*-
"""导出可交互的 HTML 数据大屏（独立于 Streamlit，浏览器点开即可交互）。

运行：python3 export_html.py
输出：桌面《铁路集团智能经营决策平台.html》
"""
import os

from src import debt_stress, fee_audit, overview, project_audit, theme

DESKTOP = os.path.expanduser("~/Desktop")
OUT = os.path.join(DESKTOP, "铁路集团智能经营决策平台.html")


def _fig_html(fig):
    return fig.to_html(full_html=False, include_plotlyjs=False,
                       config={"responsive": True, "displaylogo": False})


def build_html() -> str:
    # ---- 数据与图 ----
    macro = overview.load_macro_data()
    geo = overview.load_geojson()
    kpi = overview.kpi_values(macro)

    debt_df = debt_stress.build_cashflow()
    debt_gap = debt_stress.gap_analysis(debt_df)
    base_params = dict(total_invest=300, equity_ratio=0.3, debt_rate=0.035,
                       debt_years=25, build_years=5, operate_years=25,
                       passenger=3000, avg_fare=45, opex_ratio=0.5)
    mc = debt_stress.monte_carlo(**base_params)

    fee_df = fee_audit.generate_sample_data()
    fee_res = fee_audit.audit(fee_df)

    proj_res = project_audit.audit()

    figs = {
        "network": overview.network_figure(),
        "benchmark": overview.benchmark_figure(macro),
        "trend": overview.trend_figure(),
        "investment": overview.investment_figure(),
        "line_type": overview.line_type_figure(),
        "cashflow": debt_stress.cashflow_figure(debt_df),
        "leverage": debt_stress.leverage_figure(debt_df),
        "monte_carlo": debt_stress.monte_carlo_figure(mc),
        "tornado": debt_stress.sensitivity_tornado(base_params),
        "fee_anomaly": fee_audit.anomaly_figure(fee_res["异常清单"]),
        "fee_structure": fee_audit.structure_figure(fee_df),
        "fee_trend": fee_audit.trend_by_line_figure(fee_df),
        "overbudget": project_audit.overbudget_figure(proj_res["超概算预警"]),
        "change": project_audit.change_figure(proj_res["变更签证"],
                                              proj_res["变更签证异常"]),
    }
    for f in figs.values():
        theme.apply_plotly_theme(f)

    divs = {k: _fig_html(v) for k, v in figs.items()}

    # ---- KPI 卡片 ----
    jskpi = overview.jiangsu_kpi_values()
    kpi_cards = "".join([
        theme.kpi_card("铁路总里程", jskpi["铁路总里程"], "", theme.CYAN),
        theme.kpi_card("高铁里程", jskpi["高铁里程"], "", theme.PURPLE),
        theme.kpi_card("年客运量", jskpi["年客运量"], "", theme.GREEN),
        theme.kpi_card("在建/拟建项目", jskpi["在建/拟建项目"], "", theme.ORANGE),
        theme.kpi_card("总资产", jskpi["总资产"], "", theme.CYAN),
        theme.kpi_card("资产负债率", jskpi["资产负债率"], "警戒线 70%", theme.RED),
    ])

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>铁路集团智能经营决策平台</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js" charset="utf-8"></script>
<style>
:root {{
  --bg: #070b14; --cyan: #00d4ff; --purple: #7b2ff7; --green: #00e676;
  --orange: #ffab00; --red: #ff5252; --text: #dfe6ee; --dim: #7a8ba0;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
  background: radial-gradient(ellipse at 20% 0%, #0d1b2a 0%, transparent 50%),
              radial-gradient(ellipse at 80% 100%, #1a1033 0%, transparent 50%),
              linear-gradient(135deg, #070b14 0%, #0a1220 100%);
  color: var(--text); padding: 28px 36px 60px; min-height: 100vh;
}}
.header {{ text-align: center; margin-bottom: 30px; }}
.header h1 {{
  font-size: 34px; letter-spacing: 3px; color: var(--text);
  text-shadow: 0 0 24px rgba(0,212,255,0.5);
}}
.header .sub {{ color: var(--dim); margin-top: 10px; letter-spacing: 1px; }}
.kpi-grid {{
  display: grid; grid-template-columns: repeat(6, 1fr); gap: 16px; margin: 26px 0;
}}
.section {{ margin: 34px 0; }}
.section h2 {{
  font-size: 22px; color: var(--cyan); letter-spacing: 2px;
  border-left: 4px solid var(--cyan); padding-left: 14px; margin-bottom: 18px;
  text-shadow: 0 0 14px rgba(0,212,255,0.3);
}}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
.chart-card {{
  background: rgba(13,27,42,0.5); border: 1px solid rgba(0,212,255,0.15);
  border-radius: 12px; padding: 12px; box-shadow: 0 0 20px rgba(0,212,255,0.08);
}}
.chart-card.full {{ grid-column: 1 / -1; }}
.kpi-card {{
  position: relative; background: linear-gradient(145deg, rgba(13,27,42,0.85), rgba(20,33,61,0.45));
  border: 1px solid var(--accent); border-radius: 14px; padding: 18px 22px; overflow: hidden;
  box-shadow: 0 0 22px rgba(0,212,255,0.12), inset 0 0 30px rgba(0,0,0,0.35);
}}
.kpi-card::after {{
  content:""; position:absolute; left:0; top:0; bottom:0; width:3px;
  background:var(--accent); box-shadow:0 0 14px var(--accent);
}}
.kpi-label {{ font-size:12px; color:#7a8ba0; letter-spacing:2px; margin-bottom:10px; }}
.kpi-value {{ font-size:26px; font-weight:700; color:var(--accent);
  text-shadow:0 0 18px rgba(0,212,255,0.5); }}
.footer {{ text-align:center; color:#4a5a6e; margin-top:40px; font-size:12px; }}
</style>
</head>
<body>
<div class="header">
  <h1>江苏铁路集团 · 全景可视化大屏</h1>
  <div class="sub">运营态势 + 业财风控 · 一体化智能决策 · 示例数据仅作演示</div>
</div>
<div class="kpi-grid">{kpi_cards}</div>

<div class="section">
  <h2>① 集团全景总览</h2>
  <div class="grid">
    <div class="chart-card">{divs['network']}</div>
    <div class="chart-card">{divs['trend']}</div>
    <div class="chart-card">{divs['investment']}</div>
    <div class="chart-card">{divs['line_type']}</div>
    <div class="chart-card full">{divs['benchmark']}</div>
  </div>
</div>

<div class="section">
  <h2>② 资本开支与债务推演</h2>
  <div class="grid">
    <div class="chart-card">{divs['cashflow']}</div>
    <div class="chart-card">{divs['leverage']}</div>
    <div class="chart-card">{divs['monte_carlo']}</div>
    <div class="chart-card">{divs['tornado']}</div>
  </div>
</div>

<div class="section">
  <h2>③ 委托运输费智能核验</h2>
  <div class="grid">
    <div class="chart-card">{divs['fee_anomaly']}</div>
    <div class="chart-card">{divs['fee_structure']}</div>
    <div class="chart-card full">{divs['fee_trend']}</div>
  </div>
</div>

<div class="section">
  <h2>④ 工程业财联动审查</h2>
  <div class="grid">
    <div class="chart-card">{divs['overbudget']}</div>
    <div class="chart-card">{divs['change']}</div>
  </div>
</div>

<div class="footer">铁路集团智能经营决策平台 · 数据均为示例估算，口径以官方统计为准</div>
</body>
</html>"""
    return html


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build_html())
    print("已生成:", OUT)
    print("大小:", os.path.getsize(OUT), "bytes")
