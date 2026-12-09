r"""Offline checks for the three research proposals. Requires Python and NumPy.

From the project root on Windows:
    venv\Scripts\python.exe backend\evaluation\verify_proposals.py
No application credentials, external services or trained models are used.
"""
from collections import defaultdict
from itertools import product
from math import ceil, sqrt

import numpy as np


def cutoff(values):
    center = np.median(values)
    mad = np.median(np.abs(values - center))
    return center + 3 * 1.4826 * (mad + 1e-8)


def healthy_trial(n, correlation, seed):
    rng = np.random.default_rng(seed)

    def draw(count):
        # Column zero is the system. Remaining columns represent agents.
        noise = rng.standard_normal((count, n + 1))
        if correlation:
            shared = rng.standard_normal((count, 1))
            noise = sqrt(correlation) * shared + sqrt(1 - correlation) * noise
        return 10 + noise

    fit = draw(5000)
    system = cutoff(fit[:, 0])
    agent = cutoff(fit[:, 1:])

    def scores(data):
        return np.maximum(data[:, 0] / system, data[:, 1:].max(axis=1) / agent)

    calibration = np.sort(scores(draw(5000)))
    rank = ceil((len(calibration) + 1) * 0.99)
    test = scores(draw(20000))
    return np.count_nonzero(test > 1), np.count_nonzero(test > calibration[rank - 1])


def false_alarms():
    print("1. SAIGuard-style cutoff simulation, healthy data only. Target 1%.")
    print("Original seeds: agents, fixed alarms, calibrated alarms out of 20,000")
    for n in (8, 20, 50, 80):
        print(n, *healthy_trial(n, 0, 2026 + n))
    print("30 fresh runs per row, 20,000 paired test decisions per run.")
    print("agents  correlation  fixed mean  calibrated mean  mean drop (pp)  runs with fewer alarms")
    for rho in (0, 0.5):
        for n in (8, 20, 50, 80):
            trials = [healthy_trial(n, rho, 100000 * n + int(rho * 10000) + i) for i in range(30)]
            fixed, calibrated = np.asarray(trials).T / 200
            print(f"{n:6} {rho:12.1f} {fixed.mean():10.3f}% {calibrated.mean():15.3f}%"
                  f" {(fixed - calibrated).mean():15.3f} {sum(fixed > calibrated):15}/30")


def persistence():
    print("\n2. Exhaustive six-step sequences. Threshold = 1.")
    print("risk levels, histories, original groups, extended groups, groups split")
    for levels in (2, 3):
        groups = defaultdict(set)
        for history in product(range(levels), repeat=6):
            first = next((i for i, risk in enumerate(history, 1) if risk >= 1), None)
            # At fixed length, sum and endpoint difference encode mean and slope exactly.
            key = max(history), sum(history), history[-1] - history[0], first
            longest = current = 0
            for risk in history:
                current = current + 1 if risk >= 1 else 0
                longest = max(longest, current)
            groups[key].add(longest)
        print(levels, levels ** 6, len(groups), sum(map(len, groups.values())),
              sum(len(values) > 1 for values in groups.values()))
    print("Counts describe distinguishable summaries, not predictive accuracy.")


def cost():
    print("\n3. Hypothetical cost model for 10,000 requests. Miss costs 20, false block costs 1.")
    print("assumed attack share, cost A, cost B, savings from lower-cost option")
    for attacks in (200, 400, 1000):
        benign = 10000 - attacks
        a = attacks * 0.04 * 20 + benign * 0.06
        b = attacks * 0.10 * 20 + benign * 0.01
        print(f"{attacks / 100:.0f}% {a:.0f} {b:.0f} {abs(a - b):.0f}")
    threshold = (0.06 - 0.01) / (20 * (0.10 - 0.04) + 0.06 - 0.01)
    print(f"Break-even attack share under these assumptions: {threshold:.2%}")


if __name__ == "__main__":
    print("NumPy", np.__version__)
    false_alarms()
    persistence()
    cost()
