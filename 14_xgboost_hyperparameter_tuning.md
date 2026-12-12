# 14. XGBoost Hyperparameter Tuning

## 1. Objective

The objective of this experiment was to investigate whether the initial
XGBoost modeling attack could be improved through systematic
hyperparameter tuning on the simulated 64-stage Arbiter PUF dataset.

## 2. Dataset

- Dataset: apuf_n64_10000_seed42.npz
- Total samples: 10,000
- Feature count: 65
- Training samples: 7,000
- Validation samples: 1,500
- Reserved test samples: 1,500
- Split method: Stratified
- Random state: 42

The test partition was not used for hyperparameter selection.

## 3. Search Space

The experiment evaluated 12 configurations.

| Parameter | Values |
|---|---|
| n_estimators | 200, 500 |
| max_depth | 2, 3, 5 |
| learning_rate | 0.03, 0.10 |
| subsample | 0.8 |
| colsample_bytree | 0.8 |

Other settings:

- Objective: binary:logistic
- Evaluation metric: logloss
- Tree method: hist
- Device: CPU
- Number of threads: 8
- Random state: 42

## 4. Selection Criterion

Validation ROC-AUC was used as the primary model-selection metric.
Accuracy and balanced accuracy were also recorded.

## 5. Results

| Rank | Trees | Depth | Learning rate | Accuracy | Balanced accuracy | ROC-AUC |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 500 | 3 | 0.10 | 0.938667 | 0.937030 | 0.989872 |
| 2 | 500 | 2 | 0.10 | 0.945333 | 0.943630 | 0.989095 |
| 3 | 500 | 5 | 0.10 | 0.940000 | 0.937880 | 0.987030 |
| 4 | 500 | 5 | 0.03 | 0.918667 | 0.915498 | 0.981255 |
| 5 | 200 | 5 | 0.10 | 0.923333 | 0.921009 | 0.980326 |
| 6 | 200 | 3 | 0.10 | 0.915333 | 0.913064 | 0.977246 |
| 7 | 500 | 3 | 0.03 | 0.905333 | 0.902175 | 0.972510 |
| 8 | 200 | 2 | 0.10 | 0.902000 | 0.898627 | 0.970789 |
| 9 | 500 | 2 | 0.03 | 0.894667 | 0.890675 | 0.964566 |
| 10 | 200 | 5 | 0.03 | 0.888000 | 0.884075 | 0.961450 |
| 11 | 200 | 3 | 0.03 | 0.862000 | 0.856925 | 0.942122 |
| 12 | 200 | 2 | 0.03 | 0.830000 | 0.823786 | 0.916760 |

## 6. Selected Configuration

The highest validation ROC-AUC was obtained with:

- n_estimators: 500
- max_depth: 3
- learning_rate: 0.10
- subsample: 0.8
- colsample_bytree: 0.8

Validation results:

- Accuracy: 0.938667
- Balanced accuracy: 0.937030
- ROC-AUC: 0.989872
- Training time: approximately 0.283 seconds

## 7. Interpretation

Hyperparameter tuning improved the initial XGBoost validation
performance. The initial configuration achieved validation accuracy
of 0.917333 and ROC-AUC of 0.978965. The selected configuration
achieved validation accuracy of 0.938667 and ROC-AUC of 0.989872.

The results indicate that the initial XGBoost configuration was not
the strongest configuration within the tested search space.

Logistic Regression remains stronger in the earlier single-instance
comparison. This may be related to the linear structure of the
simulated APUF response in parity-feature space.

These results are preliminary and are limited to one simulated PUF
instance and one train-validation split. They do not establish
generalization across independent PUF instances.

## 8. Limitations and Next Steps

1. Evaluate the selected configuration across multiple PUF seeds.
2. Compare Logistic Regression, MLP, and tuned XGBoost under
   identical data conditions.
3. Report mean, standard deviation, and confidence intervals.
4. Evaluate additional CRP dataset sizes.
5. Preserve an independent final test protocol.
6. Investigate whether the results generalize beyond the current
   analytic APUF simulator.

## 9. Reproducibility

Experiment script:

src/experiments/tune_xgboost.py

Machine-readable results:

results/metrics/xgboost_tuning.json

Software versions are recorded in the JSON results.
