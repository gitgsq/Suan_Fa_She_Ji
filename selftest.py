# 自测：验证基础贪心与加权贪心的正确性与可复现性（不触碰正式数据）。
import math

import greedy_basic
import greedy_weighted
from greedy_common import is_covered


def mk(cid, skills):
    k = len(skills)
    return {"id": cid, "skills": set(skills), "k": k, "cost": 1 + math.sqrt(max(k - 1, 0))}


def test_cover_all():
    cands = [mk("a", ["s1", "s2"]), mk("b", ["s2", "s3"]), mk("c", ["s3"])]
    targets = {"s1", "s2", "s3"}
    w = greedy_weighted.build_skill_weight(cands)
    chosen = greedy_weighted.solve_weighted_greedy(cands, targets, w)
    ok, cov = is_covered(chosen, targets)
    assert ok, cov
    print("全覆盖：选中", [c["id"] for c in chosen], "通过")


def test_cost_formula():
    c = mk("x", ["s1", "s2", "s3", "s4", "s5"])
    assert abs(c["cost"] - (1 + math.sqrt(4))) < 1e-9
    print("成本公式 1+sqrt(k-1)：", round(c["cost"], 4), "通过")


def test_prioritize_rare():
    rare = "rare"
    cands = [mk("g", ["c1", "c2", "c3", "c4", "c5"]), mk("r", [rare]),
             mk("c1", ["c1"]), mk("c2", ["c2"]), mk("c3", ["c3"]),
             mk("c4", ["c4"]), mk("c5", ["c5"])]
    targets = {"c1", "c2", "c3", "c4", "c5", rare}
    w = greedy_weighted.build_skill_weight(cands)
    chosen = greedy_weighted.solve_weighted_greedy(cands, targets, w)
    assert is_covered(chosen, targets)[0]
    assert chosen[0]["id"] == "r", [c["id"] for c in chosen]
    print("稀有技能优先：首选中", chosen[0]["id"], "通过")


def test_deterministic():
    cands = [mk("a", ["s1", "s2"]), mk("b", ["s2", "s3"]), mk("c", ["s3", "s4"])]
    targets = {"s1", "s2", "s3", "s4"}
    w = greedy_weighted.build_skill_weight(cands)
    r1 = [c["id"] for c in greedy_weighted.solve_weighted_greedy(cands, targets, w)]
    r2 = [c["id"] for c in greedy_weighted.solve_weighted_greedy(cands, targets, w)]
    assert r1 == r2
    print("可复现：两次一致", r1, "通过")


def test_incremental_gain_matches_bruteforce():
    #增量增益实现应与每轮重算集合交的朴素实现给出相同结果。
    cands = [mk("a", ["s1", "s2", "s3"]), mk("b", ["s2", "s4"]), mk("c", ["s1", "s5"]),
             mk("d", ["s3", "s4", "s5"]), mk("e", ["s1", "s2", "s3", "s4", "s5"])]
    targets = {"s1", "s2", "s3", "s4", "s5"}
    w = greedy_weighted.build_skill_weight(cands)

    fast = [c["id"] for c in greedy_weighted.solve_weighted_greedy(cands, targets, w)]

    # 朴素实现：每轮重新计算
    remaining, chosen, used = set(targets), [], set()
    while remaining:
        best, best_key = None, None
        for i, c in enumerate(cands):
            if i in used:
                continue
            hit = c["skills"] & remaining
            if not hit:
                continue
            val = sum(w[s] for s in hit)
            key = (val / c["cost"], len(hit), -c["cost"])
            if best is None or key > best_key:
                best, best_key, bi = c, key, i
        if best is None:
            break
        chosen.append(best["id"])
        used.add(bi)
        remaining -= best["skills"]
    assert fast == chosen, (fast, chosen)
    print("增量增益 == 朴素重算：", fast, "通过")


def test_basic_cover_all():
    cands = [mk("a", ["s1", "s2"]), mk("b", ["s2", "s3"]), mk("c", ["s3"])]
    targets = {"s1", "s2", "s3"}
    chosen = greedy_basic.solve_basic_greedy(cands, targets)
    ok, cov = is_covered(chosen, targets)
    assert ok, cov
    print("基础贪心全覆盖：选中", [c["id"] for c in chosen], "通过")


def test_basic_prefers_wide_cover():
    #基础贪心按覆盖项数选人，加权版本按稀有度选人，两者顺序应不同。
    cands = [mk("g", ["c1", "c2", "c3"]), mk("r", ["rare"]),
             mk("c1", ["c1"]), mk("c2", ["c2"]), mk("c3", ["c3"])]
    targets = {"c1", "c2", "c3", "rare"}
    b = [c["id"] for c in greedy_basic.solve_basic_greedy(cands, targets)]
    w = greedy_weighted.build_skill_weight(cands)
    g = [c["id"] for c in greedy_weighted.solve_weighted_greedy(cands, targets, w)]
    assert b[0] == "g" and g[0] == "r", (b, g)
    assert b != g
    print("基础贪心首选通才 g、加权首选稀有 r：", b, "vs", g, "通过")


if __name__ == "__main__":
    test_cover_all()
    test_cost_formula()
    test_prioritize_rare()
    test_deterministic()
    test_incremental_gain_matches_bruteforce()
    test_basic_cover_all()
    test_basic_prefers_wide_cover()
    print("\n全部自测通过")
