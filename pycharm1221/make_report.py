# -*- coding: utf-8 -*-
"""生成课程综合设计报告 docx。

读取 results/experiment_all_result.csv 汇总结果，嵌入对比图表与汇总表，
输出《算法设计与分析综合设计实验报告.docx》。
"""

import pandas as pd
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = Path(__file__).resolve().parent
RES_DIR = BASE / "results"
FIG_DIR = BASE / "figures"
OUT = BASE / "算法设计与分析综合设计实验报告.docx"

# ---------- 样式工具 ----------

def set_run_font(run, cn="宋体", en="Times New Roman", size=12, bold=False, color=None):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)


def add_body(doc, text, size=12, bold=False, align=None, indent=True, cn="宋体",
             space_after=6, line=1.5):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(24)
    r = p.add_run(text)
    set_run_font(r, cn=cn, size=size, bold=bold)
    return p


def add_heading(doc, text, level=1):
    sizes = {1: 15, 2: 13, 3: 12}
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r, cn="黑体", en="Arial", size=sizes.get(level, 12), bold=True)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    set_run_font(r, cn="宋体", size=10.5, bold=True)
    return p


def shade_cell(cell, fill="D9E2F3"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def add_table(doc, headers, rows, widths=None, header_fill="D9E2F3", font_size=10.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for j, h in enumerate(headers):
        hdr[j].text = ""
        p = hdr[j].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(str(h))
        set_run_font(r, cn="黑体", size=font_size, bold=True)
        shade_cell(hdr[j], header_fill)
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""
            p = cells[j].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(v))
            set_run_font(r, cn="宋体", size=font_size)
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    return t


def add_image(doc, path, width=15.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Cm(width))


# ---------- 读取结果 ----------

df = pd.read_csv(RES_DIR / "experiment_all_result.csv")
df["alpha"] = df["alpha"].astype(float)
real = df[~df.dataset_name.str.startswith("synth")]
synth = df[df.dataset_name.str.startswith("synth")].copy()
synth["N"] = synth["dataset_name"].str.extract(r"N(\d+)").astype(int)

doc = Document()

# 页面设置
sec = doc.sections[0]
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.8)
sec.right_margin = Cm(2.8)

# 正文默认字体
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# ---------- 封面 ----------

for _ in range(2):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("陕西师范大学《算法设计与分析》")
set_run_font(r, cn="黑体", size=22, bold=True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("综合设计实验报告")
set_run_font(r, cn="黑体", size=22, bold=True)
for _ in range(3):
    doc.add_paragraph()

cover_rows = [
    ("题　　目", "社会网络中面向技能的团队形成问题——加权集合覆盖的\n贪心、分支限界与模拟退火求解"),
    ("专　　业", "计算机科学与技术"),
    ("班　　级", "【填写班级】"),
    ("组长姓名", "关思琪"),
    ("成员列表", "项东杰、王艺涵"),
    ("提交日期", "2026 年 12 月"),
]
t = doc.add_table(rows=0, cols=2)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for k, v in cover_rows:
    cells = t.add_row().cells
    cells[0].width = Cm(3.5)
    cells[1].width = Cm(10.5)
    cells[0].text = ""
    p0 = cells[0].paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r0 = p0.add_run(k)
    set_run_font(r0, cn="黑体", size=13, bold=True)
    cells[1].text = ""
    p1 = cells[1].paragraphs[0]
    r1 = p1.add_run(v)
    set_run_font(r1, cn="宋体", size=13)

doc.add_page_break()

# ---------- 摘要 ----------

add_heading(doc, "摘　要", 1)
abstract = (
    "本文研究社会网络中面向技能的团队形成问题：从候选人池中选出若干成员组成团队，"
    "使其技能并集覆盖给定的目标技能集合，并使团队总成本最小。问题可归约为加权集合覆盖，"
    "属于 NP-hard 组合优化问题。本文以团队人员成本为唯一优化目标，技能覆盖作为硬约束，"
    "建立单目标 0-1 整数规划模型；针对模型设计三类算法：加权贪心按“单位成本覆盖的稀有度"
    "加权收益”逐步选人，分支限界在小规模实例上深度优先搜索并以成本与下界剪枝求精确最优解，"
    "模拟退火以贪心可行解为初始解，通过删除、替换、追加邻域动作在可行域附近继续优化。"
    "实验在 UMP、IMDB、ACM、DBLP 四个公开基准数据集上扫描目标技能比例 α=0.1~1.0，"
    "并在 N=1000~10000 的合成数据集上考察规模扩展性。结果表明：加权贪心运行最快，"
    "在千余人规模实例上单次耗时不超过 0.6 秒；模拟退火成本与贪心接近，求解时间随规模近似"
    "线性增长；分支限界在最小规模的 UMP 上求得精确最优解，可作为近似算法的成本比基准。"
    "全部 290 组实例的目标技能覆盖率均为 100%。"
)
add_body(doc, abstract)
p = doc.add_paragraph()
r = p.add_run("关键词：")
set_run_font(r, cn="黑体", size=12, bold=True)
r = p.add_run("团队形成；加权集合覆盖；加权贪心；分支限界；模拟退火；NP-hard")
set_run_font(r, cn="宋体", size=12)

doc.add_page_break()

# ---------- 目录（手写） ----------

add_heading(doc, "目　录", 1)
toc = [
    "1　问题背景与问题描述",
    "2　模型假设",
    "3　定义与符号说明",
    "4　数据集与预处理",
    "5　模型构建",
    "6　算法设计与复杂性分析",
    "7　实验设计",
    "8　实验结果与分析",
    "9　结论",
    "10　分工协作",
    "参考文献",
    "附录 A　项目文件清单",
]
for item in toc:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(item)
    set_run_font(r, cn="宋体", size=12)

doc.add_page_break()

# ---------- 1 问题背景与问题描述 ----------

add_heading(doc, "1　问题背景与问题描述", 1)

add_heading(doc, "1.1　问题背景", 2)
add_body(doc,
    "团队形成（Team Formation）是专家推荐、项目组队、人才匹配等场景中的典型组合优化问题。"
    "在科研立项、软件开发、竞赛组队等任务中，组织者需要从一批掌握不同技能的候选人中选出"
    "一支规模合适、技能互补的团队，完成任务所需的全部技能，同时控制投入的人员成本。"
    "随着候选人数增长，可行团队组合数量呈指数级上升，依靠人工挑选难以在成本与覆盖之间取得"
    "最优平衡，需要借助系统的优化算法求解。")
add_body(doc,
    "团队形成问题与集合覆盖问题同构：每名候选人掌握若干技能，相当于一个携带技能集合的元素，"
    "任务要求的技能相当于需要被覆盖的对象。由于集合覆盖是经典的 NP-hard 问题，大规模实例上"
    "通常采用贪心构造、分支限界精确求解与启发式搜索等方法分别处理不同规模的实例。")

add_heading(doc, "1.2　问题描述", 2)
add_body(doc,
    "给定候选人集合 C = {c₁, c₂, …, c_N}，每名候选人 c_i 掌握技能集合 S_i；"
    "给定任务所需的目标技能集合 R。要求选出团队 T ⊆ C，使团队成员技能并集覆盖 R，"
    "即 ∪_{i∈T} S_i ⊇ R，并使团队总成本 f(T) = Σ_{i∈T} cost_i 最小。")
add_body(doc,
    "本文只优化人员成本这一个目标：技能覆盖是必须满足的硬约束，模型中不存在沟通代价、"
    "地理距离、工期约束等其他优化目标，也不处理多目标权衡。")

add_heading(doc, "1.3　实际案例", 2)
add_body(doc,
    "以高校创新创业项目组队为例：某软件开发项目需要机器学习、后端开发、前端开发、软件测试、"
    "界面设计五类技能，候选人池共 87 人（对应 UMP 数据集），每人掌握其中若干技能。"
    "表 1 给出四位候选人的技能样例。需要在覆盖全部五类目标技能的前提下，选出总成本最低的"
    "一支团队；掌握技能越多的候选人单人成本越高，因此需要在“少选人”和“选便宜的人”之间权衡。")

add_caption(doc, "表 1　候选人技能样例（UMP 数据集节选）")
add_table(doc,
    ["候选人", "掌握技能", "技能数 k_i", "个人成本 cost_i"],
    [
        ["候选人甲", "机器学习；软件测试；数据挖掘", "3", "2.414"],
        ["候选人乙", "后端开发；数据库；分布式系统", "3", "2.414"],
        ["候选人丙", "前端开发；界面设计", "2", "2.000"],
        ["候选人丁", "机器学习；后端开发；前端开发；软件测试", "4", "2.732"],
    ],
    widths=[3.0, 6.5, 2.5, 3.0])
add_body(doc,
    "该案例对应本文的标准算例：候选人集合与目标技能集合确定后，三类算法在同一实例上求解，"
    "比较团队总成本、团队人数与运行时间。", space_after=4)

# ---------- 2 模型假设 ----------

add_heading(doc, "2　模型假设", 1)
assumptions = [
    "（1）候选人技能信息完备准确，不区分技能等级与熟练度，掌握某项技能即视为可满足该项需求。",
    "（2）每项技能只需一名成员掌握即可满足，不要求多人共同承担同一项技能。",
    "（3）成员之间不计协作成本，不考虑沟通成本、地理距离与工期约束，本文只优化人员成本。",
    "（4）个人成本只由掌握的技能数量决定；同一候选人至多入选一次，技能为空的记录在预处理阶段剔除。",
]
for a in assumptions:
    add_body(doc, a, indent=False)

# ---------- 3 符号说明 ----------

add_heading(doc, "3　定义与符号说明", 1)
add_caption(doc, "表 2　符号说明")
add_table(doc,
    ["符号", "说明"],
    [
        ["C", "候选人集合"],
        ["N", "候选人数量"],
        ["c_i / S_i", "第 i 名候选人及其掌握的技能集合"],
        ["k_i", "候选人掌握的技能数量，k_i = |S_i|"],
        ["cost_i", "候选人的个人成本，由式（2）计算"],
        ["S_all", "数据集中全部去重技能构成的集合"],
        ["R", "目标技能集合"],
        ["α", "目标技能比例，取 0.1 至 1.0"],
        ["x_i", "决策变量，1 表示选入团队，0 表示不选"],
        ["T / f(T)", "入选团队及其总成本"],
    ],
    widths=[3.5, 11.5])

# ---------- 4 数据集与预处理 ----------

add_heading(doc, "4　数据集与预处理", 1)

add_heading(doc, "4.1　数据集概况", 2)
add_body(doc,
    "实验采用两类测试实例。第一类为四个公开团队形成基准数据集 UMP、IMDB、ACM、DBLP，"
    "原始格式为每行一条“候选人 = 技能列表”记录，用于检验算法在真实人员—技能分布下的表现；"
    "第二类为程序随机生成的合成数据集，规模 N = 1000, 2000, …, 10000，用于分析算法随"
    "候选人数增长的扩展性。真实数据集清洗后候选人数固定，不做样本扩充；合成数据集独立生成，"
    "不是真实数据集的扩充。四个真实数据集的规模与结构见表 3。")

add_caption(doc, "表 3　四个真实数据集的规模与结构")
real_stat = real.groupby("dataset_name").agg(N=("N", "first")).reset_index()
skill_cnt = {"UMP": 141, "IMDB": 28, "ACM": 5269, "DBLP": 3887}
rows = []
for ds in ["UMP", "IMDB", "ACM", "DBLP"]:
    n = int(real[real.dataset_name == ds]["N"].iloc[0])
    rows.append([ds, n, skill_cnt[ds], round(skill_cnt[ds] / n, 2)])
add_table(doc, ["数据集", "候选人数", "去重技能数", "技能数/候选人数"], rows,
          widths=[3.0, 3.0, 3.5, 3.5])
add_body(doc,
    "原始基准数据来源于团队形成公开研究与对应开源仓库（见参考文献 [1][2][4]）；"
    "IMDB 技能池仅有二十余项技能，α 较小时可抽取的目标技能很少，这是数据集本身的固有局限，"
    "并非数据缺失。", space_after=4)

add_heading(doc, "4.2　数据清洗", 2)
add_body(doc,
    "预处理由固定脚本完成，流程为：按等号切分记录；技能名去除首尾空格、压缩内部空格并统一"
    "转为小写；同一候选人内部重复技能去重；同一编号的多条记录合并技能集合（ACM 原始 3856 条"
    "记录中有 154 条重复编号，合并后为 3702 名候选人）；剔除技能为空的记录，并固定候选人与"
    "技能的输出顺序。清洗产物为 clean_UMP、clean_IMDB、clean_ACM、clean_DBLP 四个 CSV，"
    "列为候选人编号、技能数量 k、技能列表；成本不在文件中存储，由式（2）即时计算。")

add_heading(doc, "4.3　目标技能集合的构造", 2)
add_body(doc,
    "原始数据集未规定具体任务，参照团队形成问题的常用评估方式，从数据集自身技能池中按比例"
    "抽取目标技能集合 R：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("| R | = ⌊ α · |S_all| ⌋　　（1）")
set_run_font(r, cn="宋体", size=12, bold=True)
add_body(doc,
    "α 取 0.1 至 1.0 共十档，α = 1.0 时 R = S_all。抽样为无放回随机，种子固定为 42；"
    "每个实例的 R 只生成一次并保存于 targets.csv，同一实例上所有算法共用同一个 R，保证对比公平。")

add_heading(doc, "4.4　候选人成本", 2)
add_body(doc, "个人成本由技能数量派生：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("cost_i = 1 + √(k_i − 1)　　（2）")
set_run_font(r, cn="宋体", size=12, bold=True)
add_body(doc,
    "常数项 1 为基础雇佣成本，保证每人成本不低于 1；平方根项使多技能成员的成本增量边际递减，"
    "避免通才成本主导团队总成本。表 4 为整数技能数量上的取值。")
add_caption(doc, "表 4　成本函数在整数技能数量上的取值")
add_table(doc,
    ["技能数量 k_i", "1", "2", "3", "4", "5", "6", "7"],
    [["个人成本 cost_i", "1.000", "2.000", "2.414", "2.732", "3.000", "3.236", "3.449"]],
    widths=[3.2, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7])

add_heading(doc, "4.5　合成数据集的生成", 2)
add_body(doc,
    "为补齐连续规模梯度，独立编写随机生成脚本产出合成数据集，生成规则为：")
synth_rules = [
    "（1）技能池规模 M 随 N 线性增长并设置上限 2000：N=1000 时约 1369 项技能，N≥8000 时为 2000 项；",
    "（2）逐人生成候选人：掌握技能数 k 在 {3, 4, …, 8} 中抽取，人均约 5.5 项，贴近真实数据集人均 3.6~6.2 项的分布，再从技能池无放回抽取 k 个技能；",
    "（3）目标技能集合按 α=0.1~1.0 从技能池无放回抽样，|R|=⌊α·M⌋，抽样种子固定为 100，写入 targets_synth.csv。",
]
for s in synth_rules:
    add_body(doc, s, indent=False)
add_body(doc,
    "合成集与真实集使用相同的成本口径与结果字段，仅在数据来源与规模上不同；正式实验统一使用"
    "已生成好的 CSV，生成脚本仅用于说明过程与复现。")

# ---------- 5 模型构建 ----------

add_heading(doc, "5　模型构建", 1)

add_heading(doc, "5.1　单目标整数规划模型", 2)
add_body(doc, "以团队总成本为唯一目标，建立 0-1 整数规划模型：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("min　f(T) = Σ cost_i · x_i　　（3）")
set_run_font(r, cn="宋体", size=12, bold=True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("s.t.　∪_{i∈T} S_i ⊇ R,　x_i ∈ {0, 1}　　（4）")
set_run_font(r, cn="宋体", size=12, bold=True)
add_body(doc,
    "式（3）为目标函数，式（4）为覆盖约束与决策变量约束。模型只有一个优化目标，覆盖以约束"
    "形式出现；只要 R 被全体候选人技能并集覆盖，取 T = C 即为可行解。")

add_heading(doc, "5.2　模型性质与归约", 2)
add_body(doc,
    "将每项目标技能 s∈R 看作元素，每名候选人 i 看作携带元素集合 S_i∩R、权重为 cost_i 的"
    "集合，则模型恰好构成加权集合覆盖问题：选择若干集合覆盖全部元素并使权重之和最小。"
    "因此本问题继承加权集合覆盖的 NP-hard 性质：候选人数达到数千时，精确求解在最坏情况下"
    "不再可行，需要按规模选择精确算法或近似、启发式算法。")

# ---------- 6 算法设计 ----------

add_heading(doc, "6　算法设计与复杂性分析", 1)
add_body(doc,
    "三类算法共用同一输入（候选人集合、目标集合 R、成本函数）与同一输出（团队、总成本、"
    "运行时间、覆盖率），便于在同一实例上横向比较。")

add_heading(doc, "6.1　加权贪心", 2)
add_body(doc,
    "基本集合覆盖贪心每轮取新增覆盖最多的候选人，只看覆盖项数，对技能稀缺程度不敏感。"
    "加权贪心在此基础上引入两处改进：")
add_body(doc,
    "（1）技能稀有度加权：设 n_s 为掌握技能 s 的候选人数，定义技能权重 w_s = 1 / n_s；"
    "越稀缺的技能越难被他人顺带覆盖，应优先拿下。", indent=False)
add_body(doc,
    "（2）性价比准则：对当前未覆盖集合 U，候选人 i 的加权增益为 "
    "G_i(U) = Σ_{s∈S_i∩U} w_s，打分为 score_i = G_i(U) / cost_i，每轮选取 score_i 最大者"
    "加入团队，并将其掌握的技能从 U 中删去，重复至 U 为空。平手时依次比较原始新增覆盖数、"
    "成本与编号，保证同一实例上的选择唯一、结果可复现。", indent=False)
add_body(doc,
    "实现上使用“技能 → 候选人”倒排索引维护增量增益：某人选中后，只更新其新覆盖技能的"
    "持有者，不必每轮重算集合交。设 n 为候选人数、|T| 为团队人数，总时间复杂度为 "
    "O(|T|·n + Σ|S_i|)，空间复杂度同阶。加权贪心不保证最优，其与精确解、模拟退火的差距"
    "在第 8 章给出。")

add_heading(doc, "6.2　分支限界", 2)
add_body(doc,
    "分支限界用于小规模实例求精确最优解，作为近似算法的成本比基准。搜索过程为：先用加权"
    "贪心得到一个可行初始上界；深度优先搜索，每步挑选覆盖候选人最少的未覆盖技能 s，在覆盖 s "
    "的候选人上分支（任一可行团队必含 s 的至少一名覆盖者，因此不遗漏可行解）。")
add_body(doc, "两条剪枝规则：")
bb_rules = [
    "（1）当前累计成本不小于已知最优成本，剪去该分支；",
    "（2）当前成本加上剩余下界不小于已知最优成本，剪去该分支。",
]
for x in bb_rules:
    add_body(doc, x, indent=False)
add_body(doc,
    "剩余下界取：对每个未覆盖技能取其覆盖者中的最低成本，再在技能之间取最大值。任何可行团队"
    "至少要为该技能付出这一份成本，因此该下界可采纳（admissible），不会漏掉最优解。"
    "算法设置单实例时间上限 60 秒，超时停止搜索，返回当前最优解并标注为截断解，截断解不参与"
    "最优成本比计算。分支限界最坏复杂度为指数级 O(2^N)，本文仅在规模最小的 UMP 数据集上运行。")

add_heading(doc, "6.3　模拟退火", 2)
add_body(doc,
    "模拟退火为启发式算法，先用贪心规则（覆盖增益 / 成本之比）构造可行初始解，再在其附近"
    "继续搜索。邻域动作包括：删除一名成员、替换（swap）一名成员、追加一名未入选候选人。"
    "不可行状态以罚项评价：score(T) = f(T) + P·Δ(T)，其中 P=100 为罚项系数，Δ(T) 为未覆盖"
    "的目标技能数；搜索过程中保留成本最低的全覆盖可行解。")
add_body(doc,
    "接受准则：新状态更优则直接接受；否则以 exp(−Δf / T_k) 的概率接受，以避免陷入局部最优。"
    "固定参数为：初始温度 T₀=10，终止温度 10⁻³，降温系数 0.95，每温度迭代 200 次，"
    "罚项系数 P=100，随机种子 42。设迭代次数为 I、候选人数为 N，单次求解复杂度为 O(I·N)；"
    "参数固定后重复运行结果一致。")

add_heading(doc, "6.4　算法对比安排", 2)
add_caption(doc, "表 5　三类算法的复杂度与适用范围")
add_table(doc,
    ["算法", "时间复杂度", "适用数据集", "作用"],
    [
        ["加权贪心", "O(|T|·N + Σ|S_i|)", "UMP、IMDB、ACM、DBLP、合成集", "快速构造可行解"],
        ["分支限界", "指数级，最坏 O(2^N)", "UMP", "精确最优解与成本比基准"],
        ["模拟退火", "O(I·N)", "UMP、IMDB、ACM、DBLP、合成集", "在可行解基础上继续降成本"],
    ],
    widths=[2.4, 3.6, 4.6, 3.4])
add_body(doc,
    "注：I 为模拟退火迭代次数。分支限界未超时的实例上，以其最优成本计算另外两个算法的成本比；"
    "超时或截断实例不提供精确基准。", space_after=4)

# ---------- 7 实验设计 ----------

add_heading(doc, "7　实验设计", 1)
add_body(doc,
    "每个实例记录五项指标：团队总成本 f(T)、团队人数 |T|、运行时间（秒）、覆盖率（已覆盖"
    "目标技能数占 |R| 的比例）、成本比（近似算法成本与可得最优成本之比，仅在分支限界可运行"
    "实例上计算）。")
add_body(doc,
    "同一（数据集, α）实例上，三类算法使用完全相同的候选人集合与目标集合，结果统一汇总到"
    "一份结果表，再按数据集与 α 分组统计。结果表字段依次为：数据集名称、α、随机种子、"
    "候选人数、目标技能数、算法名、总成本、入选人数、运行时间（秒）、覆盖率、是否全覆盖。"
    "各算法按同一字段输出结果行，按数据集与 α 合并后进行横向对比。")
add_caption(doc, "表 6　统一结果表字段")
add_table(doc,
    ["字段", "含义"],
    [
        ["dataset_name", "数据集名称（UMP / IMDB / ACM / DBLP / synth_N…）"],
        ["alpha", "目标技能比例（0.1 ~ 1.0）"],
        ["seed", "随机种子，固定为 42（合成集目标抽样种子 100）"],
        ["N", "候选人数"],
        ["n_target", "目标技能数 |R|"],
        ["algorithm_name", "算法名：加权贪心 / 分支限界 / 模拟退火"],
        ["total_cost", "团队总成本 f(T)"],
        ["select_person_cnt", "入选人数 |T|"],
        ["run_time_s", "运行时间（秒）"],
        ["coverage_rate", "覆盖率（已覆盖目标技能数 / |R|）"],
        ["is_cover_all", "是否全覆盖（1 = 全覆盖，0 = 未全覆盖）"],
    ],
    widths=[3.8, 11.2])

# ---------- 8 实验结果与分析 ----------

add_heading(doc, "8　实验结果与分析", 1)

add_heading(doc, "8.1　真实数据集总体结果", 2)
add_body(doc,
    "四个真实数据集各扫描 α=0.1~1.0 共十档，加权贪心与模拟退火在四个数据集上全部运行，"
    "分支限界仅在 UMP 上运行。表 7 为按数据集与算法汇总的平均结果。")

add_caption(doc, "表 7　真实数据集各算法汇总结果（10 档 α 平均）")
summary_rows = []
for ds in ["UMP", "IMDB", "ACM", "DBLP"]:
    for algo in ["分支限界", "加权贪心", "模拟退火"]:
        q = real[(real.dataset_name == ds) & (real.algorithm_name == algo)]
        if len(q) == 0:
            continue
        summary_rows.append([
            ds, algo, len(q),
            f"{q.total_cost.mean():.2f}",
            f"{q.select_person_cnt.mean():.1f}",
            f"{q.run_time_s.mean():.4f}",
            f"{q.run_time_s.max():.4f}",
            f"{q.coverage_rate.min():.2f}",
        ])
add_table(doc,
    ["数据集", "算法", "实例数", "平均成本", "平均人数", "平均耗时(s)", "最大耗时(s)", "最低覆盖率"],
    summary_rows,
    widths=[1.8, 2.0, 1.5, 2.0, 1.8, 2.2, 2.2, 1.8], font_size=9.5)

add_image(doc, FIG_DIR / "fig_real_cost.png", width=15.5)
add_caption(doc, "图 1　真实数据集各算法团队总成本随 α 变化")

add_body(doc,
    "从成本趋势看，三类算法的团队总成本随 α 增大而上升：目标技能越多，需要纳入的成员越多，"
    "成本随之增长。在 UMP 上，加权贪心与模拟退火求得的成本与分支限界最优解完全一致；"
    "在 ACM、DBLP 等较大数据集上，模拟退火成本与加权贪心接近，多数实例略高于贪心，"
    "差距随 α 增大略有扩大。")

add_heading(doc, "8.2　运行时间对比", 2)
add_image(doc, FIG_DIR / "fig_real_time.png", width=15.5)
add_caption(doc, "图 2　真实数据集各算法运行时间随 α 变化")
add_body(doc,
    "运行时间上，加权贪心最快：DBLP（5641 人）单次运行不超过 0.54 秒，ACM（3702 人）"
    "不超过 0.44 秒，UMP 与 IMDB 均在毫秒级。模拟退火因包含多轮温度迭代，单次耗时高于贪心，"
    "DBLP 最大约 2.58 秒、ACM 最大约 1.74 秒。分支限界在 UMP 上平均耗时约 0.0024 秒，"
    "未出现超时截断；其指数级复杂度决定了它不能直接用于千人以上规模的实例。")

add_heading(doc, "8.3　小规模基准与成本比", 2)
add_body(doc,
    "分支限界在 UMP 的十档 α 实例上均求得精确最优解，以此为基准计算另外两类算法的成本比。"
    "表 8 给出 UMP 各 α 下三类算法的成本与成本比。")

ump = real[real.dataset_name == "UMP"].copy()
opt = ump[ump.algorithm_name == "分支限界"].set_index("alpha")["total_cost"]
ump_rows = []
for alpha in sorted(ump.alpha.unique()):
    o = opt[alpha]
    g = ump[(ump.alpha == alpha) & (ump.algorithm_name == "加权贪心")].total_cost.iloc[0]
    s = ump[(ump.alpha == alpha) & (ump.algorithm_name == "模拟退火")].total_cost.iloc[0]
    ump_rows.append([f"{alpha:.1f}", f"{o:.2f}", f"{g:.2f}", f"{g/o:.3f}",
                     f"{s:.2f}", f"{s/o:.3f}"])
add_caption(doc, "表 8　UMP 实例上的成本比（分支限界为最优基准）")
add_table(doc,
    ["α", "最优成本(BB)", "贪心成本", "贪心成本比", "退火成本", "退火成本比"],
    ump_rows, widths=[1.6, 2.6, 2.4, 2.4, 2.4, 2.4])
add_image(doc, FIG_DIR / "fig_approx_ratio.png", width=12.5)
add_caption(doc, "图 3　UMP 实例上近似算法的成本比")
add_body(doc,
    "在 UMP 这一小规模数据集上，加权贪心与模拟退火的成本比均为 1.000，即达到了分支限界"
    "求得的最优成本。需要说明的是，受分支限界指数级复杂度限制，精确基准仅能在 UMP 上获得；"
    "IMDB、ACM、DBLP 规模较大，未提供精确最优解，其成本比较仅在贪心与退火之间进行。")

add_heading(doc, "8.4　合成数据集规模扩展性", 2)
add_body(doc,
    "为考察算法随候选人数增长的扩展性，在 N=1000~10000 的合成数据集上扫描 α=0.1~1.0，"
    "加权贪心与模拟退火各完成 100 组实例。图 4 为 10 档 α 平均后的成本与运行时间随 N 的变化。")
add_image(doc, FIG_DIR / "fig_synth_scalability.png", width=15.5)
add_caption(doc, "图 4　合成数据集成本与运行时间随规模 N 的变化")

add_caption(doc, "表 9　合成数据集各规模平均结果（10 档 α 平均）")
synth_rows = []
for n in [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000]:
    for algo in ["加权贪心", "模拟退火"]:
        q = synth[(synth.N == n) & (synth.algorithm_name == algo)]
        synth_rows.append([
            n, algo, f"{q.total_cost.mean():.2f}",
            f"{q.select_person_cnt.mean():.1f}",
            f"{q.run_time_s.mean():.4f}", f"{q.run_time_s.max():.4f}",
        ])
add_table(doc,
    ["N", "算法", "平均成本", "平均人数", "平均耗时(s)", "最大耗时(s)"],
    synth_rows, widths=[1.8, 2.2, 2.4, 2.2, 2.6, 2.6], font_size=9.5)

add_body(doc,
    "运行时间随 N 增长近似线性上升：加权贪心在 N=10000 时平均约 0.45 秒，模拟退火约 1.79 秒，"
    "最大单次不超过 3.01 秒。成本方面，合成集技能池规模上限为 2000，随候选人数增加，技能重复"
    "度上升、可选择的便宜成员增多，因此平均团队成本在 N 增大后略有下降；模拟退火成本在各规模"
    "上均略高于加权贪心，平均差距约 1.5%~4.4%。")

add_heading(doc, "8.5　结果讨论", 2)
disc = [
    "（1）算法选择：加权贪心实现简单、运行最快，适合作为大规模实例的快速构造方法；模拟退火在贪心初始解上进一步搜索，成本与贪心接近，适合对解质量有更高要求且可承受数秒耗时的场景；分支限界仅适合小规模实例，用于提供精确基准。",
    "（2）覆盖率：全部 290 组实例（真实 90 组、合成 200 组）目标技能覆盖率均为 100%，三类算法均能给出满足覆盖约束的可行团队。",
    "（3）数据集局限：IMDB 技能池仅有二十余项技能，α=0.1 时目标技能很少，成本绝对值偏小；其结果反映窄技能池下的组队情况，不宜与宽技能池数据集直接比较成本绝对值。",
    "（4）近似比局限：受分支限界复杂度限制，精确最优基准仅在 UMP 上获得；更大规模实例上缺少精确解，本文只比较两类近似、启发式算法之间的成本差距，未给出全局近似比。",
]
for d in disc:
    add_body(doc, d, indent=False)

# ---------- 9 结论 ----------

add_heading(doc, "9　结论", 1)
add_body(doc,
    "本文围绕社会网络中面向技能的团队形成问题，建立了以人员成本为唯一目标的 0-1 整数规划"
    "模型，并归约为加权集合覆盖问题。针对模型设计并实现了加权贪心、分支限界、模拟退火三类"
    "算法：加权贪心以稀有度加权收益与成本之比选人，分支限界通过成本与下界剪枝在小规模实例上"
    "求精确最优解，模拟退火在贪心可行解附近通过邻域搜索继续优化成本。")
add_body(doc,
    "在四个公开基准数据集与十档规模的合成数据集上的实验表明：三类算法均可 100% 覆盖目标技能；"
    "加权贪心运行最快，千人规模实例单次耗时在毫秒至亚秒级；模拟退火成本与贪心接近，耗时随规模"
    "近似线性增长；分支限界在最小规模数据集上求得最优解，可作为近似算法的基准。后续工作可在"
    "大规模实例上引入更强的下界与松弛方法，以缩小启发式解与最优解之间的差距。")

# ---------- 10 分工协作 ----------

add_heading(doc, "10　分工协作", 1)
add_body(doc,
    "小组共三人，按算法模块与文档任务分工，所有算法读取统一的清洗后数据与目标技能文件，"
    "成本公式 cost_i=1+√(k_i−1) 与结果字段保持一致，最终结果汇总到同一张总表。分工见表 10。")
add_caption(doc, "表 10　小组成员分工与产出")
add_table(doc,
    ["成员", "承担任务", "主要产出"],
    [
        ["项东杰", "加权贪心算法设计与实现；技能稀有度加权与性价比打分；倒排索引增量增益；算法自测与结果输出",
         "greedy_weighted.py；加权贪心结果表；自测用例"],
        ["王艺涵", "分支限界精确求解算法；结果汇总合并为总结果表；对比图表绘制；成本、时间、近似比分析与规模扩展性实验",
         "branch_bound.py；experiment_all_result.csv；对比图表与结果分析"],
        ["关思琪", "模拟退火算法设计与参数调试；统一输入输出规范；课程报告撰写与图表整合",
         "simulated_annealing.py；模拟退火结果表；课程设计报告"],
    ],
    widths=[2.0, 6.5, 6.5])
add_body(doc,
    "协作方式：先在同一小用例（UMP，α=0.5）上对齐输入与输出口径，确认算法读取相同的候选人"
    "集合与目标技能集合后，再批量运行全部实例；所有图表与结论以汇总后的总结果表为准。", space_after=4)

# ---------- 参考文献 ----------

add_heading(doc, "参考文献", 1)
refs = [
    "[1] LAPPAS T, LIU K, TERZI E. Finding a team of experts in social networks[C]//Proceedings of the 15th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. New York: ACM, 2009: 467-476.",
    "[2] KARGAR M, ZIHAYAT M, AN A. Finding affordable and collaborative teams from a network of experts[C]//Proceedings of the 2013 SIAM International Conference on Data Mining. Philadelphia: SIAM, 2013: 587-595.",
    "[3] SAEEDI M, HOSSEINI H, WONG C, et al. A survey of subgraph optimization for expert team formation[J]. ACM Computing Surveys, 2025, 57(12): 314:1-314:40.",
    "[4] 团队形成基准数据集 UMP、IMDB、ACM、DBLP[DB/OL]. 开源仓库, 2026-12-13.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(ref)
    set_run_font(r, cn="宋体", size=10.5)

# ---------- 附录 ----------

add_heading(doc, "附录 A　项目文件清单", 1)
add_caption(doc, "表 11　项目文件与用途")
add_table(doc,
    ["文件 / 目录", "内容", "用途"],
    [
        ["common.py", "公共数据层：候选人与目标技能读取、成本口径、计时、统一结果字段", "各算法共用的数据与字段规范"],
        ["preprocess_datasets.py", "真实数据集预处理脚本：切分记录、技能归一、重复去重、剔除空技能", "生成清洗后的候选人表与 targets.csv"],
        ["greedy_weighted.py", "加权贪心算法本体（稀有度加权 + 性价比打分，倒排索引增量增益）", "快速构造可行解"],
        ["branch_bound.py", "分支限界精确求解（DFS、成本与下界剪枝、超时截断标记）", "小规模实例求最优基准"],
        ["simulated_annealing.py", "模拟退火算法（贪心初始解、三类邻域动作、固定参数）", "可行解基础上继续降成本"],
        ["run_experiment.py", "批量实验入口，运行三类算法并汇总总结果表", "复现全部实验结果"],
        ["plot_results.py", "结果汇总与绘图脚本，生成对比图表与汇总表", "产出报告图表"],
        ["gen_synth_datasets.py", "合成数据集随机生成脚本（说明生成过程与复现）", "规模扩展性实验数据"],
        ["清洗结果/", "四个真实数据集清洗表、targets.csv 与合成数据集及 targets_synth.csv", "算法统一输入"],
        ["results/experiment_all_result.csv", "全部 290 组实例的统一总结果表", "整体对比与分析依据"],
        ["results/summary_real.csv、summary_synth.csv", "真实集与合成集按数据集 / 规模汇总表", "报告汇总表数据来源"],
        ["figures/", "成本、时间、扩展性、成本比对比图", "报告插图"],
    ],
    widths=[4.6, 5.7, 4.7], font_size=9.5)

doc.save(OUT)
print(f"报告已生成：{OUT}")
