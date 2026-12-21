# -*- coding: utf-8 -*-
"""加权（改进）贪心算法 —— 成员1。

选择准则：
  技能稀有度权重 w_s = 1 / 掌握技能 s 的候选人数；
  候选人 i 本轮加权增益 G_i = sum_{s in S_i ∩ U} w_s；
  打分 score_i = G_i / cost_i，每轮选 score_i 最大者加入团队。
  平手依次比较：原始新增覆盖数、成本、候选人编号，保证结果确定可复现。

实现用「技能 -> 候选人」倒排索引维护增量增益：某人选中后，只更新其新覆盖
技能的持有者，不必每轮重算集合交。
"""

from collections import defaultdict

from common import Timer, make_row, coverage


def build_skill_weight(candidates):
    freq = defaultdict(int)
    for c in candidates:
        for s in c["skills"]:
            freq[s] += 1
    return {s: 1.0 / n for s, n in freq.items()}


def build_inverted_index(candidates):
    inv = defaultdict(list)
    for idx, c in enumerate(candidates):
        for s in c["skills"]:
            inv[s].append(idx)
    return inv


def solve(candidates, targets, weight, inv=None):
    targets = set(targets)
    if inv is None:
        inv = build_inverted_index(candidates)
    n = len(candidates)

    gain_val = [0.0] * n
    gain_cnt = [0] * n
    for idx, c in enumerate(candidates):
        hit = c["skills"] & targets
        if hit:
            gain_val[idx] = sum(weight.get(s, 0.0) for s in hit)
            gain_cnt[idx] = len(hit)

    remaining = set(targets)
    chosen, used = [], [False] * n

    while remaining:
        best, best_score, best_cnt, best_cost, best_id = -1, 0.0, 0, 0.0, ""
        for idx in range(n):
            cnt = gain_cnt[idx]
            if used[idx] or cnt <= 0:
                continue
            val = gain_val[idx]
            if val < 1e-12:
                gain_cnt[idx] = 0
                continue
            c = candidates[idx]
            score = val / c["cost"]
            if best < 0:
                best, best_score, best_cnt, best_cost, best_id = idx, score, cnt, c["cost"], c["id"]
                continue
            if score > best_score + 1e-15:
                take = True
            elif score < best_score - 1e-15:
                take = False
            elif cnt != best_cnt:
                take = cnt > best_cnt
            elif c["cost"] != best_cost:
                take = c["cost"] < best_cost
            else:
                take = c["id"] < best_id
            if take:
                best, best_score, best_cnt, best_cost, best_id = idx, score, cnt, c["cost"], c["id"]

        if best < 0:  # 剩余技能无人可覆盖
            break

        chosen.append(candidates[best])
        used[best] = True

        newly = candidates[best]["skills"] & remaining
        for s in newly:
            remaining.discard(s)
            w = weight.get(s, 0.0)
            for j in inv.get(s, ()):
                if gain_cnt[j] > 0:
                    gain_cnt[j] -= 1
                    gain_val[j] -= w
                    if gain_val[j] < 1e-12:
                        gain_val[j] = 0.0

    return chosen


def run(candidates, targets, weight=None, inv=None):
    if weight is None:
        weight = build_skill_weight(candidates)
    with Timer() as t:
        chosen = solve(candidates, targets, weight, inv)
    ok, _ = coverage(chosen, targets)
    return {"chosen": chosen, "elapsed": t.elapsed, "coverage_ok": ok}


def run_row(candidates, targets, dataset, alpha, seed, algorithm="加权贪心"):
    weight = build_skill_weight(candidates)
    inv = build_inverted_index(candidates)
    with Timer() as t:
        chosen = solve(candidates, targets, weight, inv)
    return make_row(dataset, alpha, seed, candidates, algorithm, chosen, targets, t.elapsed)
