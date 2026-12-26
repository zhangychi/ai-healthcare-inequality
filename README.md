# Educational inequality in AI-mediated healthcare

*Manuscript under review · Tsinghua University*

[Survey example](demo/index.html) · [Analysis and assumptions](docs/methods.md) · [Python code](src/stages.py)

**If some people describe their symptoms more clearly than others, does the AI give them better replies?** Our study examines how education relates to the quality of both sides of the exchange and to how people assess the help they receive.

I helped design the study and wrote the JavaScript that connected the survey to a language model. The key was to keep each description, reply and rating together so we could compare stages within the same interaction.

> **What is shared here**  
> The survey uses fictional cases. All estimates below come from simulations. Participant text and findings from the manuscript remain private.

## Following one interaction

| Stage | Example from the offline survey |
| --- | --- |
| Description | “I noticed a headache after lunch yesterday. It comes and goes.” |
| Scripted reply | “How long does each episode last?” |
| Participant assessment | How relevant was the follow-up question? (1–5) |

What if someone switches cases before a reply arrives? The [JavaScript controller](demo/session.js) checks which request is still active. A [test](demo/session.test.js) deliberately returns the replies out of order and verifies that the second case keeps its own reply and rating.

## How much can the scoring rule change the result?

In a simulation, I set the association between education and description quality to be stronger than the association between education and reply quality. The difference between those slopes was **0.234**. I estimated it by subtracting each reply score from its paired description score and regressing the difference on education, adjusting for age and site.

![Across 200 simulations, systematic scoring error can reverse the sign of the education gradient difference](results/rating_error.svg)

Across 200 runs of 1,800 interactions each, random noise left the mean estimate at **0.234**. Giving the reply an extra 0.30 points per unit of education shifted it to **−0.066**, even though the replies themselves were unchanged.

**What remains open.** Would independent raters score the same replies differently if they could also see the original descriptions? A follow-up could randomly show or hide the description and compare ratings of identical replies. That would test whether context influences the score.

## Run the examples

Open `demo/index.html` locally to try both cases without a network connection. With Python 3.10+, inspect the saved simulation summaries without installing packages.

```bash
python run.py --summary
```

<details>
<summary><strong>Rebuild all four figures and check the survey logic</strong></summary>

```bash
python -m pip install -r requirements.txt
python run.py
```

Run `node demo/session.test.js` separately with Node.js 18+ for the survey tests.

| Question | Implementation | Output |
| --- | --- | --- |
| Can we recover a known gap? | [Paired regression and HC3 intervals](src/stages.py) | [Figure](results/figure.svg) · [Estimates](results/simulation.csv) |
| Does the gap vary by site? | [Site contrasts](src/sensitivity.py) | [Figure](results/sites.svg) · [Contrast](results/site_difference.csv) |
| Can scoring change the sign? | [Rater simulation](src/sensitivity.py) | [Figure](results/rating_error.svg) · [Estimates](results/rating_error.csv) |
| Which missing records matter? | [Selection simulation](src/sensitivity.py) | [Figure](results/missing.svg) · [Estimates](results/missing.csv) |

[Simulation design](docs/methods.md) · [Figure code](src/plot.py) · [Estimator checks](src/check.py) · [Sensitivity checks](src/audit.py)

</details>
