from collections import defaultdict

from greedy_common import Timer, is_covered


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


def solve_weighted_greedy(candidates, targets, weight, inv=None):
    targets = set(targets)
    if inv is None:
        inv = build_inverted_index(candidates)
    n = len(candidates)

    # 初始增益：只看落在目标集内的技能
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
        best, best_val, best_cnt, best_cost, best_id = -1, 0.0, 0, 0.0, ""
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
                best, best_val, best_cnt, best_cost, best_id = idx, score, cnt, c["cost"], c["id"]
                continue
            if score > best_val + 1e-15:
                take = True
            elif score < best_val - 1e-15:
                take = False
            elif cnt != best_cnt:
                take = cnt > best_cnt
            elif c["cost"] != best_cost:
                take = c["cost"] < best_cost
            else:
                take = c["id"] < best_id
            if take:
                best, best_val, best_cnt, best_cost, best_id = idx, score, cnt, c["cost"], c["id"]

        if best < 0:          # 剩余技能无人可覆盖
            break

        chosen.append(candidates[best])
        used[best] = True

        newly = candidates[best]["skills"] & remaining
        for s in newly:
            remaining.discard(s)
            w = weight.get(s, 0.0)
            for j in inv.get(s, ()):        # 增量更新：只有持有该技能的人受影响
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
        chosen = solve_weighted_greedy(candidates, targets, weight, inv)
    ok, _ = is_covered(chosen, targets)
    return {"chosen": chosen, "elapsed": t.elapsed, "coverage_ok": ok}
