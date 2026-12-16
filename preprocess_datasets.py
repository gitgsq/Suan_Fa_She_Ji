#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""团队形成问题：四个真实数据集的统一预处理（只输出 CSV）。

原始格式（每行一位候选人）：候选人标识 = 技能1, 技能2, ...
产物（全部为 CSV，UTF-8 带 BOM，Excel 双击即可打开）：
    clean_UMP.csv / clean_IMDB.csv / clean_ACM.csv / clean_DBLP.csv
        列：candidate_id, k, skills（技能用分号分隔）
    targets.csv
        列：dataset, alpha, seed, n_skills_total, n_target, target_skills

用法：
    python preprocess_datasets.py
    python preprocess_datasets.py --data-dir 大作业-数据集 --out-dir 清洗结果
"""

import argparse
import csv
import random
from collections import Counter
from pathlib import Path

DATASETS = {
    "UMP": "Staff_Expertise_DataSet.txt",
    "IMDB": "IMDB_DataSet.txt",
    "ACM": "ACM_DataSet.txt",
    "DBLP": "DBLP_DataSet.txt",
}

ALPHAS = [round(0.1 * i, 1) for i in range(1, 11)]
TARGET_SEED = 42


def norm_skill(s):
    """技能名归一：去首尾空白、压缩内部空白、统一小写。"""
    return " ".join(s.split()).lower()


def parse_file(path):
    order, skills = [], {}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or "=" not in line:
            continue
        cid, right = line.split("=", 1)
        cid = cid.strip()
        if not cid:
            continue
        items = [norm_skill(x) for x in right.split(",")]
        items = [x for x in items if x]
        if not items:
            continue
        if cid not in skills:
            skills[cid] = set()
            order.append(cid)
        skills[cid].update(items)
    return [c for c in order if skills[c]], skills


def open_csv(path):
    f = path.open("w", encoding="utf-8-sig", newline="")
    return f, csv.writer(f)


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(here / "大作业-数据集"))
    ap.add_argument("--out-dir", default=str(here / "清洗结果"))
    args = ap.parse_args()

    data_dir, out_dir = Path(args.data_dir), Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    target_rows = []
    for name, fname in DATASETS.items():
        src = data_dir / fname
        if not src.exists():
            print(f"[跳过] 找不到 {src}")
            continue
        ids, skills = parse_file(src)
        vocab = Counter()
        for c in ids:
            vocab.update(skills[c])

        f, w = open_csv(out_dir / f"clean_{name}.csv")
        with f:
            w.writerow(["candidate_id", "k", "skills"])
            for c in ids:
                ss = sorted(skills[c])
                w.writerow([c, len(ss), ";".join(ss)])

        all_skills = sorted(vocab)
        for a in ALPHAS:
            size = max(1, int(a * len(all_skills)))
            rng = random.Random(TARGET_SEED)
            target_rows.append([name, a, TARGET_SEED, len(all_skills), size,
                                ";".join(sorted(rng.sample(all_skills, size)))])

        print(f"{name:5s} 候选人={len(ids):5d} 技能={len(vocab):5d} "
              f"人均技能={sum(len(skills[c]) for c in ids) / len(ids):.2f}")

    f, w = open_csv(out_dir / "targets.csv")
    with f:
        w.writerow(["dataset", "alpha", "seed", "n_skills_total", "n_target", "target_skills"])
        w.writerows(target_rows)

    print(f"输出目录：{out_dir}")


if __name__ == "__main__":
    main()