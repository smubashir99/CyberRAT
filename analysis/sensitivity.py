"""
CRAF weight sensitivity analysis.
Scores every possible answer profile (3^10 = 59,049) under different weights
and counts how many profiles keep the same risk band.
Run:  python sensitivity.py
"""
import itertools
import random

# CRAF weights (C1..C10) and Irish SME adoption rates (%) from MTU/NCSC 2025
WEIGHTS  = [10, 10, 10, 9, 9, 8, 9, 9, 8, 7]
ADOPTION = [26, 39, 22, 26, 35, 38, 12, 30, 39, 24]
LEVELS   = [0, 0.5, 1]          # not in place, partly, in place

def score(profile, weights):
    return sum(c * w for c, w in zip(profile, weights)) / sum(weights) * 10

def band(s):
    if s < 4: return "Critical"
    if s < 6: return "High"
    if s < 8: return "Medium"
    return "Low"

profiles = list(itertools.product(LEVELS, repeat=10))
base = [band(score(p, WEIGHTS)) for p in profiles]

def same_band(weights):
    same = sum(band(score(p, weights)) == b for p, b in zip(profiles, base))
    return same / len(profiles) * 100

print("Profiles:", len(profiles))

# 1) one weight +1 or -1 at a time (20 runs)
runs = []
for i in range(10):
    for d in (+1, -1):
        w = WEIGHTS.copy(); w[i] += d
        runs.append(same_band(w))
print(f"One weight +/-1: worst {min(runs):.1f}%")

# 2) all weights x random factor 0.8-1.2 (300 runs)
random.seed(42)
runs = []
for _ in range(300):
    w = [x * random.uniform(0.8, 1.2) for x in WEIGHTS]
    runs.append(same_band(w))
print(f"Random +/-20%: mean {sum(runs)/len(runs):.1f}%  range {min(runs):.1f}-{max(runs):.1f}%")

# 3) weights proportional to adoption gap (100 - adoption), rescaled to sum 89
gap = [100 - a for a in ADOPTION]
gap_w = [g / sum(gap) * 89 for g in gap]
print(f"Adoption-gap weights: {same_band(gap_w):.1f}%")

# 4) equal weights
print(f"Equal weights: {same_band([1]*10):.1f}%")

# profiles close to a band edge (within 0.2 points of 4, 6 or 8)
near = sum(any(abs(score(p, WEIGHTS) - e) < 0.2 for e in (4, 6, 8)) for p in profiles)
print(f"Within 0.2 of a band edge: {near/len(profiles)*100:.1f}%")

# Cafe Brid case study profiles
A001 = [1, 0, 0, 0.5, 0.5, 1, 0, 0, 1, 0]
A002 = [1, 1, 0, 1, 0.5, 1, 0, 0.5, 1, 0]
for name, p in (("A001", A001), ("A002", A002)):
    b0 = band(score(p, WEIGHTS)); keep = 0; scores = []
    random.seed(7)
    for _ in range(2000):
        w = [x * random.uniform(0.8, 1.2) for x in WEIGHTS]
        s = score(p, w); scores.append(s); keep += band(s) == b0
    print(f"{name}: base {score(p, WEIGHTS):.2f} {b0}; keeps band {keep/20:.1f}%; "
          f"range {min(scores):.2f}-{max(scores):.2f}; gap {score(p, gap_w):.2f} "
          f"{band(score(p, gap_w))}; equal {score(p, [1]*10):.2f} {band(score(p, [1]*10))}")
