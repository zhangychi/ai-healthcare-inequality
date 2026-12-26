"""Check the sensitivity analyses against analytically known shifts."""
import csv
import numpy as np
from sensitivity import OUT


def read(filename):
    with (OUT / filename).open() as f:
        return list(csv.DictReader(f))


sites = read("sites.csv")
assert sum(int(r["n"]) for r in sites) == 1800
gap = float(sites[0]["estimate"]) - float(sites[2]["estimate"])
assert abs(gap - float(read("site_difference.csv")[0]["estimate"])) < 2e-6
ratings = read("rating_error.csv")
for r, drift in zip(ratings[1:], [0, .15, .30]):
    # Adding d*education to the response subtracts d from the paired slope.
    assert np.isclose(float(r["mean"]), float(ratings[1]["mean"]) - drift)
    assert np.isclose(float(r["sd"]), float(ratings[1]["sd"]))
missing = read("missing.csv")
assert missing[0]["mean"] == ratings[0]["mean"]
for r in ratings + missing:
    assert 0 <= float(r["coverage"]) <= 1
    assert int(r["repeats"]) == 200
print("Site counts, additive bias shifts and complete cases verified.")
