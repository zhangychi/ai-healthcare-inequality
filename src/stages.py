"""Synthetic validation exercise. No participant data, health text or API calls."""
from pathlib import Path
import csv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["Literacy", "Input", "Reply", "Appraisal", "Input minus reply"]


def simulate(seed=713, n=1800, carry=.35):
    rng = np.random.default_rng(seed)
    site = rng.integers(3, size=n)
    age = rng.normal(size=n)
    education = rng.normal(size=n) + .20 * site - .15 * age
    literacy = .40 * education + .18 * age + .15 * site + rng.normal(size=n)
    entry = .60 * literacy + .12 * education + rng.normal(size=n)
    # The simulated response inherits only part of the input gradient.
    reply = carry * entry + .2 * site + rng.normal(size=n)
    rating = .35 * reply + .25 * literacy + rng.normal(size=n)
    x = np.column_stack([np.ones(n), education, age, site == 1, site == 2])
    y = np.column_stack([literacy, entry, reply, rating, entry - reply])
    truth = np.array([.4, .36, .36 * carry, .35 * .36 * carry + .1, .36 * (1 - carry)])
    return x, y, truth


def fit(x, y):
    """OLS education coefficient and HC3 SE for each column of y."""
    if np.linalg.matrix_rank(x) < x.shape[1]:
        raise ValueError("Design must have full column rank")
    inverse = np.linalg.pinv(x)
    coef = inverse @ y
    leverage = (x * inverse.T).sum(axis=1)
    if np.any(leverage >= 1 - 1e-10):
        raise ValueError("HC3 undefined at unit leverage")
    residual = (y - x @ coef) / (1 - leverage[:, None])
    se = np.sqrt(((inverse[1, :, None] * residual) ** 2).sum(axis=0))
    return coef[1], se


def main():
    (ROOT / "results").mkdir(exist_ok=True)
    with (ROOT / "results/simulation.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "measure", "truth", "estimate", "se", "low", "high"])
        for label, carry in [("partial", .35), ("full", 1.)]:
            x, y, truth = simulate(carry=carry)
            b, se = fit(x, y)
            # The paired contrast preserves the covariance of the two scores.
            assert np.isclose(b[4], b[1] - b[2])
            for name, values in zip(NAMES, zip(truth, b, se, b - 1.96 * se, b + 1.96 * se)):
                w.writerow([label, name] + [round(t, 6) for t in values])


if __name__ == "__main__":
    main()
