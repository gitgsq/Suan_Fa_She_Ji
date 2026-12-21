# -*- coding: utf-8 -*-
"""结果汇总与绘图：读取 experiment_all_result.csv，生成对比图表与汇总表。

输出（figures/）：
  fig_real_cost.png      真实数据集各算法总成本随 α 变化
  fig_real_time.png      真实数据集各算法运行时间随 α 变化
  fig_synth_scalability.png 合成数据集规模扩展性（成本、耗时随 N 变化）
  fig_approx_ratio.png   UMP 上近似算法相对最优解的成本比
输出（results/）：
  summary_real.csv        真实数据集按数据集×算法汇总
  summary_synth.csv       合成数据集按 N×算法汇总
  approx_ratio_ump.csv    UMP 成本比明细
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parent
RES_DIR = BASE / "results"
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ALGO_STYLE = {
    "加权贪心": {"color": "#2b6cb0", "marker": "o", "ls": "-"},
    "模拟退火": {"color": "#dd6b20", "marker": "s", "ls": "--"},
    "分支限界": {"color": "#2f855a", "marker": "^", "ls": "-."},
}

REAL_ORDER = ["UMP", "IMDB", "ACM", "DBLP"]


def load():
    df = pd.read_csv(RES_DIR / "experiment_all_result.csv")
    df["alpha"] = df["alpha"].astype(float)
    return df


def plot_real_cost(df):
    real = df[~df["dataset_name"].str.startswith("synth")]
    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, ds in zip(axes.flat, REAL_ORDER):
        sub = real[real["dataset_name"] == ds]
        for algo, style in ALGO_STYLE.items():
            q = sub[sub["algorithm_name"] == algo].sort_values("alpha")
            if len(q):
                ax.plot(q["alpha"], q["total_cost"], label=algo, **style)
        ax.set_title(f"{ds}（N={int(sub['N'].iloc[0])}）")
        ax.set_xlabel("目标技能比例 α")
        ax.set_ylabel("团队总成本")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_real_cost.png", dpi=150)
    plt.close(fig)


def plot_real_time(df):
    real = df[~df["dataset_name"].str.startswith("synth")]
    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, ds in zip(axes.flat, REAL_ORDER):
        sub = real[real["dataset_name"] == ds]
        for algo, style in ALGO_STYLE.items():
            q = sub[sub["algorithm_name"] == algo].sort_values("alpha")
            if len(q):
                ax.plot(q["alpha"], q["run_time_s"], label=algo, **style)
        ax.set_title(f"{ds}（N={int(sub['N'].iloc[0])}）")
        ax.set_xlabel("目标技能比例 α")
        ax.set_ylabel("运行时间（秒）")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_real_time.png", dpi=150)
    plt.close(fig)


def plot_synth(df):
    synth = df[df["dataset_name"].str.startswith("synth")].copy()
    synth["N"] = synth["dataset_name"].str.extract(r"N(\d+)").astype(int)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))

    for algo, style in ALGO_STYLE.items():
        q = synth[synth["algorithm_name"] == algo]
        if not len(q):
            continue
        g = q.groupby("N").agg(cost=("total_cost", "mean"),
                                t=("run_time_s", "mean")).reset_index()
        axes[0].plot(g["N"], g["cost"], label=algo, **style)
        axes[1].plot(g["N"], g["t"], label=algo, **style)

    axes[0].set_xlabel("候选人数 N")
    axes[0].set_ylabel("平均团队总成本")
    axes[0].set_title("成本随规模变化（10 档 α 平均）")
    axes[1].set_xlabel("候选人数 N")
    axes[1].set_ylabel("平均运行时间（秒）")
    axes[1].set_title("运行时间随规模变化（10 档 α 平均）")
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_synth_scalability.png", dpi=150)
    plt.close(fig)


def plot_approx(df):
    ump = df[df["dataset_name"] == "UMP"].copy()
    opt = ump[ump["algorithm_name"] == "分支限界"].set_index("alpha")["total_cost"]
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    for algo, style in ALGO_STYLE.items():
        if algo == "分支限界":
            continue
        q = ump[ump["algorithm_name"] == algo].copy()
        q["ratio"] = q.apply(lambda r: r["total_cost"] / opt[r["alpha"]], axis=1)
        q = q.sort_values("alpha")
        ax.plot(q["alpha"], q["ratio"], label=algo + " / 最优解", **style)
    ax.set_xlabel("目标技能比例 α")
    ax.set_ylabel("成本比（近似成本 / 最优成本）")
    ax.set_title("UMP 实例上近似算法的成本比（分支限界为最优基准）")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_approx_ratio.png", dpi=150)
    plt.close(fig)


def write_summaries(df):
    real = df[~df["dataset_name"].str.startswith("synth")]
    g_real = real.groupby(["dataset_name", "algorithm_name"]).agg(
        实例数=("total_cost", "size"),
        平均成本=("total_cost", "mean"),
        平均人数=("select_person_cnt", "mean"),
        平均耗时秒=("run_time_s", "mean"),
        最大耗时秒=("run_time_s", "max"),
        最低覆盖率=("coverage_rate", "min"),
    ).round(4).reset_index()
    g_real.to_csv(RES_DIR / "summary_real.csv", index=False, encoding="utf-8-sig")

    synth = df[df["dataset_name"].str.startswith("synth")].copy()
    synth["N"] = synth["dataset_name"].str.extract(r"N(\d+)").astype(int)
    g_synth = synth.groupby(["N", "algorithm_name"]).agg(
        实例数=("total_cost", "size"),
        平均成本=("total_cost", "mean"),
        平均人数=("select_person_cnt", "mean"),
        平均耗时秒=("run_time_s", "mean"),
        最大耗时秒=("run_time_s", "max"),
    ).round(4).reset_index()
    g_synth.to_csv(RES_DIR / "summary_synth.csv", index=False, encoding="utf-8-sig")

    ump = df[df["dataset_name"] == "UMP"].copy()
    opt = ump[ump["algorithm_name"] == "分支限界"].set_index("alpha")["total_cost"]
    rows = []
    for algo in ["加权贪心", "模拟退火"]:
        q = ump[ump["algorithm_name"] == algo].copy()
        q["opt_cost"] = q["alpha"].map(opt)
        q["ratio"] = (q["total_cost"] / q["opt_cost"]).round(4)
        rows.append(q[["alpha", "algorithm_name", "total_cost", "opt_cost", "ratio"]])
    pd.concat(rows).sort_values(["algorithm_name", "alpha"]).to_csv(
        RES_DIR / "approx_ratio_ump.csv", index=False, encoding="utf-8-sig")

    return g_real, g_synth


def main():
    df = load()
    plot_real_cost(df)
    plot_real_time(df)
    plot_synth(df)
    plot_approx(df)
    g_real, g_synth = write_summaries(df)
    print("=== 真实数据集汇总 ===")
    print(g_real.to_string(index=False))
    print("\n=== 合成数据集汇总（节选 N=1000/5000/10000）===")
    print(g_synth[g_synth["N"].isin([1000, 5000, 10000])].to_string(index=False))
    print(f"\n图表已写入 {FIG_DIR}")


if __name__ == "__main__":
    main()
