from collections import defaultdict

from greedy_common import Timer, is_covered


def build_inverted_index(candidates):
    inv = defaultdict(list)
    for idx, c in enumerate(candidates):
        for s in c["skills"]:
            inv[s].append(idx)
    return inv


def solve_basic_greedy(candidates, targets, inv=None):
    targets = set(targets)
    if inv is None:
        inv = build_inverted_index(candidates)
    n = len(candidates)

    gain = [0] * n
    for idx, c in enumerate(candidates):
        gain[idx] = len(c["skills"] & targets)

    remaining = set(targets)
    chosen, used = [], [False] * n

    while remaining:
        best, best_g, best_k, best_id = -1, 0, 0, ""
        for idx in range(n):
            g = gain[idx]
            if used[idx] or g <= 0:
                continue
            c = candidates[idx]
            if best < 0:
                best, best_g, best_k, best_id = idx, g, c["k"], c["id"]
                continue
            if g > best_g:
                take = True
            elif g < best_g:
                take = False
            elif c["k"] != best_k:
                take = c["k"] < best_k
            else:
                take = c["id"] < best_id
            if take:
                best, best_g, best_k, best_id = idx, g, c["k"], c["id"]

        if best < 0:                      # 剩余技能无人可覆盖
            break

        chosen.append(candidates[best])
        used[best] = True

        newly = candidates[best]["skills"] & remaining
        for s in newly:
            remaining.discard(s)
            for j in inv.get(s, ()):      # 只有持有该技能的人增益减一
                if gain[j] > 0:
                    gain[j] -= 1

    return chosen


def run(candidates, targets, inv=None):
    if inv is None:
        inv = build_inverted_index(candidates)
    with Timer() as t:
        chosen = solve_basic_greedy(candidates, targets, inv)
    ok, _ = is_covered(chosen, targets)
    return {"chosen": chosen, "elapsed": t.elapsed, "coverage_ok": ok}