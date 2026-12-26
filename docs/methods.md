# Comparing education gradients across stages

[Project overview](../README.md) · [Survey source](../demo/session.js) · [Analysis code](../src/sensitivity.py)

## What the simulation tests

| Change to the analysis | Result | Interpretation |
| --- | --- | --- |
| [Set the true difference to zero](../results/simulation.csv) | 0.032 (95% interval −0.013 to 0.077) | Sampling variation can produce an apparent difference. |
| [Vary how scores carry over by site](../results/site_difference.csv) | A minus C was 0.364 | A pooled estimate can conceal variation across sites. |
| [Change how replies are scored](../results/rating_error.csv) | Mean estimate fell to −0.066 | Systematic error can change the sign. |
| [Select records on education and the gap](../results/missing.csv) | Mean estimate fell to 0.096 | The selection rule matters even at similar retention rates. |

The first two examples use single synthetic samples. The last two average 200 runs each.

## Measurement

The motivating study separated AI literacy, the quality of a user’s description, the quality of the generated reply and the user's own appraisal. The offline interface illustrates record linkage using two invented cases. Its relevance question is illustrative. It does not feed the statistical analysis.

## Simulation

The script creates 1,800 fictional observations in three unnamed sites. The parameter values are illustrative choices, unrelated to the manuscript estimates. Let E be a continuous education index, A a centered age proxy and S a site code (0, 1 or 2). A and each disturbance are independent standard normal draws.

```text
E         = 0.20 S − 0.15 A + noise
Literacy  = 0.40 E + 0.18 A + 0.15 S + noise
Input     = 0.60 Literacy + 0.12 E + noise
Reply     = c Input + 0.20 S + noise
Appraisal = 0.35 Reply + 0.25 Literacy + noise
```

The adjusted education slope for input is 0.60 × 0.40 + 0.12 = 0.36. The slope for reply is 0.36c. The paired difference is 0.36(1 − c). We set c to 0.35 and 1.00 to test positive and zero differences.

## Estimation and checks

Every regression includes an intercept, education, age and site indicators. All simulated scores use common arbitrary units. With a common design and common rows, regressing the score difference on these covariates gives the difference between the slopes exactly. Computing its standard error on the differenced outcome retains within-row dependence.

For each outcome, HC3 divides each residual by one minus its leverage before constructing the covariance matrix. Intervals use a normal approximation. The four estimates and contrast are correlated. The intervals are pointwise. A single interval can miss the known value, as the literacy interval does here. Across 200 seeds the mean signed contrast errors are 0.00163 and 0.00281, respectively.

## Recovery check

![Education slopes and the paired difference under partial carryover](../results/figure.svg)

| Synthetic scenario | Known difference | Estimated difference | 95% HC3 interval |
| --- | ---: | ---: | ---: |
| Partial carryover | 0.234 | 0.233 | 0.177 to 0.290 |
| Full carryover | 0.000 | 0.032 | −0.013 to 0.077 |

In the first scenario the estimator recovers the imposed gap closely. In the second, the interval includes zero. The scenarios use the same random draws. These checks establish how the estimator behaves under the specified assumptions. They cannot establish that an AI system reduces inequality.

## Does the gap vary by site?

I assigned three fictional sites different degrees of carryover from the input to the reply. The estimated input–reply gap was 0.332 at A, 0.138 at B and −0.032 at C. The direct A–C contrast was **0.364** (95% interval 0.220 to 0.508). These labels do not correspond to countries in the original study.

![Synthetic site contrasts with uncertainty intervals](../results/sites.svg)

[Site estimates](../results/sites.csv) · [A–C contrast](../results/site_difference.csv)

## Can an evaluator reverse the conclusion?

In 200 simulated samples, adding random error to the reply score made estimates more variable while leaving the mean gap close to 0.234. When I also added 0.30 points to the reply score per unit of education, the estimated gap reversed sign, averaging **−0.066**. This reversal follows from the imposed scoring rule. It demonstrates why a precise estimate can still be wrong.

[Scoring figure](../results/rating_error.svg) · [Scoring scenarios](../results/rating_error.csv) · [Simulation code](../src/sensitivity.py)

## What if some interactions cannot be scored?

I retained about three quarters of records under three mechanisms. With random removal, the average estimate was 0.236. When retention depended on both education and the latent input–reply gap, it fell to **0.096**. Comparing sample sizes alone would miss this problem.

![Missingness and complete-case bias in synthetic data](../results/missing.svg)

[Missingness results](../results/missing.csv)

## Boundaries

A real analysis would need to justify scale comparability, investigate missing ratings and consider how rater error could vary by language. Associations in an observational task cannot identify the causal effect of education. A rating collected immediately after a reply does not measure later behavior.

## Technical notes on the stress tests

**Site heterogeneity.** With seed 213, the carryover coefficients at sites A, B and C are 0.10, 0.55 and 1.00. The same latent equations generate the input. The three site regressions adjust for age and use separate intercepts. The standard error for the preselected A–C difference is the square root of the sum of the two squared standard errors, since the samples are independent.

**Rater sensitivity.** We repeat the partial-carryover scenario with seeds 0–199. For each seed, the noisy observed reply equals the underlying reply plus 0.8 times independent standard normal noise and d times education, where d is 0, 0.15 or 0.30. All three conditions reuse the same noise draw. The adjusted slope of input minus observed reply shifts by exactly −d relative to the noisy case with d = 0. Coverage refers to the latent gap of 0.234. Once systematic drift is added, the ordinary intervals target a different quantity.

**Incomplete records.** We draw one uniform random value per row and compare it to four retention probabilities. Write E for education and G for the latent input minus reply score.

| Scenario | Probability retained |
| --- | --- |
| Complete | 1 |
| Random loss | 0.75 |
| Education only | logistic(1.3 + 1.1 E) |
| Education and gap | logistic(1.3 + 0.8 E + 0.8 G) |

Each regression uses only retained rows. The last mechanism depends on the unseen score difference. It illustrates a possible failure mode, not an estimate of why records were missing in the research project. SD is the across-run sample standard deviation. Coverage is the fraction of 200 pointwise intervals containing the original population contrast.

## Code and data

- [Stage estimates](../results/simulation.csv) and [OLS and HC3 implementation](../src/stages.py)
- [Figure code](../src/plot.py), [estimator tests](../src/check.py) and [sensitivity checks](../src/audit.py)
- [JavaScript controller tests](../demo/session.test.js) cover invalid ratings, duplicate requests, late replies, resets, mismatched identifiers and retries. Run `node demo/session.test.js` with Node 18+.

[Back to project](../README.md)
