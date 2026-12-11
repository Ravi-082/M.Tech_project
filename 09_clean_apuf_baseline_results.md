
# 09 - Clean APUF Baseline Results

## 1. Experiment objective

Establish the clean-data machine-learning modeling attack
baseline against a simulated 64-stage Arbiter PUF.

## 2. Experimental configuration

| Parameter | Value |
|---|---|
| PUF architecture | Simulated Arbiter PUF |
| Number of stages | 64 |
| Total CRPs | 10,000 |
| PUF seed | 42 |
| Challenge seed | 123 |
| Attack | Logistic Regression |
| Solver | LBFGS |
| Maximum iterations | 2,000 |
| Random state | 42 |

## 3. Dataset split

| Split | Samples |
|---|---:|
| Training | 7,000 |
| Validation | 1,500 |
| Testing | 1,500 |

Stratified splitting was used with random state 42.

The model was fitted only on the training data.
Validation and test data were not used for fitting.

## 4. Final test results

| Metric | Result |
|---|---:|
| Accuracy | 98.93% |
| Balanced accuracy | 98.92% |
| ROC-AUC | 99.98% |

### Confusion matrix

| Actual / Predicted | 0 | 1 |
|---|---:|---:|
| 0 | 673 | 8 |
| 1 | 8 | 811 |

Correct predictions: 1,484

Incorrect predictions: 16

## 5. Validation results

| Metric | Result |
|---|---:|
| Accuracy | 99.20% |
| Balanced accuracy | 99.19% |
| ROC-AUC | 99.98% |

## 6. Interpretation

Logistic Regression achieved approximately 98.93%
accuracy on the held-out test set.

This indicates that the simulated APUF response function
is highly learnable using its parity feature representation.

The result is consistent with the linear structure of
the simulated APUF delay model.

## 7. Limitations

1. Only one simulated PUF instance was evaluated.
2. Only one CRP dataset size was evaluated.
3. No physical PUF or FPGA implementation was tested.
4. The experiment does not establish resistance or
   vulnerability of other PUF architectures.
5. Independent PUF seeds and stronger attack models
   are required for broader conclusions.

## 8. Reproducibility

Dataset:
`data/raw/apuf_n64_10000_seed42.npz`

Attack implementation:
`src/attacks/logistic_regression_attack.py`

Experiment runner:
`src/attacks/run_baseline_attack.py`

Saved machine-readable results:
`results/metrics/apuf_lr_baseline.json`

The dataset and generated metrics are excluded from Git
by the current .gitignore configuration. They can be
recreated by running the dataset-generation and attack
scripts.

## 9. Research status

Status: Initial clean-data baseline completed.

Next:
- Evaluate multiple independent PUF seeds.
- Evaluate different CRP dataset sizes.
- Implement additional modeling attacks.
- Compare clean and protected information-release
  conditions only after defining the protection model.
