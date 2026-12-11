
# 11 - Challenge-Seed Robustness Results

## 1. Objective

Evaluate the effect of challenge sampling on Logistic
Regression modeling attacks against simulated 64-stage APUFs.

## 2. Experimental configuration

| Parameter | Value |
|---|---|
| PUF architecture | Simulated 64-stage APUF |
| PUF seeds | 42, 43, 44, 45, 46 |
| Challenge seeds | 123, 456, 789 |
| CRP sizes | 5K, 10K, 25K, 50K, 100K |
| Attack | Logistic Regression |
| Training split | 70% |
| Validation split | 15% |
| Test split | 15% |
| Split random state | 42 |
| Total experiments | 75 |

The experiment crosses five PUF weight configurations
with three challenge-generation configurations.

## 3. Aggregate test accuracy

| CRPs | Mean accuracy | Standard deviation | Runs |
|---:|---:|---:|---:|
| 5,000 | 98.88% | 0.34% | 15 |
| 10,000 | 99.23% | 0.26% | 15 |
| 25,000 | 99.55% | 0.10% | 15 |
| 50,000 | 99.74% | 0.06% | 15 |
| 100,000 | 99.84% | 0.04% | 15 |

Standard deviations are calculated across the 15 runs
at each CRP size.

## 4. Main observations

1. Attack accuracy increases with the number of observed CRPs.
2. Mean test accuracy remains above 98.8% at all tested sizes.
3. Observed variation across runs decreases as CRP size increases.
4. The attack maintains very high ROC-AUC across the tested
   conditions.
5. The results remain consistent with the earlier
   multi-seed experiment.

## 5. Comparison with the initial multi-seed experiment

| CRPs | Previous mean | Current mean |
|---:|---:|---:|
| 5,000 | 98.93% | 98.88% |
| 10,000 | 99.29% | 99.23% |
| 25,000 | 99.56% | 99.55% |
| 50,000 | 99.70% | 99.74% |
| 100,000 | 99.85% | 99.84% |

The two experiments show similar aggregate accuracy trends.

## 6. Interpretation

The tested challenge-generation seeds do not materially
change the overall conclusion.

Logistic Regression achieves consistently high prediction
accuracy against the implemented simulated APUF.

This supports the use of the clean APUF as a baseline for
subsequent protection experiments.

## 7. Limitations

1. Only five PUF weight configurations were evaluated.
2. Only three challenge-generation seeds were evaluated.
3. All experiments use a mathematical APUF simulator.
4. The data-split random state was fixed at 42.
5. These results do not represent physical-device variation.
6. No protection mechanism has yet been evaluated.

## 8. Reproducibility

Experiment implementation:

`src/experiments/challenge_seed_robustness.py`

PUF implementation:

`src/puf/apuf.py`

Attack implementation:

`src/attacks/logistic_regression_attack.py`

Generated results:

`results/metrics/challenge_seed_robustness.csv`

`results/metrics/challenge_seed_robustness.json`

## 9. Conclusion

The 75 experiments establish that the simulated APUF
remains highly learnable across the tested PUF seeds,
challenge seeds and CRP dataset sizes.

Status: Challenge-seed robustness experiment completed.
