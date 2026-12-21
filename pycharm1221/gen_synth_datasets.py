# -*- coding: utf-8 -*-
"""合成数据集生成脚本（可复现）。

真实数据集（UMP/IMDB/ACM/DBLP）清洗后候选人数固定，无法提供连续变化的
规模序列，因此本脚本独立随机生成 N=1000…10000 的合成候选人集，用于规模
扩展性实验；合成集不是真实数据集的扩充。

生成规则（与已提交的 清洗结果/synth/ 产物一致）：
  1. 技能池规模 M 随 N 线性增长并上限 2000（N=1000 时约 1369，N≥8000 为 2000）；
  2. 逐人生成候选人：掌握技能数 k 在 {3,…,8} 中均匀抽取（人均约 5.5，贴近
     真实数据集人均 3.6~6.2 的分布），再从技能池无放回抽取 k 个技能；
  3. 目标技能集合 R：按 α=0.1~1.0 从技能池无放回抽样，|R|=floor(α·M)，
     抽样种子固定为 100，写入 targets_synth.csv。

注意：团队约定统一使用已生成好的 CSV，本脚本仅用于说明生成过程与复现，
正式实验不重复运行。

用法：
    python gen_synth_datasets.py --out 清洗结果/synth
"""

import argparse
import csv
import random
from pathlib import Path

ALPHAS = [round(0.1 * i, 1) for i in range(1, 11)]
SYNTH_SEED = 100
NS = [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000]
K_MIN, K_MAX = 3, 8
MAX_SKILLS = 2000


def pool_size(n):
    """技能池规模：N=1000 取 1369，线性增长至上限 2000。"""
    m = 1369 + (n - 1000) / (10000 - 1000) * (MAX_SKILLS - 1369)
    return min(MAX_SKILLS, round(m))


def gen_candidates(n, rng):
    m = pool_size(n)
    skills = [f"synth_skill_{i}" for i in range(m)]
    cands = []
    for i in range(n):
        k = rng.randint(K_MIN, K_MAX)
        own = sorted(rng.sample(skills, k))
        cands.append({"id": f"c{i + 1:06d}", "k": k, "skills": own})
    return cands, skills


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="清洗结果/synth")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    target_rows = []
    for n in NS:
        rng = random.Random(SYNTH_SEED)
        cands, skills = gen_candidates(n, rng)
        ds = f"synth_N{n}"
        with open(out / f"synth_N{n}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["candidate_id", "k", "skills"])
            for c in cands:
                w.writerow([c["id"], c["k"], ";".join(c["skills"])])

        for alpha in ALPHAS:
            size = max(1, int(alpha * len(skills)))
            R = sorted(random.Random(SYNTH_SEED).sample(skills, size))
            target_rows.append([ds, alpha, SYNTH_SEED, len(skills), size, ";".join(R)])
        print(f"{ds}: N={n}, 技能池={len(skills)}")

    with open(out / "targets_synth.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "alpha", "seed", "n_skills_total", "n_target", "target_skills"])
        w.writerows(target_rows)
    print(f"输出目录：{out}")


if __name__ == "__main__":
    main()
