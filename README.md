# 算法设计与分析大作业-社会网络中面向技能的团队形成问题研究

## 目录结构

- `preprocess_datasets.py`：数据集预处理脚本，由原始数据生成清洗后的候选人表与目标技能集
- `simulated_annealing.py`：模拟退火算法，读取 `清洗结果/` 下的候选人表与 `targets.csv`，结果输出到 `results/`
- `清洗结果/`：四个清洗后的候选人表（`clean_UMP.csv`、`clean_IMDB.csv`、`clean_ACM.csv`、`clean_DBLP.csv`）与 40 组目标技能集（`targets.csv`）
- `results/`：模拟退火结果表 `sa_results.csv`、团队明细 `sa_teams.csv` 与交接说明 `SA_交接说明.txt`

## 复现方式

在仓库根目录运行：

```
python simulated_annealing.py
```

输入为 `清洗结果/clean_*.csv` 与 `清洗结果/targets.csv`，输出为 `results/sa_results.csv` 与 `results/sa_teams.csv`。

## 算法口径

- 个人成本：`cost_i = 1 + √(k_i − 1)`，`k_i` 为候选人掌握的技能数量
- 模拟退火参数：初始温度 T₀=10，每温度迭代 200 次，降温系数 0.95，终止温度 1e-3，罚项系数 P=100，随机种子 42
