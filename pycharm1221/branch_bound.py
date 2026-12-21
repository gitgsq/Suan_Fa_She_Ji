# -*- coding: utf-8 -*-
"""分支限界法（精确求解）—— 成员2。

问题归约为加权集合覆盖：选若干候选人覆盖全部目标技能，使总成本最小。
本算法在小规模实例上求精确最优解，作为近似算法的成本比基准。

搜索策略：
  1. 先用加权贪心得到一个可行初始上界 UB。
  2. 深度优先搜索。每步挑选覆盖候选人最少的未覆盖技能 s，在覆盖 s 的
     候选人上分支（任一可行团队必含 s 的至少一名覆盖者，故不遗漏可行解）。
  3. 剪枝规则：
     - 当前累计成本 >= 已知最优成本，剪枝；
     - 当前成本 + 剩余下界 >= 已知最优成本，剪枝。
  4. 剩余下界：对每个未覆盖技能取其覆盖者中的最低成本，再取最大值——
     任何可行团队至少要为该技能付出这一份成本，故下界可采纳（admissible）。
  5. 单实例时间上限 TIME_LIMIT 秒；超时停止搜索，返回当前最优解并标注
     truncated（截断解），不再参与最优成本比计算。

最坏复杂度指数级 O(2^N)，仅在规模最小的 UMP 数据集上运行。
"""

import time

from common import Timer, make_row, coverage
from greedy_weighted import build_skill_weight, solve as greedy_solve

TIME_LIMIT = 60.0
EPS = 1e-9


class BBTimeout(Exception):
    pass


def _build_masks(candidates, targets):
    """把技能映射为位，返回 (掩码列表, 技能索引表, full_mask)。"""
    skill_list = sorted(targets)
    skill_idx = {s: i for i, s in enumerate(skill_list)}
    masks = []
    for c in candidates:
        m = 0
        for s in c["skills"]:
            if s in skill_idx:
                m |= 1 << skill_idx[s]
        masks.append(m)
    return masks, skill_idx, (1 << len(skill_list)) - 1


def _lower_bound(uncovered, coverers, candidates):
    """剩余下界：max_s min cost(i 覆盖 s)；无可覆盖技能时返回 0。"""
    lb = 0.0
    for s in uncovered:
        coverers_s = coverers.get(s)
        if not coverers_s:
            continue
        cheapest = min(candidates[i]["cost"] for i in coverers_s)
        if cheapest > lb:
            lb = cheapest
    return lb


def solve(candidates, targets, time_limit=TIME_LIMIT):
    """返回 (chosen 列表, total_cost, truncated, elapsed)。"""
    targets = set(targets)
    masks, skill_idx, full = _build_masks(candidates, targets)
    n = len(candidates)
    start_time = time.perf_counter()

    # 覆盖者倒排：技能 -> 候选人下标
    coverers = {s: [] for s in targets}
    for i, c in enumerate(candidates):
        for s in c["skills"]:
            if s in coverers:
                coverers[s].append(i)

    # 初始上界：加权贪心可行解
    weight = build_skill_weight(candidates)
    init_chosen = greedy_solve(candidates, targets, weight)
    best_chosen = list(init_chosen)
    best_cost = sum(c["cost"] for c in init_chosen)

    # 候选人按 cost/gain 升序，作为分支顺序
    order = sorted(
        range(n),
        key=lambda i: (candidates[i]["cost"] / max(bin(masks[i]).count("1"), 1),
                       candidates[i]["cost"], candidates[i]["id"]),
    )

    truncated = False

    def remaining_skills(covered_mask):
        return [s for s, j in skill_idx.items() if not (covered_mask >> j) & 1]

    def dfs(covered_mask, cost, chosen):
        nonlocal best_chosen, best_cost, truncated

        if time.perf_counter() - start_time > time_limit:
            truncated = True
            raise BBTimeout

        if cost >= best_cost - EPS:
            return
        if covered_mask == full:
            if cost < best_cost - EPS:
                best_cost = cost
                best_chosen = [candidates[i] for i in chosen]
            return

        uncovered = remaining_skills(covered_mask)
        lb = cost + _lower_bound(uncovered, coverers, candidates)
        if lb >= best_cost - EPS:
            return

        # 选覆盖者最少的未覆盖技能，缩小分支宽度
        s = min(uncovered, key=lambda x: len(coverers[x]))
        branches = [i for i in order if i in set(coverers[s])]
        for i in branches:
            if masks[i] == 0:
                continue
            dfs(covered_mask | masks[i], cost + candidates[i]["cost"], chosen + [i])

    try:
        dfs(0, 0.0, [])
    except BBTimeout:
        truncated = True

    ok, _ = coverage(best_chosen, targets)
    return best_chosen, best_cost, truncated, time.perf_counter() - start_time


def run_row(candidates, targets, dataset, alpha, seed, algorithm="分支限界"):
    with Timer() as t:
        chosen, total_cost, truncated, elapsed = solve(candidates, targets)
    row = make_row(dataset, alpha, seed, candidates, algorithm, chosen, targets, elapsed)
    row["truncated"] = int(truncated)
    return row
