# -*- coding: utf-8 -*-
"""团队形成大作业 - 公共数据层。

统一口径（团队约定，不允许修改）：
  个人成本  cost_i = 1 + sqrt(k_i - 1)，k_i 为候选人掌握技能数量
  目标技能  |R| = floor(alpha * |S_all|)，alpha 取 0.1~1.0，抽样种子固定 42
  结果字段  dataset_name, alpha, seed, N, n_target, algorithm_name,
            total_cost, select_person_cnt, run_time_s, coverage_rate, is_cover_all

输入数据（只读，不重新生成）：
  清洗结果/clean_<数据集>.csv   候选人：candidate_id, k, skills（技能分号分隔）
  清洗结果/targets.csv         真实数据集目标技能
  清洗结果/synth/targets_synth.csv  合成数据集目标技能
"""

import csv
import math
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "清洗结果"
SYNTH_DIR = DATA_DIR / "synth"

ALPHAS = [round(0.1 * i, 1) for i in range(1, 11)]
REAL_DATASETS = ["UMP", "IMDB", "ACM", "DBLP"]
SYNTH_NS = [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000]
TARGET_SEED = 42

RESULT_FIELDS = [
    "dataset_name", "alpha", "seed", "N", "n_target", "algorithm_name",
    "total_cost", "select_person_cnt", "run_time_s", "coverage_rate", "is_cover_all",
]


def cost_of(k):
    """个人成本：1 + sqrt(k-1)，k=1 时为 1.0。"""
    return 1.0 + math.sqrt(max(k - 1, 0))


def load_candidates(path):
    """读候选人 csv -> [{id, k, skills:set, cost}]。"""
    cands = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            skills = {s.strip() for s in (row.get("skills") or "").split(";") if s.strip()}
            if not skills:
                continue
            k = int(float(row["k"])) if row.get("k") not in (None, "") else len(skills)
            cands.append({"id": row["candidate_id"].strip(), "k": k,
                          "skills": skills, "cost": cost_of(k)})
    if not cands:
        raise ValueError(f"{path} 未读到候选人")
    return cands


def load_targets(path):
    """读目标技能表 -> {dataset: [ {alpha, seed, n_target, targets:set}, ... ]}。"""
    grouped = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ts = {s.strip() for s in (row["target_skills"] or "").split(";") if s.strip()}
            if not ts:
                continue
            grouped.setdefault(row["dataset"], []).append({
                "alpha": row["alpha"].strip(),
                "seed": row.get("seed", TARGET_SEED),
                "n_target": int(row["n_target"]),
                "targets": ts,
            })
    return grouped


def load_real_targets():
    return load_targets(DATA_DIR / "targets.csv")


def load_synth_targets():
    return load_targets(SYNTH_DIR / "targets_synth.csv")


def coverage(chosen, targets):
    """返回 (是否全覆盖, 已覆盖技能数)。"""
    covered = set()
    for c in chosen:
        covered |= (c["skills"] & targets)
    return targets <= covered, len(covered & targets)


def make_row(dataset, alpha, seed, cands, algorithm, chosen, targets, elapsed):
    """按统一字段生成结果行。"""
    ok, covered_num = coverage(chosen, targets)
    n_target = len(targets)
    return {
        "dataset_name": dataset,
        "alpha": "%g" % float(alpha),
        "seed": seed,
        "N": len(cands),
        "n_target": n_target,
        "algorithm_name": algorithm,
        "total_cost": round(sum(c["cost"] for c in chosen), 6),
        "select_person_cnt": len(chosen),
        "run_time_s": round(elapsed, 6),
        "coverage_rate": round(covered_num / n_target, 4) if n_target else 1.0,
        "is_cover_all": int(ok),
    }


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.elapsed = time.perf_counter() - self.t0
        return False


def write_rows(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RESULT_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
