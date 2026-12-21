# -*- coding: utf-8 -*-
"""模拟退火启发式算法 —— 成员3。

初始解：贪心规则（覆盖增益/成本）构造的可行解。
邻域动作：删除一名成员 / 替换（swap）一名成员 / 追加一名未入选候选人。
不可行状态评价：score = cost + P · uncovered，P=100 为罚项系数；
搜索过程中保留成本最低的全覆盖可行解。
接受准则：更优直接接受，否则以 exp(-Δf / T_k) 概率接受。

固定参数（重复运行结果一致）：
  初始温度 T0=10，终止温度 1e-3，降温系数 0.95，每温度迭代 200 次，
  罚项系数 P=100，随机种子 42。
"""

import math
import random
import time

from common import Timer, make_row, coverage

SEED = 42
T0 = 10.0
T_MIN = 1e-3
COOLING = 0.95
ITER_PER_TEMP = 200
PENALTY = 100.0


def greedy_init(cands, R, rng):
    uncovered = set(R)
    selected, used = [], set()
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
    """退火状态：维护选中集合、技能覆盖计数、未覆盖数量与累计成本。"""

    def __init__(self, cands, R):
        self.cands = cands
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


def run_row(candidates, targets, dataset, alpha, seed, algorithm="模拟退火"):
    rng = random.Random(SEED)
    with Timer() as t:
        team, total_cost, coverage_rate = run_sa(candidates, list(targets), rng)
    chosen = [next(c for c in candidates if c["id"] == tid) for tid in team]
    row = make_row(dataset, alpha, seed, candidates, algorithm, chosen, targets, t.elapsed)
    row["coverage_rate"] = round(coverage_rate, 4)
    row["is_cover_all"] = int(coverage_rate == 1.0)
    return row
