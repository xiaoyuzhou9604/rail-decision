# -*- coding: utf-8 -*-
"""报告导出：每个模块生成结构化 Word 分析报告。

报告结构：标题 → 数据/参数概览 → 核心指标 → 风险/传导诊断 → 决策建议 → 口径附注。
"""
from datetime import datetime

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

DATE = datetime.now().strftime("%Y-%m-%d")
CYAN = RGBColor(0x0E, 0x6B, 0x8A)


def _set_font(run, name_ea, size, bold=False, color=None):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rPr.makeelement(qn('w:rFonts'), {})
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), name_ea)


def _title(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(p.add_run(text), '黑体', 16, bold=True, color=CYAN)
    p.paragraph_format.space_after = Pt(4)


def _subtitle(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(p.add_run(text), '楷体', 10.5, color=RGBColor(0x66, 0x66, 0x66))
    p.paragraph_format.space_after = Pt(14)


def _h1(doc, text):
    p = doc.add_paragraph()
    _set_font(p.add_run(text), '黑体', 13, bold=True, color=CYAN)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)


def _body(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(24)
    p.paragraph_format.line_spacing = 1.3
    _set_font(p.add_run(text), '宋体', 11)


def _bullet(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(24)
    p.paragraph_format.space_after = Pt(2)
    _set_font(p.add_run('• ' + text), '宋体', 11)


def _table(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light Grid Accent 1'
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ''
        _set_font(c.paragraphs[0].add_run(h), '黑体', 10.5, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            _set_font(cells[i].paragraphs[0].add_run(str(v)), '宋体', 10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _footer(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(p.add_run(text), '宋体', 9, color=RGBColor(0x99, 0x99, 0x99))
    p.paragraph_format.space_before = Pt(12)


def _new_doc(title, subtitle):
    doc = Document()
    _title(doc, title)
    _subtitle(doc, f"{subtitle}  ·  生成时间 {DATE}")
    return doc


def _save(doc, path):
    doc.save(path)
    return path


# ---------------------------------------------------------------------------
# 各模块报告
# ---------------------------------------------------------------------------
def report_overview(kpi: dict, lines_df, path: str) -> str:
    doc = _new_doc("江苏铁路集团全景分析报告", "集团全景大屏")

    _h1(doc, "一、核心经营指标")
    _table(doc, ["指标", "数值"], [[k, v] for k, v in kpi.items()])

    _h1(doc, "二、路网结构")
    type_agg = lines_df.groupby("类型")["里程(km)"].sum()
    _table(doc, ["线路类型", "里程(km)"],
           [[t, int(v)] for t, v in type_agg.items()])
    built = lines_df[lines_df["状态"] == "已建成"]
    _body(doc, f"已建成 {len(built)} 条线路，合计 "
               f"{int(built['里程(km)'].sum())} 公里；"
               f"在建/拟建 {len(lines_df) - len(built)} 条，合计 "
               f"{int(lines_df[lines_df['状态'] != '已建成']['里程(km)'].sum())} 公里。")

    _h1(doc, "三、在建/拟建项目")
    pending = lines_df[lines_df["状态"] != "已建成"]
    _table(doc, ["线路", "里程(km)", "投资(亿元)", "状态"],
           pending[["线路", "里程(km)", "投资(亿元)", "状态"]].values.tolist())

    _h1(doc, "四、三大产业格局")
    _table(doc, ["产业", "定位", "核心业务"], [
        ["铁路主业", "全省铁路投资·建设·运营", "投融资、建设、运营、委托运输"],
        ["平行产业", "大金融·土地综合开发", "京沪高铁配售、华宝基金、东兴证券、科创园"],
        ["延伸产业", "站场多经·物流·装备", "仓储物流、装备制造、站场多经、专精特新"],
    ])
    _body(doc, "集团构建铁路主业、平行产业、延伸产业三大发展格局，"
               "以平行产业（大金融、土地开发）的溢出效益反哺铁路主业，"
               "以延伸产业（物流、装备）分散单一运输经营风险。")

    _h1(doc, "五、省际对标")
    _body(doc, "江苏铁路里程 4731 公里、高铁 2594 公里，高铁里程居全国前三，"
               "面积密度居各省区之首。与广东、山东、安徽、浙江对标，"
               "江苏在路网密度上领先，但铁路总里程仍有提升空间。")

    _h1(doc, "六、决策建议")
    _bullet(doc, "对标先进省份，江苏高铁密度居全国前列，重点从“量”转向“质”，优化枢纽衔接")
    _bullet(doc, "在建/拟建项目集中，统筹建设时序，防范集中投资带来的债务压力")
    _bullet(doc, "推进沿线土地综合开发（TOD），以站城融合反哺建设运营")

    _footer(doc, "本报告由系统自动生成 · 里程为2024年公开数据，其余为示例估算")
    return _save(doc, path)


def report_debt(base_params: dict, df, gap: dict, path: str) -> str:
    from src import debt_stress
    doc = _new_doc("资本开支与债务推演决策报告", "向上防风险")

    _h1(doc, "一、项目参数")
    _table(doc, ["参数", "数值"], [
        ["总投资", f"{base_params['total_invest']:.0f} 亿元"],
        ["资本金比例", f"{base_params['equity_ratio']*100:.0f}%"],
        ["债务利率", f"{base_params['debt_rate']*100:.1f}%"],
        ["贷款期限", f"{base_params['debt_years']} 年"],
        ["建设期/运营期", f"{base_params['build_years']} / {base_params['operate_years']} 年"],
        ["满负荷客流", f"{base_params['passenger']:.0f} 万人次/年"],
        ["平均票价", f"{base_params['avg_fare']:.0f} 元/人次"],
    ])

    _h1(doc, "二、核心财务指标")
    _table(doc, ["指标", "数值"], [
        ["资产负债率峰值", f"{df['leverage'].max()*100:.1f}%"],
        ["运营期累计缺口", f"{gap['运营期累计缺口(亿元)']} 亿元"],
        ["缺口年份数", f"{gap['运营期缺口年份数']} 年"],
        ["最大单年缺口", f"{gap['最大单年缺口(亿元)']} 亿元"],
        ["全生命周期净现金流", f"{gap['全生命周期净现金流(亿元)']} 亿元"],
    ])

    _h1(doc, "三、业财传导分析")
    s = debt_stress._steady_state(base_params)
    _table(doc, ["业务动因（业）", "财务后果（财）"], [
        [f"客流 {s['客流']:.0f}万 × 票价 {s['票价']:.0f}元", f"客运收入 {s['客运收入']:.2f} 亿元/年"],
        [f"运营成本比 {s['运营成本比']*100:.0f}%", f"运营成本 {s['运营成本']:.2f} 亿元/年"],
        [f"债务利率 {s['利率']*100:.1f}%", f"年还本付息 {s['还本付息']:.2f} 亿元"],
        ["年度净现金流", f"{s['客运收入']+s['其他收入']-s['运营成本']-s['还本付息']:.2f} 亿元/年"],
    ])

    _h1(doc, "四、风险诊断")
    if df['leverage'].max() >= 0.7:
        _bullet(doc, "资产负债率峰值触及 70% 预警线，债务风险偏高")
    if gap['运营期累计缺口(亿元)'] < 0:
        _bullet(doc, f"运营期现金流持续为负，累计缺口 {abs(gap['运营期累计缺口(亿元)'])} 亿元，需外部补血")

    _h1(doc, "五、敏感性分析结论")
    _body(doc, "对总投资、债务利率、客流、票价、资本金比例、运营成本比六个关键变量"
               "做 ±20% 扰动分析：客流与票价是影响运营期缺口最敏感的变量，"
               "其次为债务利率与总投资，资本金比例与运营成本比影响相对较小。")
    _bullet(doc, "客流是最敏感变量，客流培育进度直接决定财务可持续性")
    _bullet(doc, "利率上行将显著放大缺口，应通过专项债、超长期特别国债等锁定低成本资金")

    _h1(doc, "六、蒙特卡洛压力测试")
    import numpy as np
    mc = debt_stress.monte_carlo(**base_params)
    p10, p50, p90 = np.percentile(mc["运营期缺口(亿元)"], [10, 50, 90])
    _table(doc, ["情景", "运营期缺口(亿元)"], [
        ["P10（乐观）", f"{p10:.1f}"],
        ["P50（基准）", f"{p50:.1f}"],
        ["P90（悲观）", f"{p90:.1f}"],
    ])
    _body(doc, f"在债务利率（±20%）、客流（±15%）随机波动下，运营期累计缺口"
               f"在 {p10:.0f} 亿至 {p90:.0f} 亿元区间波动。"
               f"悲观情景下缺口显著扩大，需预留充足的财务缓冲与再融资预案。")

    _h1(doc, "七、决策建议")
    _bullet(doc, "融资结构优化：提高资本金比例、优先争取专项债/超长期特别国债等低息长周期资金")
    _bullet(doc, "缺口补血：统筹政府运营补贴与沿线 TOD 土地综合开发收益反哺")
    _bullet(doc, "补贴机制设计：按绩效（客公里/准点率）而非亏损额补贴，激励降本增效")
    _bullet(doc, "动态监控：对利率与客流做压力测试（蒙特卡洛），把握融资窗口期")

    _footer(doc, "本报告由系统自动生成 · 示例参数仅作演示")
    return _save(doc, path)


def report_fee(fee_res: dict, path: str) -> str:
    doc = _new_doc("委托运输费智能核验报告", "对外争利益")

    _h1(doc, "一、核验结果总览")
    _table(doc, ["指标", "数值"], [
        ["异常条数", f"{fee_res['异常条数']} 条"],
        ["红级·重复计费", f"{fee_res['红级条数']} 条"],
        ["黄级·待协商", f"{fee_res['黄级条数']} 条"],
        ["可核减金额", f"{fee_res['可核减金额(万元)']:,} 万元"],
        ["委托费总额", f"{fee_res['委托费总额(万元)']:,} 万元"],
        ["核减占比", f"{fee_res['核减占比(%)']}%"],
    ])

    _h1(doc, "二、异常类型分布")
    anomaly = fee_res["异常清单"]
    if len(anomaly):
        dist = anomaly.groupby("异常类型")["金额(万元)"].agg(["size", "sum"])
        _table(doc, ["异常类型", "条数", "金额合计(万元)"],
               [[t, int(r["size"]), round(r["sum"], 1)]
                for t, r in dist.iterrows()])

    _h1(doc, "三、业财联动")
    _body(doc, f"核减 {fee_res['可核减金额(万元)']:,} 万元 → 直接增厚利润，"
               f"约占委托费总额的 {fee_res['核减占比(%)']}%。")

    _h1(doc, "四、异常归因分析")
    anomaly = fee_res["异常清单"]
    if len(anomaly):
        line_dist = anomaly.groupby("线路")["金额(万元)"].agg(["size", "sum"])
        _table(doc, ["线路", "异常条数", "金额合计(万元)"],
               [[t, int(r["size"]), round(r["sum"], 1)]
                for t, r in line_dist.iterrows()])
        _body(doc, "异常费用集中分布在部分线路与费用项，应重点追溯这些线路的"
                   "清算分摊逻辑，定位异常背后的业务动因，而非仅就金额谈金额。")

    _h1(doc, "五、核减分级策略")
    _bullet(doc, "红级（重复计费）：全额核减，作为清算谈判的底线项")
    _bullet(doc, "黄级（分摊系数超基准/异常波动）：按 50% 估算核减空间，逐项协商")
    _bullet(doc, "建立异常费用台账，纳入下期清算核验的比对基准，形成滚动追踪")

    _h1(doc, "六、决策建议")
    _bullet(doc, "以数据为据：将异常清单作为与受托方年度清算谈判的量化依据，变'被动买单'为'拿数据说话'")
    _bullet(doc, "核减分级推进：红级（重复计费）全额核减，黄级（超基准/异常波动）逐项协商")
    _bullet(doc, "建立长效机制：固化清算规则知识库，实现月度自动核验、异常自动预警")

    _footer(doc, "本报告由系统自动生成 · 示例清算数据仅作演示")
    return _save(doc, path)


def report_project(proj_res: dict, path: str) -> str:
    doc = _new_doc("工程业财联动审查报告", "对内控造价")

    _h1(doc, "一、风险总览")
    bid = proj_res["围标检测"]
    _table(doc, ["维度", "结论"], [
        ["风险条数合计", f"{proj_res['风险条数合计']} 条"],
        ["疑似围标", bid["是否疑似围标"]],
        ["报价变异系数 CV", f"{bid['报价变异系数CV']:.3f}"],
        ["超概算分项", f"{len(proj_res['超概算预警'][proj_res['超概算预警']['风险等级']!='绿'])} 项"],
    ])

    _h1(doc, "二、排他性条款")
    excl = proj_res["排他性条款"]
    if len(excl):
        _table(doc, ["条款", "命中关键词"],
               excl[["条款", "命中关键词"]].values.tolist())
    else:
        _body(doc, "未发现排他性条款")

    _h1(doc, "三、超概算预警")
    over = proj_res["超概算预警"]
    abnormal = over[over["风险等级"] != "绿"]
    if len(abnormal):
        _table(doc, ["分项", "概算(万元)", "实际(万元)", "超支率"],
               [[r["分项"], r["概算(万元)"], r["实际(万元)"],
                 f"{r['超支率']*100:.1f}%"] for _, r in abnormal.iterrows()])

    _h1(doc, "四、变更签证异常")
    change_abn = proj_res["变更签证异常"]
    if len(change_abn):
        _table(doc, ["标段", "变更类型", "金额(万元)"],
               change_abn[["标段", "变更类型", "金额(万元)"]].values.tolist())

    _h1(doc, "五、决策建议")
    _bullet(doc, "风控关口前移：由事后审计转向事前/事中干预，实时预警超概算与变更异常")
    _bullet(doc, "合规防线：对排他性条款、围标特征建立常态化审查，筑牢廉洁防线")
    _bullet(doc, "造价管控：对超概算分项逐项归因，压降单公里造价与未来折旧基数")

    _footer(doc, "本报告由系统自动生成 · 示例工程数据仅作演示")
    return _save(doc, path)


def report_policy(path: str) -> str:
    from src import policy
    doc = _new_doc("铁路政策分析报告", "政策分析")

    _h1(doc, "一、政策全景")
    _table(doc, ["级别", "数量"], [[k, v] for k, v in policy.level_distribution().items()])

    _h1(doc, "二、政策文件清单")
    _table(doc, ["政策名称", "机构", "年份"],
           policy.policy_df()[["政策名称", "发布机构", "年份"]].values.tolist())

    _h1(doc, "三、落地性解读")
    for p in policy.POLICIES:
        _bullet(doc, f"{p['名称']}：{p['江苏影响']}")

    _h1(doc, "四、决策建议")
    _bullet(doc, "把握'人工智能+'行动与铁路科技创新政策窗口，将AI落地业财风控场景")
    _bullet(doc, "用好铁路土地综合开发(37号文)政策，以TOD反哺建设运营")
    _bullet(doc, "抢抓长三角多层次轨道交通'四网融合'机遇，推动跨省线路投融资协调")

    _footer(doc, "本报告由系统自动生成 · 政策链接以官方发布为准")
    return _save(doc, path)


def report_all(path: str) -> str:
    """综合报告：汇总全景 + 三大业财风控。"""
    from src import debt_stress, fee_audit, overview, project_audit
    doc = _new_doc("铁路集团智能经营决策综合报告", "全景 + 业财风控")

    _h1(doc, "一、集团全景")
    kpi = overview.jiangsu_kpi_values()
    _table(doc, ["指标", "数值"], [[k, v] for k, v in kpi.items()])

    _h1(doc, "二、债务推演")
    df = debt_stress.build_cashflow()
    gap = debt_stress.gap_analysis(df)
    _table(doc, ["指标", "数值"], [
        ["资产负债率峰值", f"{df['leverage'].max()*100:.1f}%"],
        ["运营期累计缺口", f"{gap['运营期累计缺口(亿元)']} 亿元"],
    ])

    _h1(doc, "三、委托费核验")
    fee_res = fee_audit.audit(fee_audit.generate_sample_data())
    _body(doc, f"核验出异常 {fee_res['异常条数']} 条，可核减金额 "
               f"{fee_res['可核减金额(万元)']:,} 万元。")

    _h1(doc, "四、工程审查")
    proj_res = project_audit.audit()
    _body(doc, f"风险条数 {proj_res['风险条数合计']} 条，"
               f"疑似围标 {proj_res['围标检测']['是否疑似围标']}。")

    _footer(doc, "本报告由系统自动生成 · 部分数据为示例估算")
    return _save(doc, path)


def report_industry(path: str) -> str:
    """产业布局分析报告：平行产业 + 延伸产业。"""
    from src import industry
    doc = _new_doc("产业布局分析报告", "平行产业 + 延伸产业")

    _h1(doc, "一、平行产业 · 金融投资组合")
    fkpi = industry.financial_kpi()
    _table(doc, ["指标", "数值"], [[k, v] for k, v in fkpi.items()])
    fdf = industry.financial_df()
    _table(doc, ["项目", "投资(亿元)", "市值(亿元)", "收益率", "盈亏(亿元)"],
           [[r["项目"], r["投资(亿元)"], r["市值(亿元)"],
             f"{r['收益率']:.1f}%", f"{r['盈亏(亿元)']:+.1f}"]
            for _, r in fdf.iterrows()])
    _body(doc, f"金融投资组合总投资 {fkpi['总投资额']}，总市值 {fkpi['总市值']}，"
               f"综合收益率 {fkpi['综合收益率']}，整体浮盈为正，"
               f"平行产业大金融板块运行稳健。")
    _bullet(doc, "京沪高铁战略配售为核心盈利来源，收益率显著领先，是组合的压舱石")
    _bullet(doc, "东兴证券定增收益率偏低，需关注市场走势与退出时机")

    _h1(doc, "二、平行产业 · 土地综合开发")
    ldf = industry.land_df()
    _table(doc, ["项目", "投入(亿元)", "收益(亿元)", "净收益(亿元)", "投入产出比", "反哺率(%)"],
           [[r["项目"], r["投入(亿元)"], r["收益(亿元)"], r["净收益(亿元)"],
             f"{r['投入产出比']:.2f}", f"{r['反哺率(%)']}"]
            for _, r in ldf.iterrows()])
    _body(doc, "土地综合开发项目投入产出比均高于 1.5，反哺率在 22% 以上，"
               "是铁路主业运营补亏的重要资金来源。")
    _bullet(doc, "TOD 综合开发反哺能力显著，建议加大优质站点周边土地收储与综合开发力度")

    _h1(doc, "三、延伸产业 · 多元业务营收")
    edf = industry.extension_df()
    _table(doc, ["业务", "营收(亿元)", "占比"],
           [[r["业务"], r["营收(亿元)"], f"{r['占比']:.1f}%"]
            for _, r in edf.iterrows()])
    _body(doc, f"延伸产业总营收 {edf['营收(亿元)'].sum():.0f} 亿元，"
               f"其中仓储物流占比最高（{edf.iloc[0]['占比']:.1f}%），"
               f"多元业务布局有效分散了单一铁路运输的经营风险。")

    _h1(doc, "四、决策建议")
    _bullet(doc, "金融投资：聚焦高收益率项目，动态优化投资组合，把握证券资产退出时机")
    _bullet(doc, "土地开发：加大 TOD 与站城融合力度，以综合开发收益持续反哺铁路主业")
    _bullet(doc, "延伸产业：培育仓储物流、装备制造等增长极，提升多元业务营收占比")

    _footer(doc, "本报告由系统自动生成 · 产业名称为真实，财务数字为示例模拟")
    return _save(doc, path)
