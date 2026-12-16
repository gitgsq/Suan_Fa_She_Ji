# -*- coding: utf-8 -*-
"""模拟退火求解团队形成问题（成员三）。

输入：清洗结果/clean_<数据集>.csv、清洗结果/targets.csv
输出：results/sa_results.csv（统一结果表，交成员二汇总）
      results/sa_teams.csv（团队明细，供核对）

成本函数：cost_i = 1 + √(k_i − 1)
算法参数：初始温度 T0=10，降温系数 0.95，每温迭代 200 次，终止温度 1e-3，种子 42
"""

import csv
import math
import random
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "清洗结果"
OUT_DIR = BASE / "results"
ALGORITHM = "模拟退火"
SEED = 42

T0 = 10.0
T_MIN = 1e-3
COOLING = 0.95
ITER_PER_TEMP = 200
PENALTY = 100.0  # 每项未覆盖技能的罚分，保证不可行解不会成为最终解

DATASETS = ["UMP", "IMDB", "ACM", "DBLP"]


def cost_of(k):
    return 1.0 + math.sqrt(k - 1)


def load_candidates(path):
    cands = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            skills = {s for s in row["skills"].split(";") if s}
            k = int(row["k"])
            cands.append({
                "id": row["candidate_id"],
                "k": k,
                "skills": skills,
                "cost": cost_of(k),
            })
    return cands


def load_targets(path):
    targets = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            targets.setdefault(row["dataset"], []).append(row)
    return targets


def greedy_init(cands, R, rng):
    """用贪心得到一个可行初始解，作为模拟退火的起点。"""
    uncovered = set(R)
    selected = []
    used = set()
    while uncovered:
        best, best_score = None, -1.0
        for i, c in enumerate(cands):
            if i in used:
                continue
            gain = len(c["skills"] & uncovered)
            if gain == 0:
                continue
            score = gain / c["cost"]
            if best is None or score > best_score:
                best, best_score = i, score
        if best is None:
            break
        selected.append(best)
        used.add(best)
        uncovered -= cands[best]["skills"]
    return selected


class SAState:
    def __init__(self, cands, R):
        self.cands = cands
        self.R = R
        self.selected = [False] * len(cands)
        self.cover = {s: 0 for s in R}
        self.uncovered = len(R)
        self.cost = 0.0

    def _add(self, i):
        c = self.cands[i]
        self.selected[i] = True
        self.cost += c["cost"]
        for s in c["skills"]:
            if s in self.cover:
                if self.cover[s] == 0:
                    self.uncovered -= 1
                self.cover[s] += 1

    def _remove(self, i):
        c = self.cands[i]
        self.selected[i] = False
        self.cost -= c["cost"]
        for s in c["skills"]:
            if s in self.cover:
                self.cover[s] -= 1
                if self.cover[s] == 0:
                    self.uncovered += 1

    def score(self):
        return self.cost + PENALTY * self.uncovered

    def feasible(self):
        return self.uncovered == 0

    def team_ids(self):
        return [self.cands[i]["id"] for i in range(len(self.cands)) if self.selected[i]]


def run_sa(cands, R, rng):
    state = SAState(cands, R)
    for i in greedy_init(cands, R, rng):
        state._add(i)

    best_feasible = None
    best_feasible_cost = math.inf
    if state.feasible():
        best_feasible = state.team_ids()
        best_feasible_cost = state.cost

    selected_list = [i for i in range(len(cands)) if state.selected[i]]
    unselected_list = [i for i in range(len(cands)) if not state.selected[i]]
    sel_pos = {v: p for p, v in enumerate(selected_list)}
    out_pos = {v: p for p, v in enumerate(unselected_list)}
    temperature = T0

    def drop(pool, pos, x):
        p = pos[x]
        last = pool[-1]
        pool[p] = last
        pos[last] = p
        pool.pop()
        del pos[x]

    def add(pool, pos, x):
        pool.append(x)
        pos[x] = len(pool) - 1

    while temperature > T_MIN:
        for _ in range(ITER_PER_TEMP):
            old_score = state.score()
            move = rng.choices(["add", "remove", "swap"], weights=[3, 3, 4])[0]
            i = j = -1

            if move == "add" and unselected_list:
                i = rng.choice(unselected_list)
                state._add(i)
            elif move == "remove" and selected_list:
                j = rng.choice(selected_list)
                state._remove(j)
            elif move == "swap" and selected_list and unselected_list:
                j = rng.choice(selected_list)
                i = rng.choice(unselected_list)
                state._remove(j)
                state._add(i)
            else:
                continue

            new_score = state.score()
            delta = new_score - old_score
            if delta < 0 or rng.random() < math.exp(-delta / temperature):
                # 接受新状态，维护选中/未选清单
                if move == "add":
                    drop(unselected_list, out_pos, i)
                    add(selected_list, sel_pos, i)
                elif move == "remove":
                    drop(selected_list, sel_pos, j)
                    add(unselected_list, out_pos, j)
                else:
                    drop(selected_list, sel_pos, j)
                    drop(unselected_list, out_pos, i)
                    add(selected_list, sel_pos, i)
                    add(unselected_list, out_pos, j)
                if state.feasible() and state.cost < best_feasible_cost:
                    best_feasible = state.team_ids()
                    best_feasible_cost = state.cost
            else:
                # 回退本次移动
                if move == "add":
                    state._remove(i)
                elif move == "remove":
                    state._add(j)
                else:
                    state._remove(i)
                    state._add(j)

        temperature *= COOLING

    if best_feasible is not None:
        return best_feasible, best_feasible_cost, 1.0
    return state.team_ids(), state.cost, 1.0 - state.uncovered / len(R)


def main():
    targets = load_targets(DATA_DIR / "targets.csv")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results, teams = [], []

    for name in DATASETS:
        cands = load_candidates(DATA_DIR / f"clean_{name}.csv")
        rng = random.Random(SEED)
        for row in targets.get(name, []):
            R = [s for s in row["target_skills"].split(";") if s]
            t0 = time.perf_counter()
            team, total_cost, coverage = run_sa(cands, R, rng)
            elapsed = time.perf_counter() - t0
            n_target = int(row["n_target"])
            results.append({
                "dataset_name": name,
                "alpha": row["alpha"],
                "seed": SEED,
                "N": len(cands),
                "n_target": n_target,
                "algorithm_name": ALGORITHM,
                "total_cost": round(total_cost, 3),
                "select_person_cnt": len(team),
                "run_time_s": round(elapsed, 4),
                "coverage_rate": round(coverage, 4),
                "is_cover_all": int(coverage == 1.0),
            })
            teams.append({
                "dataset_name": name,
                "alpha": row["alpha"],
                "algorithm_name": ALGORITHM,
                "team_ids": ";".join(team),
            })
            print(f"{name:5s} α={row['alpha']:4s} 人数={len(team):4d} "
                  f"成本={total_cost:8.3f} 覆盖率={coverage:.2f} 耗时={elapsed:.2f}s")

    fields = ["dataset_name", "alpha", "seed", "N", "n_target", "algorithm_name",
              "total_cost", "select_person_cnt", "run_time_s", "coverage_rate", "is_cover_all"]
    with open(OUT_DIR / "sa_results.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(results)

    tfields = ["dataset_name", "alpha", "algorithm_name", "team_ids"]
    with open(OUT_DIR / "sa_teams.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=tfields)
        w.writeheader()
        w.writerows(teams)

    print(f"\n完成：{len(results)} 组实例，结果写入 {OUT_DIR}")


if __name__ == "__main__":
    main()