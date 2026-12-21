import csv
import math
import os
import time
from pathlib import Path


def load_candidates(path):
    #读候选人文件 -> [{id, skills:set, k:int, cost:float}]
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        need = {"candidate_id", "skills"}
        if not need.issubset({c.strip() for c in (reader.fieldnames or [])}):
            raise ValueError(f"{path} 缺少列 {need}，实际：{reader.fieldnames}")
        for r in reader:
            skills = {s.strip() for s in (r.get("skills") or "").split(";") if s.strip()}
            if not skills:
                continue
            k = int(float(r["k"])) if r.get("k") not in (None, "") else len(skills)
            rows.append({"id": r["candidate_id"].strip(), "skills": skills,
                         "k": k, "cost": 1 + math.sqrt(max(k - 1, 0))})
    if not rows:
        raise ValueError(f"{path} 未读到候选人")
    return rows


def load_targets(path, dataset=None):
    #读 targets 表 -> [(alpha, targets:set, seed, n_target)]；可按 dataset 过滤。
    out = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if dataset and r["dataset"] != dataset:
                continue
            ts = {s.strip() for s in (r["target_skills"] or "").split(";") if s.strip()}
            if not ts:
                continue
            out.append((str(r["alpha"]).strip(), ts, r.get("seed", ""), len(ts)))
    if not out:
        raise ValueError(f"{path} 中 dataset={dataset} 没有目标技能记录")
    return out


def normalize_alpha(a):
    try:
        return "%g" % float(a)
    except (TypeError, ValueError):
        return str(a)


def is_covered(chosen, targets):
    cov = set()
    for c in chosen:
        cov |= (c["skills"] & targets)
    return targets <= cov, cov


def result_row(dataset, instance_type, alpha, algorithm, chosen, targets, elapsed,
               seed=0, n_target_declared=None):
    ok, cov = is_covered(chosen, targets)
    return {
        "dataset": dataset,
        "instance_type": instance_type,
        "alpha": normalize_alpha(alpha),
        "algorithm": algorithm,
        "cost": round(sum(c["cost"] for c in chosen), 6),
        "team_size": len(chosen),
        "target_num": n_target_declared if n_target_declared else len(targets),
        "covered_num": len(cov & targets),
        "coverage_ok": int(ok),
        "time_s": round(elapsed, 6),
        "seed": seed,
    }


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.elapsed = time.perf_counter() - self.t0
        return False


def ensure_dir(p):
    os.makedirs(p, exist_ok=True)
    return p
