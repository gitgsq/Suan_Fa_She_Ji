#成员1 - 加权贪心批量实验入口。
import argparse
import csv
from pathlib import Path

import greedy_weighted
from greedy_common import (Timer, ensure_dir, is_covered, load_candidates,
                           load_targets, normalize_alpha, result_row)

FIELDS = ["dataset", "instance_type", "alpha", "algorithm", "cost", "team_size",
          "target_num", "covered_num", "coverage_ok", "time_s", "seed"]


def main():
    ap = argparse.ArgumentParser(description="成员1：加权贪心实验")
    ap.add_argument("--clean-dir", required=True, help="【清洗结果】目录")
    ap.add_argument("--targets", default=None, help="targets 文件名，默认 <clean-dir>/targets.csv")
    ap.add_argument("--datasets", nargs="+", default=["UMP", "DBLP"])
    ap.add_argument("--out", default="results/weighted_result.csv")
    args = ap.parse_args()

    base = Path(args.clean_dir)
    tpath = Path(args.targets) if args.targets else base / "targets.csv"

    rows = []
    for ds in args.datasets:
        with Timer() as t_load:
            cands = load_candidates(base / f"clean_{ds}.csv")
        inv = greedy_weighted.build_inverted_index(cands)
        weight = greedy_weighted.build_skill_weight(cands)
        print(f"\n== {ds}：候选人 {len(cands)}，技能 {len(weight)}，读取 {t_load.elapsed:.2f}s")

        for alpha, targets, seed, n_declared in load_targets(tpath, ds):
            r = greedy_weighted.run(cands, targets, weight, inv)
            row = result_row(ds, "real", alpha, "greedy_weighted",
                             r["chosen"], targets, r["elapsed"], seed, n_declared)
            rows.append(row)
            flag = "OK" if row["coverage_ok"] else "未全覆盖"
            print(f"   alpha={normalize_alpha(alpha):<5} 成本={row['cost']:<12,.2f} "
                  f"人数={row['team_size']:<6} 覆盖={row['covered_num']}/{row['target_num']:<6} "
                  f"{flag:<8} 耗时={row['time_s']:.3f}s")

    out = Path(args.out)
    ensure_dir(out.parent)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    bad = [r for r in rows if not r["coverage_ok"]]
    print(f"\n共 {len(rows)} 条 -> {out}")
    if bad:
        print(f"注意：{len(bad)} 条未全覆盖")


if __name__ == "__main__":
    main()
