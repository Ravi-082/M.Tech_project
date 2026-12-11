# 12. MLP Modeling Attack Results

## 1. Objective

Evaluate a Multi-Layer Perceptron (MLP) modeling attack
against the simulated 64-stage Arbiter PUF (APUF).

Compare its performance with Logistic Regression (LR)
using the same dataset and train-validation-test split.

## 2. Experimental Configuration

- PUF: 64-stage simulated APUF
- Dataset: 10,000 CRPs
- Training samples: 7,000
- Validation samples: 1,500
- Test samples: 1,500
- Split: Stratified 70:15:15
- Random state: 42

### MLP architecture

- Hidden layers: 128 and 64 neurons
- Activation: ReLU
- Optimizer: Adam
- Batch size: 256
- Maximum iterations: 500
- Learning rate: 0.001
- Early stopping: Disabled
- Random state: 42

## 3. Experimental Results

### Test-set performance

| Metric | Logistic Regression | MLP |
|---|---:|---:|
| Accuracy | 98.93% | 96.60% |
| Balanced Accuracy | 98.92% | 96.53% |
| ROC-AUC | 99.9767% | 99.6703% |
| Training Time | 0.016 s | 1.415 s |

### Validation performance

| Metric | Logistic Regression | MLP |
|---|---:|---:|
| Accuracy | 99.20% | 96.67% |
| Balanced Accuracy | 99.19% | 96.65% |
| ROC-AUC | 99.9826% | 99.6907% |

MLP converged after 37 iterations.

## 4. Observations

1. Logistic Regression achieved higher test accuracy than MLP.
2. MLP achieved 96.60% test accuracy.
3. Both models achieved high ROC-AUC values.
4. The MLP did not outperform Logistic Regression in this experiment.

## 5. Interpretation

The simulated APUF generates responses using a linear
delay-difference model represented by parity features.
Therefore, Logistic Regression can learn the underlying
relationship effectively.

The MLP's lower performance does not establish that
neural-network attacks are generally weaker against APUFs.
Further experiments involving architecture selection,
hyperparameter tuning, larger datasets and independent
PUF configurations are required.

## 6. Limitations

- Results are from a software-simulated APUF.
- Only one MLP configuration was evaluated.
- Results use one PUF seed and one challenge-generation seed.
- No physical FPGA or silicon validation was performed.
- Training time depends on the experimental machine.

## 7. Conclusion

Logistic Regression achieved 98.93% test accuracy,
while MLP achieved 96.60%.

These results establish an initial neural-network
comparison baseline for subsequent PUF modeling
attack and protection experiments.
