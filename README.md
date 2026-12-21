# 成员1：基础贪心与加权（改进）贪心

加权贪心为主算法，基础贪心保留为对照基线。两者共用同一套数据读取、成本口径与结果字段，四个真实数据集各跑 10 档 α，共 40 条结果。

## 文件

| 文件 | 作用 |
|---|---|
| `greedy_common.py` | 读清洗后的候选人 csv 与 targets 表、成本口径、覆盖校验、计时、统一结果行 |
| `greedy_basic.py` | 基础贪心本体（按新增覆盖数选人，倒排索引 + 增量计数） |
| `greedy_weighted.py` | 加权贪心本体（稀有度加权 + 性价比打分，倒排索引 + 增量增益） |
| `run_basic.py` | 基础贪心批量入口 |
| `run_weighted.py` | 加权贪心批量入口 |
| `selftest.py` | 自测：覆盖率、成本公式、稀有技能优先、可复现、增量增益、两个版本的选人差异 |
| `results/basic_result.csv` | 基础贪心结果（40 行） |
| `results/weighted_result.csv` | 加权贪心结果（40 行） |
| `results/compare_basic_vs_weighted.csv` | 两个版本逐实例的成本、人数与降幅对比 |

## 算法

成本口径（团队统一，不修改）：\(cost_i = 1 + \sqrt{k_i - 1}\)。

**基础贪心**：每轮选 \(g_i = |S_i \cap R'|\) 最大者（\(R'\) 为当前未覆盖目标集），平手取 \(k_i\) 小者，仍相同取 id 小者。成本不参与选择。

**加权贪心**：\(w_s = 1 / \text{拥有技能 } s \text{ 的候选人数}\)，每轮选
\(\text{score}_i = \sum_{s \in S_i \cap R'} w_s \,/\, cost_i\) 最大的人；平手依次比较原始新增覆盖数、成本、id。

**实现要点**：两者都用「技能 → 候选人」倒排索引维护增量增益；某人被选中后，只更新其新覆盖技能的持有者，不必每轮重算集合交。DBLP（5641 人）单次约 0.2~0.6 秒。

## 运行

```bash
# 加权贪心，四个真实数据集全跑
python run_weighted.py --clean-dir "..\清洗结果\清洗结果" --datasets UMP IMDB DBLP ACM ^
    --out results/weighted_result.csv

# 基础贪心，同一批实例
python run_basic.py --clean-dir "..\清洗结果\清洗结果" --datasets UMP IMDB ACM DBLP ^
    --out results/basic_result.csv
```

两个版本必须用同一份 `targets.csv`，保证同一实例上的目标集完全相同。

## 输出字段

`dataset, instance_type, alpha, algorithm, cost, team_size, target_num, covered_num, coverage_ok, time_s, seed`

字段定义集中在 `greedy_common.result_row`，团队统一调整时只改这一处，便于合并进 `experiment_all_result.csv`。`algorithm` 字段区分 `greedy_basic` 与 `greedy_weighted`。

## 结果概况

| 数据集 | 加权相对基础的成本变化 | 加权更优的实例 |
|---|---|---|
| UMP | 平均降 2.5% | 7/10 |
| IMDB | 平均升 1.9% | 5/10 |
| ACM | 基本持平 | 5/10 |
| DBLP | 平均降 1.8% | 10/10 |

## 自测

```bash
python selftest.py
```

7 项全部通过，含基础贪心与加权贪心在同一算例上选人顺序不同的验证。