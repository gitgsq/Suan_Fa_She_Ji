团队形成问题（Team Formation Problem）实验



&#x20;一、项目简介



在覆盖全部目标技能的前提下，选出总成本最低的团队。单个成员成本按“cost\_i = 1 + √(k\_i − 1)”计算，“k\_i”为该成员掌握的技能数。



实验使用四个真实数据集：UMP、IMDB、ACM、DBLP，按α=0.1\~1.0共十档生成目标技能集。

对比的算法包括：基础贪心、加权贪心、模拟退火、分支限界（分支限界仅在规模最小的 UMP 上运行，

求精确最优解作为基准）。



二、运行环境



Python 3.10及以上

预处理与各算法脚本只使用Python标准库，无需额外安装第三方包

运行绘图脚本需要 pandas、matplotlib：



bash

pip install pandas matplotlib



三、目录结构



Suan\_Fa\_She\_Ji-main/

├── raw\_data/                      四个原始数据集 txt 与说明文档

├── 清洗结果/                       预处理输出：clean\_<数据集>.csv、targets.csv

├── results/                       根目录各算法结果表

├── preprocess\_datasets.py         数据集预处理（根目录）

├── simulated\_annealing.py        模拟退火

├── run\_basic.py                   基础贪心批量入口

├── run\_weighted.py                加权贪心批量入口

├── greedy\_basic.py                 基础贪心本体

├── greedy\_weighted.py              加权贪心本体

├── greedy\_common.py               贪心公共模块（读数据、成本口径、覆盖校验、计时）

├── selftest.py                    自测脚本

└── pycharm1221/                   汇总与绘图模块

&#x20;   ├── preprocess\_datasets.py     预处理（本目录清洗表）

&#x20;   ├── common.py                  汇总公共模块

&#x20;   ├── greedy\_weighted.py         加权贪心副本

&#x20;   ├── simulated\_annealing.py    模拟退火副本

&#x20;   ├── branch\_bound.py            分支限界

&#x20;   ├── run\_experiment.py          三类算法结果汇总入口

&#x20;   ├── plot\_results.py            结果汇总与对比图绘制

&#x20;   ├── results/                   统一总表与分算法结果

&#x20;   └── figures/                   生成的对比图



四、运行顺序



以下命令均在对应目录下打开终端执行。



1\.预处理

根目录：

python preprocess\_datasets.py

进入pycharm1221目录再跑一次：

cd pycharm1221

python preprocess\_datasets.py



2\.根目录运行算法（回到项目根目录）

\# 模拟退火

python simulated\_annealing.py

\# 加权贪心

python run\_weighted.py --clean-dir "清洗结果" --datasets UMP IMDB ACM DBLP

\# 基础贪心

python run\_basic.py --clean-dir "清洗结果" --datasets UMP IMDB ACM DBLP



3\.汇总三类算法结果（pycharm1221目录下）

python run\_experiment.py --scope real



4\.汇总并绘图

python plot\_results.py

生成的对比图保存在pycharm1221/figures/。



5\.自测（可选）

根目录执行：

python selftest.py



五、结果文件说明



`results/sa\_results.csv`：模拟退火结果（40 条）

`results/weighted\_result.csv`：加权贪心结果（40 条）

`results/basic\_result.csv`：基础贪心结果（40 条）

`pycharm1221/results/experiment\_all\_result.csv`：三类算法统一总表（90 条，

含加权贪心 40、模拟退火 40、分支限界 10）

`pycharm1221/results/summary\_real.csv`：按数据集 × 算法的汇总表

`pycharm1221/figures/`：成本、耗时、近似比等对比图



