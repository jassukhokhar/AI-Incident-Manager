"""Score recorded decisions; resample whole scenario families for paired uncertainty."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
from statistics import mean, median


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("logs", nargs="+", type=Path)
    args = parser.parse_args()
    decisions = defaultdict(dict)
    errors = Counter()
    latency = defaultdict(list)
    for path in args.logs:
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            arm = row["arm"]
            if "error" in row:
                errors[arm] += 1
                continue
            key = row["family"], row["expected"], row["repeat"]
            if key in decisions[arm]:
                raise ValueError(f"Duplicate completed decision: {key} in {arm}")
            decisions[arm][key] = row["accepted"]
            latency[arm].append(row["seconds"])
    for arm, scores in decisions.items():
        for label in (False, True):
            pred = [value for (_, expected, _), value in scores.items() if expected == label]
            print(arm, "valid" if label else "stale", "accepted", sum(pred), "/", len(pred))
        print(arm, "provider errors", errors[arm], "median successful seconds", round(median(latency[arm]), 2))
    for arm in sorted(decisions.keys() - {"phase2"}):
        by_family = defaultdict(list)
        common = decisions[arm].keys() & decisions["phase2"].keys()
        for key in sorted(common):
            family, label, _ = key
            by_family[family].append(int(decisions["phase2"][key] == label) - int(decisions[arm][key] == label))
        if not by_family:
            continue
        means = [mean(group) for group in by_family.values()]
        rng = random.Random(408)
        samples = sorted(mean(rng.choices(means, k=len(means))) for _ in range(10000))
        print("Phase 2 minus", arm, "equal-family accuracy difference (pp), matched decisions", len(common),
              "delta", round(100 * mean(means), 2), "descriptive 95% family bootstrap",
              [round(100 * samples[i], 2) for i in (249, 9749)])


if __name__ == "__main__":
    main()
