# -*- coding: utf-8 -*-
"""铁路集团智能经营决策平台 · 主界面

五大模块（左侧导航 + 每页报告输出）：
① 集团全景大屏  ② 委托费核验  ③ 工程业财审查  ④ 债务沙盘推演  ⑤ 政策分析
"""
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src import debt_stress, fee_audit, industry, overview, policy, project_audit, report, theme

st.set_page_config(page_title="铁路集团智能经营决策平台", layout="wide",
                   page_icon="🚆")
st.markdown(theme.CSS, unsafe_allow_html=True)

PAGES = ["① 集团全景大屏", "② 委托费核验", "③ 工程业财审查", "④ 债务沙盘推演", "⑤ 政策分析", "⑥ 产业布局"]

DEFAULT_DEBT = dict(total_invest=300.0, equity_ratio=0.5, debt_rate=0.032,
                    debt_years=25, build_years=5, operate_years=25,
                    passenger=3000.0, avg_fare=45.0, opex_ratio=0.5)


def kpi_row(items):
    """渲染一行科技感 KPI 卡片。items: [(label, value, sub, color), ...]"""
    cols = st.columns(len(items))
    for col, item in zip(cols, items):
        label, value, sub, color = item
        with col:
            st.markdown(theme.kpi_card(label, value, sub, color), unsafe_allow_html=True)


def chart(fig):
    """统一套用深色主题后渲染图表。"""
    st.plotly_chart(theme.apply_plotly_theme(fig), use_container_width=True)


def risk_panel(risks):
    """风险指示灯面板。risks: [(名称, 数值, 说明, 颜色)]"""
    items = []
    for name, value, sub, color in risks:
        pulse = 'risk-pulse' if color == theme.RED else ''
        items.append(
            f'<div class="risk-item" style="--c:{color}">'
            f'<span class="risk-light {pulse}"></span>'
            f'<span class="risk-name">{name}</span>'
            f'<span class="risk-value">{value}</span>'
            f'<span class="risk-sub">{sub}</span>'
            f'</div>'
        )
    return '<div class="risk-panel">' + ''.join(items) + '</div>'


def _show_industry(name):
    """展示产业的详细业务介绍。"""
    d = industry.INDUSTRY_DETAIL[name]
    st.markdown(
        f'<div style="color:#dfe6ee;font-size:14px;line-height:1.7;margin:8px 0;">{d["简介"]}</div>',
        unsafe_allow_html=True,
    )
    biz = d["业务"]
    if isinstance(biz, list):
        st.markdown(
            f'<div style="color:#8fa3b8;font-size:13px;line-height:1.7;">'
            f'<b style="color:#00d4ff;">核心业务：</b>{" ｜ ".join(biz)}</div>',
            unsafe_allow_html=True,
        )
    else:
        for cat, items in biz.items():
            st.markdown(
                f'<div style="color:#00d4ff;font-size:13px;font-weight:600;margin:10px 0 4px;">{cat}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div style="color:#8fa3b8;font-size:13px;line-height:1.7;">{" ｜ ".join(items)}</div>',
                unsafe_allow_html=True,
            )


def report_button(label, filename, generate):
    """生成分析报告并下载。generate: callable(path) -> None"""
    if st.button(label):
        path = f"/tmp/{filename}"
        generate(path)
        with open(path, "rb") as f:
            st.download_button(
                "下载报告", f, file_name=filename, key=f"dl_{filename}",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )


def get_debt_params() -> dict:
    """读取债务参数（用户调整后存于 session_state）。"""
    return st.session_state.get("debt_params", DEFAULT_DEBT)


def gen_debt_report(path):
    """用当前债务参数生成债务推演报告。"""
    params = get_debt_params()
    df = debt_stress.build_cashflow(**params)
    gap = debt_stress.gap_analysis(df)
    report.report_debt(params, df, gap, path)


def risk_summary():
    """跨模块风险总览：汇总各风控模块关键风险指标（红黄绿分级）。"""
    gsum = debt_stress.group_summary()
    lev = gsum["资产负债率峰值"]  # 集团三条在建线峰值（约 49.1%）
    debt_df = debt_stress.build_cashflow(**DEFAULT_DEBT)
    debt_gap = debt_stress.gap_analysis(debt_df)
    fee_res = fee_audit.audit(fee_audit.generate_sample_data())
    proj_res = project_audit.audit()

    risks = [("在建线负债率峰值", f"{lev}%",
              "接近预警线 60%" if lev < 60 else "触及预警线 60%",
              theme.RED if lev >= 60 else theme.ORANGE)]
    gap = abs(debt_gap["运营期累计缺口(亿元)"])
    risks.append(("运营期债务缺口", f"{gap:.0f} 亿元", "需补贴/反哺", theme.RED))
    risks.append(("委托费核减空间", f"{fee_res['可核减金额(万元)']:,} 万元",
                  "可争取利润", theme.ORANGE))
    risks.append(("工程风险条数", f"{proj_res['风险条数合计']} 条", "需整改", theme.ORANGE))
    risks.append(("政策机会", "10 项", "5 项重点关注", theme.GREEN))
    return risks


# ---------------------------------------------------------------------------
# 开屏界面
# ---------------------------------------------------------------------------
SPLASH_CSS = """
<style>
.splash-wrap { animation: splash-fade 1.2s ease-out; }
@keyframes splash-fade { from { opacity: 0; } to { opacity: 1; } }

.splash-title {
    font-size: 50px; font-weight: 800; letter-spacing: 4px;
    text-align: center; line-height: 1.2;
    background: linear-gradient(90deg, #00d4ff, #7b2ff7, #00e676, #00d4ff);
    background-size: 300% 100%;
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: splash-gradient 6s linear infinite, splash-glow 3s ease-in-out infinite;
}
@keyframes splash-gradient { 0% { background-position: 0% 50%; } 100% { background-position: 300% 50%; } }
@keyframes splash-glow {
    0%,100% { filter: drop-shadow(0 0 18px rgba(0,212,255,0.45)); }
    50% { filter: drop-shadow(0 0 44px rgba(123,47,247,0.65)); }
}

.splash-sub {
    text-align: center; color: #7a8ba0; letter-spacing: 5px; font-size: 15px;
    margin-top: 14px; animation: splash-rise 1.5s ease-out 0.3s both;
}
@keyframes splash-rise { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }

.splash-line {
    height: 1px; margin: 26px auto;
    background: linear-gradient(90deg, transparent, rgba(0,212,255,0.6), transparent);
    animation: splash-rise 1.5s ease-out 0.5s both;
}

/* ===== 跑动高铁场景 ===== */
.train-scene {
    position: relative; height: 150px; overflow: hidden;
    margin: 6px auto; max-width: 900px;
}
.train-rail {
    position: absolute; bottom: 38px; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, transparent, rgba(0,212,255,0.8), transparent);
    box-shadow: 0 0 16px rgba(0,212,255,0.7);
}
.train-rail2 {
    position: absolute; bottom: 44px; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(0,212,255,0.35), transparent);
}
.train-runner {
    position: absolute; bottom: 30px; left: -340px;
    animation: train-run 6.5s cubic-bezier(0.4, 0, 0.2, 1) infinite;
    filter: drop-shadow(0 0 18px rgba(0,212,255,0.45));
}
@keyframes train-run {
    0% { left: -340px; }
    100% { left: 105%; }
}
/* 速度线 */
.speed-line {
    position: absolute; top: 30px; width: 90px; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(0,212,255,0.5));
    animation: speed-pass 1.6s linear infinite;
}
.speed-line:nth-child(1) { top: 28px; animation-delay: 0s; }
.speed-line:nth-child(2) { top: 52px; animation-delay: 0.4s; }
.speed-line:nth-child(3) { top: 76px; animation-delay: 0.8s; }
.speed-line:nth-child(4) { top: 100px; animation-delay: 1.2s; }
@keyframes speed-pass {
    0% { left: -100px; opacity: 0; }
    10% { opacity: 1; }
    100% { left: 110%; opacity: 0; }
}
</style>
"""

if "entered" not in st.session_state:
    st.session_state["entered"] = False

if not st.session_state["entered"]:
    st.markdown(SPLASH_CSS, unsafe_allow_html=True)
    st.markdown('<div class="splash-wrap">', unsafe_allow_html=True)
    st.markdown('<div style="height:50px"></div>', unsafe_allow_html=True)

    st.markdown('<div class="splash-title">江苏铁路集团</div>', unsafe_allow_html=True)
    st.markdown('<div class="splash-sub">智能经营决策平台 · 轨道上的江苏</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="splash-line"></div>', unsafe_allow_html=True)

    # 铁路管网图（标题独立，左侧对齐，不与开屏大标题重叠）
    st.markdown(
        '<div style="color:#00d4ff;font-size:15px;font-weight:600;'
        'letter-spacing:3px;border-left:3px solid #00d4ff;'
        'padding-left:10px;margin:2px 0 8px;">铁路管网图</div>',
        unsafe_allow_html=True,
    )
    chart(overview.jiangsu_network_figure())

    # 三大产业（点击选项卡下钻业务介绍）
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="color:#00d4ff;font-size:15px;font-weight:600;letter-spacing:2px;'
        'border-left:3px solid #00d4ff;padding-left:10px;margin:2px 0 12px;">'
        '三大产业格局 · 点击选项卡查看业务介绍</div>',
        unsafe_allow_html=True,
    )
    tab1, tab2, tab3 = st.tabs(["🚄 铁路主业", "💰 平行产业", "📦 延伸产业"])
    with tab1:
        _show_industry("铁路主业")
    with tab2:
        _show_industry("平行产业")
    with tab3:
        _show_industry("延伸产业")

    # 进入按钮
    st.markdown('<div style="height:28px"></div>', unsafe_allow_html=True)
    _, col_b, _ = st.columns([1, 1, 1])
    with col_b:
        if st.button("🚀 进入系统", key="enter_system", use_container_width=True):
            st.session_state["entered"] = True
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()


# ---------------------------------------------------------------------------
# 左侧导航 + 报告输出
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div style="color:#dfe6ee;font-size:18px;font-weight:700;letter-spacing:1px;white-space:nowrap;padding:6px 0 2px;">🚆 铁路经营决策平台</div>',
        unsafe_allow_html=True,
    )
    st.caption("运营态势 + 业财风控 · 一体化智能决策")
    st.divider()

    page = st.radio("功能导航", PAGES, label_visibility="collapsed")

    st.divider()
    st.markdown(
        '<div style="color:#00d4ff;font-size:14px;font-weight:600;letter-spacing:1px;margin:4px 0 2px;">报告输出</div>',
        unsafe_allow_html=True,
    )
    if page == "① 集团全景大屏":
        report_button("生成全景分析报告", "江苏铁路集团全景分析报告.docx",
                      lambda p: report.report_overview(overview.jiangsu_kpi_values(),
                                                       overview.js_lines_df(), p))
    elif page == "② 委托费核验":
        report_button("生成核验报告", "委托运输费核验报告.docx",
                      lambda p: report.report_fee(
                          fee_audit.audit(fee_audit.generate_sample_data()), p))
    elif page == "③ 工程业财审查":
        report_button("生成审查报告", "工程业财审查报告.docx",
                      lambda p: report.report_project(project_audit.audit(), p))
    elif page == "④ 债务沙盘推演":
        report_button("生成债务推演报告", "债务推演决策报告.docx", gen_debt_report)
    elif page == "⑤ 政策分析":
        report_button("生成政策分析报告", "铁路政策分析报告.docx",
                      lambda p: report.report_policy(p))
    else:
        report_button("生成产业布局报告", "产业布局分析报告.docx",
                      lambda p: report.report_industry(p))
    report_button("生成综合报告", "铁路集团综合决策报告.docx",
                  lambda p: report.report_all(p))

# 顶部状态栏
from datetime import datetime as _dt
st.markdown(
    f'<div style="display:flex;justify-content:space-between;align-items:center;'
    f'padding:6px 14px;border:1px solid rgba(0,212,255,0.12);border-radius:10px;'
    f'background:linear-gradient(160deg,rgba(20,34,52,0.5),rgba(12,20,32,0.4));'
    f'margin-bottom:12px;box-shadow:0 4px 12px rgba(0,0,0,0.3);">'
    f'<span style="color:#00d4ff;font-size:13px;font-weight:600;letter-spacing:1px;">'
    f'🚆 江苏铁路集团 · 智能经营决策平台</span>'
    f'<span style="color:#6b7d93;font-size:12px;">{_dt.now().strftime("%Y-%m-%d %H:%M")}</span>'
    f'</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 模块一：集团全景大屏
# ---------------------------------------------------------------------------
if page == "① 集团全景大屏":
    st.title("江苏铁路集团 · 全景可视化大屏")
    st.caption("数据标注：〔真实〕=2024年公开数据 〔估算〕=基于公开信息估算 〔模拟〕=虚拟演示数据")

    macro = overview.load_macro_data()
    jskpi = overview.jiangsu_kpi_values()

    kpi_row([
        ("铁路总里程", jskpi["铁路总里程"], "真实", theme.CYAN),
        ("高铁里程", jskpi["高铁里程"], "真实", theme.CYAN),
        ("年客运量(控股)", jskpi["年客运量(控股)"], "真实", theme.CYAN),
        ("在建项目", jskpi["在建项目"], "真实", theme.CYAN),
        ("总资产", jskpi["总资产"], "真实", theme.CYAN),
        ("资产负债率", jskpi["资产负债率"], "真实", theme.RED),
    ])

    st.subheader("集团风险驾驶舱")
    st.caption("跨模块风险总览（基于模拟数据推演 · 红=立即关注，黄=需跟进，绿=正常）")
    st.markdown(risk_panel(risk_summary()), unsafe_allow_html=True)

    # 3D 旋转木马（核心模块弧形轨迹）
    components.html("""
<style>
.carousel3d {
  perspective: 1300px; height: 340px; position: relative; margin: 8px 0;
}
.carousel3d-inner {
  position: relative; width: 100%; height: 100%;
  transform-style: preserve-3d;
  animation: carousel3d-rotate 30s linear infinite;
}
.carousel3d-card {
  position: absolute; left: 50%; top: 50%;
  width: 220px; height: 170px;
  margin: -85px 0 0 -110px;
  border-radius: 18px;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  background: linear-gradient(160deg, #182b43 0%, #0b1524 100%);
  border: 1px solid color-mix(in srgb, var(--c) 55%, transparent);
  border-top: 1px solid rgba(255,255,255,0.12);
  box-shadow: 0 0 30px rgba(0,212,255,0.20), 0 14px 34px rgba(0,0,0,0.55);
  backface-visibility: hidden;
  text-align: center;
}
.carousel3d-card::after {
  content: ""; position: absolute; bottom: -18px; left: 15%; right: 15%;
  height: 14px; border-radius: 50%;
  background: radial-gradient(ellipse, rgba(0,212,255,0.25), transparent 70%);
}
.carousel3d-card .c-icon { font-size: 38px; margin-bottom: 6px; line-height: 1; }
.carousel3d-card .c-title {
  font-size: 20px; font-weight: 700; color: var(--c);
  letter-spacing: 2px; text-shadow: 0 0 16px rgba(0,212,255,0.5);
}
.carousel3d-card .c-sub {
  font-size: 13px; color: #8fa3b8; margin-top: 7px; letter-spacing: 1px;
}
@keyframes carousel3d-rotate {
  from { transform: rotateY(0deg); }
  to { transform: rotateY(360deg); }
}
</style>
<div class="carousel3d">
  <div class="carousel3d-inner">
      <div class="carousel3d-card" style="--c:#00d4ff; transform: rotateY(0deg) translateZ(300px);"><div class="c-icon">🚄</div><div class="c-title">铁路主业</div><div class="c-sub">投资·建设·运营</div></div>
      <div class="carousel3d-card" style="--c:#7b2ff7; transform: rotateY(60deg) translateZ(300px);"><div class="c-icon">💰</div><div class="c-title">平行产业</div><div class="c-sub">大金融·土地开发</div></div>
      <div class="carousel3d-card" style="--c:#00e676; transform: rotateY(120deg) translateZ(300px);"><div class="c-icon">📦</div><div class="c-title">延伸产业</div><div class="c-sub">物流·装备·新兴</div></div>
      <div class="carousel3d-card" style="--c:#ffab00; transform: rotateY(180deg) translateZ(300px);"><div class="c-icon">🏦</div><div class="c-title">总资产</div><div class="c-sub">3,461 亿元</div></div>
      <div class="carousel3d-card" style="--c:#00d4ff; transform: rotateY(240deg) translateZ(300px);"><div class="c-icon">🛤️</div><div class="c-title">铁路里程</div><div class="c-sub">4,731 km</div></div>
      <div class="carousel3d-card" style="--c:#ff5252; transform: rotateY(300deg) translateZ(300px);"><div class="c-icon">🏗️</div><div class="c-title">在建项目</div><div class="c-sub">11 个</div></div>
  </div>
</div>
""", height=350)

    # 三大产业格局    # 三大产业格局
    st.caption("铁路主业 + 平行产业 + 延伸产业 · 多元协同发展")
    ind_cols = st.columns(3)
    for col, ind in zip(ind_cols, overview.INDUSTRIES):
        with col:
            biz = " ｜ ".join(ind["业务"])
            st.markdown(
                f'<div style="background:linear-gradient(160deg,#17293f,#0b1524);'
                f'border:1px solid {ind["颜色"]}55;border-radius:14px;padding:16px 18px;'
                f'box-shadow:0 1px 0 rgba(255,255,255,0.08) inset,'
                f'0 -2px 0 rgba(0,0,0,0.4) inset,0 8px 20px rgba(0,0,0,0.4);">'
                f'<div style="color:{ind["颜色"]};font-size:18px;font-weight:700;'
                f'letter-spacing:1px;margin-bottom:6px;">{ind["名称"]}</div>'
                f'<div style="color:#7a8ba0;font-size:12px;margin-bottom:10px;">{ind["定位"]}</div>'
                f'<div style="color:#dfe6ee;font-size:13px;line-height:1.7;">{biz}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.divider()
    left, right = st.columns([1.15, 1])
    with left:
        chart(overview.network_figure())
    with right:
        chart(overview.trend_figure())

    left2, right2 = st.columns(2)
    with left2:
        chart(overview.investment_figure())
    with right2:
        chart(overview.line_type_figure())

    st.subheader("在建 / 拟建项目")
    st.caption("〔估算〕里程/时速为公开信息，投资额为估算")
    st.dataframe(overview.project_dataframe(), use_container_width=True)

    st.subheader("省际对标")
    st.caption("〔真实+估算〕江苏及对标省为2024公开数据，其余省份为估算")
    chart(overview.benchmark_figure(macro))

# ---------------------------------------------------------------------------
# 模块二：委托运输费智能核验
# ---------------------------------------------------------------------------
elif page == "② 委托费核验":
    st.title("委托运输费智能核验")
    st.caption("〔模拟〕清算单据为虚拟演示数据 · 清算规则知识库 + 异常波动监测")

    use_sample = st.checkbox("使用内置示例数据（含植入异常项）", value=True)
    if use_sample:
        df = fee_audit.generate_sample_data()
    else:
        uploaded = st.file_uploader("上传清算单据 CSV", type=["csv"])
        if uploaded is None:
            st.info("请上传 CSV 文件，或勾选使用内置示例数据")
            st.stop()
        df = pd.read_csv(uploaded)

    res = fee_audit.audit(df)

    kpi_row([
        ("异常条数", f"{res['异常条数']} 条", "", theme.RED),
        ("红级·重复计费", f"{res['红级条数']} 条", "全额核减", theme.RED),
        ("黄级·待协商", f"{res['黄级条数']} 条", "按 50% 估算", theme.ORANGE),
        ("可核减金额", f"{res['可核减金额(万元)']:,} 万元", "谈判量化依据", theme.GREEN),
    ])

    st.info(
        f"业财联动：核减 {res['可核减金额(万元)']:,} 万元 → 直接增厚利润，"
        f"约占委托费总额 {res['委托费总额(万元)']:,} 万元的 "
        f"{res['核减占比(%)']}%"
    )

    st.divider()
    chart(fee_audit.anomaly_figure(res["异常清单"]))

    c1, c2 = st.columns(2)
    with c1:
        chart(fee_audit.structure_figure(df))
    with c2:
        chart(fee_audit.trend_by_line_figure(df))

    st.subheader("异常费用清单")
    st.dataframe(res["异常清单"], use_container_width=True)

# ---------------------------------------------------------------------------
# 模块三：工程业财联动审查
# ---------------------------------------------------------------------------
elif page == "③ 工程业财审查":
    st.title("工程业财联动审查")
    st.caption("〔模拟〕合同/投标/概算/变更为虚拟演示数据 · 风控关口前移")

    res = project_audit.audit()
    bid = res["围标检测"]

    st.subheader("风险总览")
    kpi_row([
        ("风险条数合计", f"{res['风险条数合计']} 条", "", theme.RED),
        ("疑似围标", bid["是否疑似围标"],
         "报价异常一致" if bid["是否疑似围标"] == "是" else "报价分布正常",
         theme.RED if bid["是否疑似围标"] == "是" else theme.GREEN),
        ("超概算分项",
         f"{len(res['超概算预警'][res['超概算预警']['风险等级']!='绿'])} 项",
         "超过概算阈值", theme.ORANGE),
    ])

    st.divider()
    st.subheader("围标串标特征检测（多维）")
    kpi_row([
        ("投标家数", f"{bid['投标家数']} 家", "", theme.CYAN),
        ("报价变异系数 CV", f"{bid['报价变异系数CV']:.3f}", "CV<0.03 提示高度一致", theme.CYAN),
        ("最小报价差占比", f"{bid['最小报价差占比']:.3f}", "<0.01 提示疑似围标", theme.PURPLE),
        ("风险信号数", f"{bid['风险信号数']} 个", "多维交叉检测", theme.RED),
    ])
    if bid["风险信号"] != "无":
        st.info(f"多维检测命中信号：{bid['风险信号']}")

    st.divider()
    st.subheader("排他性条款扫描")
    if len(res["排他性条款"]):
        st.dataframe(res["排他性条款"], use_container_width=True)
    else:
        st.success("未发现排他性条款")

    st.divider()
    st.subheader("超概算预警")
    chart(project_audit.overbudget_figure(res["超概算预警"]))
    st.dataframe(res["超概算预警"], use_container_width=True)

    st.divider()
    st.subheader("变更签证异常检测")
    chart(project_audit.change_figure(res["变更签证"], res["变更签证异常"]))
    if len(res["变更签证异常"]):
        st.dataframe(res["变更签证异常"], use_container_width=True)
    else:
        st.success("未发现变更金额突变")

# ---------------------------------------------------------------------------
# 模块四：资本开支与债务推演
# ---------------------------------------------------------------------------
elif page == "④ 债务沙盘推演":
    st.title("资本开支与债务推演")
    st.caption("〔模拟〕项目参数为示例假设 · 动态现金流 + 债务压力测试")

    with st.expander("参数设置", expanded=True):
        p1, p2, p3, p4 = st.columns(4)
        total_invest = p1.number_input("总投资(亿元)", 50.0, 2000.0, 300.0, 10.0)
        equity_ratio = p2.slider("资本金比例", 0.2, 0.7, 0.5, 0.05)
        debt_rate = p3.slider("债务利率(%)", 1.0, 8.0, 3.2, 0.1) / 100
        debt_years = p4.number_input("贷款期限(年)", 5, 40, 25)
        q1, q2, q3, q4 = st.columns(4)
        build_years = q1.number_input("建设期(年)", 1, 10, 5)
        operate_years = q2.number_input("运营期(年)", 10, 40, 25)
        passenger = q3.number_input("满负荷客流(万人次/年)", 100.0, 20000.0, 3000.0, 100.0)
        avg_fare = q4.number_input("平均票价(元/人次)", 5.0, 200.0, 45.0, 5.0)
        opex_ratio = st.slider("运营成本占客运收入比", 0.2, 0.9, 0.5, 0.05)

    base_params = dict(
        total_invest=total_invest, equity_ratio=equity_ratio, debt_rate=debt_rate,
        debt_years=int(debt_years), build_years=int(build_years),
        operate_years=int(operate_years), passenger=passenger, avg_fare=avg_fare,
        opex_ratio=opex_ratio,
    )
    st.session_state["debt_params"] = base_params

    df = debt_stress.build_cashflow(**base_params)
    gap = debt_stress.gap_analysis(df)

    st.subheader("风险诊断")
    kpi_row([
        ("负债率峰值", f"{df['leverage'].max()*100:.1f}%", "预警线 60%", theme.RED),
        ("运营期累计缺口", f"{gap['运营期累计缺口(亿元)']} 亿元", "需补贴/反哺", theme.ORANGE),
        ("缺口年份数", f"{gap['运营期缺口年份数']} 年", "净现金流为负", theme.ORANGE),
        ("全生命周期净现金流", f"{gap['全生命周期净现金流(亿元)']} 亿元", "含建设期投资", theme.CYAN),
    ])

    st.subheader("业财联动分析")
    st.caption("业务动因（客流/投资/票价）→ 财务后果（收入/成本/债务/缺口）的传导链")
    z1, z2 = st.columns([1.15, 1])
    with z1:
        chart(debt_stress.biz_fin_waterfall(base_params))
    with z2:
        st.dataframe(debt_stress.biz_fin_table(base_params), use_container_width=True)

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        chart(debt_stress.cashflow_figure(df))
    with c2:
        chart(debt_stress.leverage_figure(df))

    st.subheader("融资方案对比（压力测试）")
    scenarios = {
        "当前方案": base_params,
        "专项债(3.0%)": {**base_params, "debt_rate": 0.03},
        "超长期国债(2.5%)": {**base_params, "debt_rate": 0.025},
        "提高资本金(50%)": {**base_params, "equity_ratio": 0.5},
    }
    chart(debt_stress.scenario_compare(scenarios))

    st.subheader("蒙特卡洛压力测试（概率化沙盘推演）")
    st.caption("利率 ±20%、客流 ±15% 随机波动，500 次推演得到缺口概率分布")
    chart(debt_stress.monte_carlo_figure(debt_stress.monte_carlo(**base_params)))

    st.subheader("敏感性分析（龙卷风图）")
    st.caption("关键变量 ±20% 扰动，按对运营期缺口的影响幅度排序")
    chart(debt_stress.sensitivity_tornado(base_params))

    st.divider()
    st.subheader("集团多线路债务全景")
    st.caption("多条线路叠加的集团层面资产负债率走势（模拟示例）")
    gsum = debt_stress.group_summary()
    kpi_row([
        ("线路数", f"{gsum['线路数']} 条", "", theme.CYAN),
        ("总投资", f"{gsum['总投资(亿元)']:.0f} 亿元", "", theme.PURPLE),
        ("集团负债率峰值", f"{gsum['资产负债率峰值']}%", "预警线 60%", theme.RED),
        ("集团累计净现金流", f"{gsum['累计净现金流(亿元)']} 亿元", "", theme.ORANGE),
    ])
    chart(debt_stress.group_leverage_figure())

    with st.expander("查看现金流明细表"):
        st.dataframe(df, use_container_width=True)

# ---------------------------------------------------------------------------
# 模块五：政策分析
# ---------------------------------------------------------------------------
elif page == "⑤ 政策分析":
    st.title("政策分析")
    st.caption("〔真实〕政策文件为真实公开，研判为分析示例 · 政策搜集/研判/落地解读/延伸")

    st.subheader("政策影响矩阵")
    st.caption("研判核心：机会/风险 × 影响程度 × 紧迫度，一眼定位需重点关注的政策")
    c1, c2 = st.columns([1.35, 1])
    with c1:
        chart(policy.impact_matrix_figure())
    with c2:
        st.subheader("主题分布")
        st.dataframe(policy.theme_distribution(), use_container_width=True)

    st.divider()
    st.subheader("政策优先级清单")
    st.caption("按影响程度 × 紧迫度排序，分重点关注 / 跟进 / 储备三级")
    st.dataframe(policy.priority_list(), use_container_width=True)

    st.divider()
    st.subheader("政策落地责任矩阵")
    st.caption("每条政策 → 责任部门（谁去落地），实现“政策到人”")
    c1, c2 = st.columns([1.3, 1])
    with c1:
        st.dataframe(policy.responsibility_matrix(), use_container_width=True)
    with c2:
        st.subheader("部门任务量")
        st.dataframe(policy.dept_workload(), use_container_width=True)

    st.divider()
    st.subheader("铁路相关政策关键词")
    st.caption("基于政策要点与江苏影响的 TF-IDF 自动提取")
    chart(policy.keyword_figure())

    st.divider()
    st.subheader("政策文件搜集")
    st.caption("点击“原文链接”可直接跳转政府官网原文")
    st.dataframe(
        policy.policy_df(),
        column_config={"网址": st.column_config.LinkColumn("原文链接")},
        use_container_width=True,
    )

    st.divider()
    st.subheader("落地性分析解读")
    st.caption("铁路要点 → 对江苏铁路集团的影响 → 落地建议")
    st.dataframe(policy.landing_analysis(), use_container_width=True)

    st.divider()
    st.subheader("政策延伸")
    st.dataframe(policy.extension_analysis(), use_container_width=True)

# ---------------------------------------------------------------------------
# 模块六：产业布局
# ---------------------------------------------------------------------------
else:
    st.title("产业布局")
    st.caption("〔真实〕产业名称与业务结构为官网披露 ·〔模拟〕财务数字为示例演示")

    st.subheader("平行产业 · 金融投资组合")
    st.caption("〔真实〕投资项目 ·〔模拟〕投资额/市值")
    fkpi = industry.financial_kpi()
    kpi_row([
        ("投资项目数", fkpi["投资项目数"], "", theme.CYAN),
        ("总投资额", fkpi["总投资额"], "", theme.PURPLE),
        ("总市值", fkpi["总市值"], "", theme.GREEN),
        ("综合收益率", fkpi["综合收益率"], "", theme.ORANGE),
    ])
    c1, c2 = st.columns(2)
    with c1:
        chart(industry.financial_figure())
    with c2:
        chart(industry.profit_loss_figure())
    st.dataframe(industry.financial_df(), use_container_width=True)

    st.divider()
    st.subheader("平行产业 · 土地综合开发")
    st.caption("〔模拟〕投入/收益/反哺为示例测算")
    chart(industry.land_figure())
    st.dataframe(industry.land_df(), use_container_width=True)

    st.divider()
    st.subheader("延伸产业 · 多元业务营收")
    st.caption("〔模拟〕营收为示例演示")
    c1, c2 = st.columns(2)
    with c1:
        chart(industry.extension_figure())
    with c2:
        chart(industry.extension_trend_figure())
    st.dataframe(industry.extension_df(), use_container_width=True)
