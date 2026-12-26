"""Check simulation recovery over many seeds and HC3 against a matrix formula."""
import numpy as np
from stages import simulate, fit

x, y, _ = simulate(n=200)
b, se = fit(x, y)
a = np.linalg.inv(x.T @ x)
u = y - x @ a @ x.T @ y
h = np.diag(x @ a @ x.T)
for j in range(y.shape[1]):
    meat = x.T @ np.diag((u[:, j] / (1 - h)) ** 2) @ x
    assert np.isclose(se[j] ** 2, (a @ meat @ a)[1, 1])
for carry in [.35, 1.]:
    errors = []
    for seed in range(200):
        x, y, truth = simulate(seed, carry=carry)
        b, se = fit(x, y)
        errors.append(b[-1] - truth[-1])
    print("carry", carry, "mean signed error", round(float(np.mean(errors)), 5))
    assert abs(np.mean(errors)) < .01
