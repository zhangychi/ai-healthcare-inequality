"""Synthetic site heterogeneity, scoring bias and incomplete responses."""
import csv
from pathlib import Path
import numpy as np
from stages import fit, simulate

OUT = Path(__file__).resolve().parents[1] / "results"


def save(file, fields, rows):
    with (OUT / file).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields.split())
        for row in rows:
            writer.writerow([round(float(v), 6) if isinstance(v, (float, np.floating))
                             else v for v in row])


def contrast(X, entry, reply):
    b, se = fit(X, (entry - reply)[:, None])
    return b[0], b[0] - 1.96 * se[0], b[0] + 1.96 * se[0]


def sites():
    # Reuse identical errors and vary the fraction passed through to reply quality.
    x, y, _ = simulate(seed=213, carry=0)
    site = (x[:, 3] + 2 * x[:, 4]).astype(int)
    carry = np.array([.1, .55, 1.0])
    entry = y[:, 1]
    reply = y[:, 2] + carry[site] * entry
    rows = []
    for i, label in enumerate("ABC"):
        mask = site == i
        b, lo, hi = contrast(x[mask, :3], entry[mask], reply[mask])
        rows.append([label, int(mask.sum()), carry[i], .36 * (1-carry[i]), b, lo, hi])
    save("sites.csv", "site n carry truth estimate low high", rows)
    # Independent sites. Difference of two estimated slopes has additive variance.
    delta = rows[0][4] - rows[2][4]
    halfwidth = np.hypot(rows[0][6] - rows[0][4], rows[2][6] - rows[2][4])
    save("site_difference.csv", "contrast estimate low high",
         [["A minus C", delta, delta - halfwidth, delta + halfwidth]])


def resampling(repeats=200):
    risks = {}
    missing = {}
    for seed in range(repeats):
        x, y, truth = simulate(seed=seed)
        entry, reply = y[:, 1], y[:, 2]
        e = x[:, 1]
        rng = np.random.default_rng(seed + 8000)
        noise = rng.normal(size=len(x))
        # A rater can be imprecise or systematically score one group more highly.
        for name, weight, drift in [("Clean", 0, 0), ("Random noise", .8, 0),
                                    ("Drift +0.15", .8, .15), ("Drift +0.30", .8, .30)]:
            observed = reply + weight * noise + drift * e
            b, low, high = contrast(x, entry, observed)
            risks.setdefault(name, []).append([b, high-low, low <= truth[-1] <= high])
        u = rng.random(len(x))
        for label, p in [("Complete", np.ones(len(x))), ("Random loss", np.full(len(x), .75)),
                         ("Education only", sigmoid(1.3 + 1.1 * e)),
                         ("Education and gap", sigmoid(1.3 + .8 * e + .8 * (entry-reply)))]:
            keep = u < p
            b, low, high = contrast(x[keep], entry[keep], reply[keep])
            missing.setdefault(label, []).append([b, keep.mean(), low <= truth[-1] <= high])

    def summary(data):
        for key, values in data.items():
            estimates, other, coverage = np.array(values).T
            yield [key, repeats, estimates.mean(), estimates.mean() - truth[-1],
                   estimates.std(ddof=1), other.mean(), coverage.mean()]
    save("rating_error.csv", "scenario repeats mean bias sd mean_width coverage", summary(risks))
    save("missing.csv", "scenario repeats mean bias sd retained coverage", summary(missing))


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    sites()
    resampling()
