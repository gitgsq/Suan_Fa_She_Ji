# -*- coding: utf-8 -*-
"""批量实验入口：汇总三类算法在真实数据集与合成数据集上的结果。

真实数据集：UMP、IMDB、ACM、DBLP，扫描 alpha=0.1~1.0；
  - 加权贪心、模拟退火在四个数据集上全部运行；
  - 分支限界仅在规模最小的 UMP 上运行，求精确最优解作为基准。
合成数据集：synth_N1000 … synth_N10000，扫描 alpha=0.1~1.0；
  - 加权贪心、模拟退火运行，用于规模扩展性分析；分支限界不运行。

输出：
  results/experiment_all_result.csv  统一总结果表
  results/greedy_weighted_result.csv 加权贪心结果
  results/branch_bound_result.csv    分支限界结果
  results/sa_result.csv             模拟退火结果
"""

import argparse
from pathlib import Path

import branch_bound
import common
import greedy_weighted
import simulated_annealing

BASE = Path(__file__).resolve().parent
RES_DIR = BASE / "results"


def run_real():
    targets = common.load_real_targets()
    rows = []
    for ds in common.REAL_DATASETS:
        cands = common.load_candidates(common.DATA_DIR / f"clean_{ds}.csv")
        for item in targets.get(ds, []):
            targets_set, alpha, seed = item["targets"], item["alpha"], item["seed"]

            r_g = greedy_weighted.run_row(cands, targets_set, ds, alpha, seed)
            rows.append(r_g)
            print(f"{ds:5s} α={alpha:4s} 加权贪心 成本={r_g['total_cost']:<10.3f} "
                  f"人数={r_g['select_person_cnt']:<5} 耗时={r_g['run_time_s']:.3f}s")

            r_sa = simulated_annealing.run_row(cands, targets_set, ds, alpha, seed)
            rows.append(r_sa)
            print(f"{ds:5s} α={alpha:4s} 模拟退火 成本={r_sa['total_cost']:<10.3f} "
                  f"人数={r_sa['select_person_cnt']:<5} 耗时={r_sa['run_time_s']:.3f}s")

            if ds == "UMP":
                r_bb = branch_bound.run_row(cands, targets_set, ds, alpha, seed)
                rows.append(r_bb)
                print(f"{ds:5s} α={alpha:4s} 分支限界 成本={r_bb['total_cost']:<10.3f} "
                      f"人数={r_bb['select_person_cnt']:<5} 截断={r_bb['truncated']} "
                      f"耗时={r_bb['run_time_s']:.3f}s")
    return rows


def run_synth():
    targets = common.load_synth_targets()
    rows = []
    for n in common.SYNTH_NS:
        ds = f"synth_N{n}"
        cands = common.load_candidates(common.SYNTH_DIR / f"synth_N{n}.csv")
        for item in targets.get(ds, []):
            targets_set, alpha, seed = item["targets"], item["alpha"], item["seed"]

            r_g = greedy_weighted.run_row(cands, targets_set, ds, alpha, seed)
            rows.append(r_g)
            print(f"{ds:13s} α={alpha:4s} 加权贪心 成本={r_g['total_cost']:<10.3f} "
                  f"人数={r_g['select_person_cnt']:<5} 耗时={r_g['run_time_s']:.3f}s")

            r_sa = simulated_annealing.run_row(cands, targets_set, ds, alpha, seed)
            rows.append(r_sa)
            print(f"{ds:13s} α={alpha:4s} 模拟退火 成本={r_sa['total_cost']:<10.3f} "
                  f"人数={r_sa['select_person_cnt']:<5} 耗时={r_sa['run_time_s']:.3f}s")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", choices=["real", "synth", "all"], default="all")
    args = ap.parse_args()

    rows = []
    if args.scope in ("real", "all"):
        rows += run_real()
    if args.scope in ("synth", "all"):
        rows += run_synth()

    common.write_rows(RES_DIR / "experiment_all_result.csv", rows)

    by_algo = {}
    for r in rows:
        by_algo.setdefault(r["algorithm_name"], []).append(r)
    name_map = {"加权贪心": "greedy_weighted_result.csv",
                "分支限界": "branch_bound_result.csv",
                "模拟退火": "sa_result.csv"}
    for algo, sub in by_algo.items():
        common.write_rows(RES_DIR / name_map[algo], sub)

    print(f"\n完成：共 {len(rows)} 条结果 -> {RES_DIR / 'experiment_all_result.csv'}")


if __name__ == "__main__":
    main()
