# 13. Comparison of Three PUF Modeling Attacks

## 1. Objective

Compare three machine-learning modeling attacks against
a simulated 64-stage Arbiter Physical Unclonable Function:

1. Logistic Regression
2. Multi-Layer Perceptron
3. XGBoost

All three attacks use the same dataset and identical
training, validation and testing partitions.

## 2. Experimental Dataset

- PUF architecture: 64-stage simulated APUF
- Number of CRPs: 10,000
- Feature dimensions: 65
- Training samples: 7,000
- Validation samples: 1,500
- Test samples: 1,500
- Split: Stratified 70:15:15
- Random state: 42

## 3. Attack Configurations

### Logistic Regression

- Solver: LBFGS
- Maximum iterations: 2,000
- Random state: 42

### Multi-Layer Perceptron

- Hidden layers: (128, 64)
- Activation: ReLU
- Optimizer: Adam
- Batch size: 256
- Maximum iterations: 500
- Learning rate: 0.001
- Random state: 42

### XGBoost

- Number of estimators: 300
- Maximum tree depth: 5
- Learning rate: 0.05
- Subsample: 0.8
- Column subsampling: 0.8
- Objective: Binary logistic
- Evaluation metric: Log loss
- Tree method: Histogram
- Device: CPU
- Number of CPU threads: 8
- Random state: 42

## 4. Test Results

| Metric | Logistic Regression | MLP | XGBoost |
|---|---:|---:|---:|
| Accuracy | 98.93% | 96.60% | 91.40% |
| Balanced Accuracy | 98.92% | 96.53% | 91.30% |
| ROC-AUC | 99.9767% | 99.6703% | 97.6683% |
| Training Time | 0.017 s | 1.415 s | 0.460 s |

## 5. Validation Results

| Metric | Logistic Regression | MLP | XGBoost |
|---|---:|---:|---:|
| Accuracy | 99.20% | 96.67% | 91.73% |
| Balanced Accuracy | 99.19% | 96.65% | 91.48% |
| ROC-AUC | 99.9826% | 99.6907% | 97.8965% |

## 6. Software Environment

- Python: 3.10.12
- NumPy: 2.2.6
- Scikit-learn: 1.7.2
- XGBoost: 3.2.0

## 7. Observations

1. Logistic Regression achieved the highest test accuracy.
2. MLP achieved the second-highest test accuracy.
3. XGBoost achieved 91.40% test accuracy with the
   evaluated hyperparameter configuration.
4. All three models achieved ROC-AUC values above 0.97.
5. Logistic Regression had the lowest training time.

## 8. Interpretation

The simulated APUF uses a linear delay-difference model
represented by parity features. Logistic Regression
therefore learns the response relationship effectively.

The lower XGBoost performance may be related to the
current tree configuration and the structure of the
simulated APUF feature-response relationship.

These results do not establish that XGBoost is generally
weaker against physical PUF architectures.

## 9. Limitations

- Only one simulated PUF instance was evaluated.
- Only one CRP dataset size was used.
- Only one XGBoost hyperparameter configuration was tested.
- No independent XGBoost multi-seed experiment was performed.
- No physical FPGA or silicon validation was performed.
- Training times are specific to the experimental server.

## 10. Conclusion

The initial comparison identifies Logistic Regression
as the strongest of the three evaluated attacks.

Further hyperparameter tuning and multi-seed experiments
are required before establishing robust attacker
performance for subsequent protection experiments.
