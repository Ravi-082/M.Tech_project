# 15. Multi-Seed Comparison of Three Machine-Learning Modeling Attacks Against Arbiter PUF

## 1. Experiment Overview

This experiment evaluates three machine-learning modeling attacks against a simulated 64-stage Arbiter Physical Unclonable Function (APUF).

The objective is to establish a reproducible clean baseline before investigating protection mechanisms based on Differential Privacy (DP).

The three evaluated attackers are:

1. Logistic Regression
2. Multi-Layer Perceptron (MLP)
3. Extreme Gradient Boosting (XGBoost)

The experiment evaluates attack performance across different Challenge-Response Pair (CRP) dataset sizes and five independently initialized simulated APUF instances.

**Important:** All results in this document are from software simulation. They are not measurements from physical PUF hardware or FPGA implementations.

## 2. Experimental Objectives

The experiment was designed to:

- Compare the modeling performance of three different machine-learning attackers.
- Examine how the number of available CRPs affects attack accuracy.
- Evaluate consistency across multiple simulated PUF instances.
- Compare classification accuracy, balanced accuracy and ROC-AUC.
- Measure model training time.
- Establish a clean baseline for subsequent PUF protection experiments.

## 3. Experimental Environment

| Parameter | Configuration |
|---|---|
| Operating system | Linux |
| Python | 3.10.12 |
| NumPy | 2.2.6 |
| SciPy | 1.15.3 |
| Scikit-learn | 1.7.2 |
| XGBoost | 3.2.0 |
| PUF architecture | 64-stage simulated APUF |
| Execution | CPU |
| Dataset type | Synthetic CRP dataset |

The experiment was executed using the project's Python virtual environment.

## 4. PUF Simulation Configuration

The experiment used five PUF initialization seeds:

`101, 102, 103, 104, 105`

The challenge-generation seed was fixed at:

`2026`

The number of CRPs was varied across five dataset sizes:

| Dataset | Number of CRPs |
|---|---:|
| D1 | 5,000 |
| D2 | 10,000 |
| D3 | 25,000 |
| D4 | 50,000 |
| D5 | 100,000 |

Each simulated PUF instance was evaluated at all five dataset sizes.

This resulted in:

- 5 simulated PUF instances
- 5 CRP dataset sizes
- 25 experimental conditions
- 3 attack models per condition
- 75 individual model evaluations

The same challenge-generation seed was used across PUF instances. Within a given PUF instance, the smaller CRP datasets are prefixes of the larger generated challenge sequence.

This provides a controlled comparison across dataset sizes, although the different dataset sizes are therefore not independent samples.

## 5. Dataset Splitting and Evaluation Protocol

Each dataset was divided using stratified sampling.

| Partition | Percentage |
|---|---:|
| Training | 70% |
| Validation | 15% |
| Testing | 15% |

The random state was fixed at 42.

All three attackers received identical training, validation and test partitions within each experimental condition.

The models were trained using the training partition. Validation data were used for performance assessment. The test partition was kept separate from hyperparameter selection.

The hyperparameters were fixed before evaluating the fresh PUF instances used in this experiment. XGBoost hyperparameters had previously been selected using a separate validation-based tuning experiment.

## 6. Attack Model Configurations

### 6.1 Logistic Regression

| Parameter | Value |
|---|---|
| Solver | lbfgs |
| Maximum iterations | 2,000 |
| Random state | 42 |

Implementation:

`src/attacks/logistic_regression_attack.py`

### 6.2 Multi-Layer Perceptron

| Parameter | Value |
|---|---|
| Hidden layers | (128, 64) |
| Activation | ReLU |
| Optimizer | Adam |
| Batch size | 256 |
| Learning rate | 0.001 |
| Alpha | 0.0001 |
| Maximum iterations | 500 |
| Early stopping | False |
| Random state | 42 |
| Feature scaling | StandardScaler |

Implementation:

`src/attacks/mlp_attack.py`

The scaler is part of the model pipeline and is fitted using training data only.

### 6.3 XGBoost

| Parameter | Value |
|---|---|
| Number of estimators | 500 |
| Maximum depth | 3 |
| Learning rate | 0.1 |
| Subsample | 0.8 |
| Column sampling | 0.8 |
| Objective | binary:logistic |
| Evaluation metric | logloss |
| Tree method | hist |
| Device | CPU |
| Number of threads | 8 |
| Random state | 42 |

Implementation:

`src/attacks/xgboost_attack.py`

## 7. Evaluation Metrics

The following metrics were recorded.

### 7.1 Accuracy

Measures the proportion of correctly classified responses.

### 7.2 Balanced Accuracy

Measures the average recall across the two response classes. It is useful when class distributions are not perfectly balanced.

### 7.3 ROC-AUC

Measures the ability of the classifier to distinguish between the two response classes across classification thresholds.

### 7.4 Training Time

Measures the time required to fit each model on the training partition.

### 7.5 Statistical Summary

For each model and CRP size, the experiment calculated:

- Mean test accuracy
- Standard deviation of test accuracy
- 95% confidence interval for test accuracy
- Mean test balanced accuracy
- Mean test ROC-AUC
- Mean training time

The confidence intervals were calculated using the Student's t-distribution across the five simulated PUF instances, with four degrees of freedom.

These intervals describe variation across the five simulator initializations under this experimental setup. They do not represent variation across physical devices.

## 8. Experimental Results

### 8.1 Test Accuracy

The following table reports mean test accuracy across the five simulated PUF instances.

| CRPs | Logistic Regression | MLP | XGBoost |
|---:|---:|---:|---:|
| 5,000 | **98.480%** | 95.707% | 92.640% |
| 10,000 | **99.267%** | 96.587% | 94.453% |
| 25,000 | **99.579%** | 97.712% | 95.067% |
| 50,000 | **99.709%** | 98.365% | 95.848% |
| 100,000 | **99.844%** | 98.768% | 96.025% |

### 8.2 Standard Deviation and 95% Confidence Intervals

All values below are percentages.

| Model | CRPs | Mean Accuracy | SD | 95% CI Lower | 95% CI Upper |
|---|---:|---:|---:|---:|---:|
| LR | 5,000 | 98.480 | 0.722 | 97.584 | 99.376 |
| LR | 10,000 | 99.267 | 0.240 | 98.968 | 99.565 |
| LR | 25,000 | 99.579 | 0.156 | 99.385 | 99.772 |
| LR | 50,000 | 99.709 | 0.046 | 99.653 | 99.766 |
| LR | 100,000 | 99.844 | 0.048 | 99.785 | 99.903 |
| MLP | 5,000 | 95.707 | 0.973 | 94.499 | 96.914 |
| MLP | 10,000 | 96.587 | 0.723 | 95.689 | 97.485 |
| MLP | 25,000 | 97.712 | 0.069 | 97.626 | 97.798 |
| MLP | 50,000 | 98.365 | 0.121 | 98.216 | 98.515 |
| MLP | 100,000 | 98.768 | 0.264 | 98.440 | 99.096 |
| XGBoost | 5,000 | 92.640 | 0.930 | 91.485 | 93.795 |
| XGBoost | 10,000 | 94.453 | 0.553 | 93.767 | 95.139 |
| XGBoost | 25,000 | 95.067 | 0.393 | 94.578 | 95.555 |
| XGBoost | 50,000 | 95.848 | 0.201 | 95.599 | 96.097 |
| XGBoost | 100,000 | 96.025 | 0.282 | 95.675 | 96.375 |

### 8.3 Test Balanced Accuracy

| CRPs | Logistic Regression | MLP | XGBoost |
|---:|---:|---:|---:|
| 5,000 | **98.472%** | 95.648% | 92.518% |
| 10,000 | **99.282%** | 96.572% | 94.403% |
| 25,000 | **99.569%** | 97.688% | 94.961% |
| 50,000 | **99.705%** | 98.341% | 95.768% |
| 100,000 | **99.841%** | 98.755% | 95.962% |

### 8.4 Test ROC-AUC

| CRPs | Logistic Regression | MLP | XGBoost |
|---:|---:|---:|---:|
| 5,000 | 0.99939 | 0.99366 | 0.98314 |
| 10,000 | 0.99984 | 0.99666 | 0.98970 |
| 25,000 | 0.99995 | 0.99838 | 0.99273 |
| 50,000 | 0.99997 | 0.99918 | 0.99444 |
| 100,000 | 0.99999 | 0.99951 | 0.99517 |

### 8.5 Average Training Time

| CRPs | Logistic Regression | MLP | XGBoost |
|---:|---:|---:|---:|
| 5,000 | 0.010 s | 0.841 s | 0.313 s |
| 10,000 | 0.027 s | 1.415 s | 0.339 s |
| 25,000 | 0.035 s | 2.829 s | 0.539 s |
| 50,000 | 0.061 s | 4.998 s | 0.744 s |
| 100,000 | 0.184 s | 13.627 s | 1.578 s |

Training times are environment-specific measurements and should not be interpreted as hardware-independent performance guarantees.

## 9. Results Analysis

### 9.1 Effect of CRP Dataset Size

All three models demonstrated improved test performance as the number of available CRPs increased.

This indicates that additional challenge-response observations provide more information for learning the response behavior of the simulated APUF.

### 9.2 Logistic Regression Performance

Logistic Regression achieved the highest test accuracy, balanced accuracy and ROC-AUC across all five CRP sizes.

At 100,000 CRPs, it achieved:

- Mean test accuracy: 99.844%
- Mean balanced accuracy: 99.841%
- Mean ROC-AUC: 0.99999
- Mean training time: 0.184 seconds

This result is consistent with the linear structure of the simulated APUF response in the parity-feature representation.

It should not be interpreted as evidence that Logistic Regression is universally the strongest attack against every physical PUF architecture.

### 9.3 MLP Performance

The MLP achieved increasingly strong performance as the CRP dataset size increased.

At 100,000 CRPs, it achieved:

- Mean test accuracy: 98.768%
- Mean balanced accuracy: 98.755%
- Mean ROC-AUC: 0.99951
- Mean training time: 13.627 seconds

The results demonstrate that a neural-network-based modeling attack can also learn the simulated APUF response with high accuracy.

### 9.4 XGBoost Performance

XGBoost achieved lower test accuracy than the other two models under the selected configuration.

At 100,000 CRPs, it achieved:

- Mean test accuracy: 96.025%
- Mean balanced accuracy: 95.962%
- Mean ROC-AUC: 0.99517
- Mean training time: 1.578 seconds

Its performance nevertheless improved as the CRP dataset size increased.

The observed ranking is specific to the selected simulator, features, hyperparameters and experimental conditions. Further model tuning and architecture-specific testing may change the ranking.

### 9.5 Overall Interpretation

The three modeling attacks demonstrate that the simulated APUF is highly susceptible to machine-learning modeling.

The results provide a clean reference point for future experiments investigating mechanisms intended to reduce the information available to an attacker.

## 10. Relevance to Differential Privacy-Based PUF Protection

This experiment establishes the unprotected modeling-attack baseline.

The next research stage will investigate whether a formally defined protection mechanism can reduce an attacker's ability to model the PUF while maintaining acceptable authentication reliability.

Future protected experiments should compare against these clean baseline results using the same attack families and comparable evaluation conditions.

The protection study must distinguish between:

1. Protecting an offline CRP dataset released to an external party.
2. Protecting information exposed through a live PUF authentication interface.
3. Protecting a hardware-assisted implementation.

Differential Privacy applied to an offline dataset does not automatically protect a live physical PUF interface.

Any proposed DP mechanism must define its privacy unit, adjacency relation, sensitivity, epsilon, delta, composition and actual information-release mechanism.

Attack resistance must also be evaluated alongside authentication reliability, including false acceptance rate, false rejection rate, equal error rate and response reliability where applicable.

## 11. Limitations

The following limitations must be considered before drawing broader conclusions.

1. **Simulation-only evaluation:** The current results come from an analytical software APUF model, not a physical PUF device.

2. **Limited PUF instances:** Only five independently initialized simulated instances were evaluated.

3. **Single architecture:** The experiment focuses on a 64-stage APUF. It does not establish results for XOR APUFs, interpose PUFs or other architectures.

4. **Controlled challenge generation:** The same challenge-generation seed was used across PUF instances, and smaller datasets are prefixes of larger challenge sequences.

5. **Limited model configurations:** Only the specified configurations were evaluated. Other hyperparameters and attack methods may achieve different results.

6. **No environmental variation:** Temperature, voltage, aging and physical measurement noise were not included in this software experiment.

7. **No authentication reliability analysis:** The experiment measures modeling accuracy, balanced accuracy, ROC-AUC and training time. It does not yet evaluate false acceptance, false rejection or environmental reliability.

8. **Confidence interval limitations:** The 95% confidence intervals are based on five simulator initializations and should be interpreted cautiously.

9. **No FPGA implementation:** Hardware resource utilization, latency and power consumption have not been measured.

10. **No differential privacy mechanism evaluated:** These are clean baseline results only.

## 12. Reproducibility

Main experiment script:

`src/experiments/compare_three_attacks_multiseed.py`

Related attack implementations:

- `src/attacks/logistic_regression_attack.py`
- `src/attacks/mlp_attack.py`
- `src/attacks/xgboost_attack.py`

Related APUF implementation:

- `src/puf/apuf.py`
- `src/features/parity_features.py`

The experiment was executed using:

```bash
python -m src.experiments.compare_three_attacks_multiseed
```

The pilot experiment was executed using:

```bash
python -m src.experiments.compare_three_attacks_multiseed --pilot
```

### Generated Results

Individual full experiment results:

- `results/metrics/three_attack_multiseed_full.json`
- `results/metrics/three_attack_multiseed_full.csv`

Aggregated full experiment results:

- `results/metrics/three_attack_multiseed_summary_full.json`
- `results/metrics/three_attack_multiseed_summary_full.csv`

Pilot results:

- `results/metrics/three_attack_multiseed_pilot.json`
- `results/metrics/three_attack_multiseed_pilot.csv`
- `results/metrics/three_attack_multiseed_summary_pilot.json`
- `results/metrics/three_attack_multiseed_summary_pilot.csv`

The experiment generated 75 individual model evaluations and 15 aggregate result groups.

## 13. Conclusion

The multi-seed experiment establishes a reproducible clean modeling-attack baseline for the simulated 64-stage APUF.

Across five simulated instances and five CRP dataset sizes, all three evaluated models demonstrated substantial modeling capability.

Logistic Regression achieved the highest mean test accuracy under the current simulation and feature representation, reaching 99.844% at 100,000 CRPs. MLP and XGBoost also achieved high ROC-AUC values.

These results establish the unprotected reference against which future PUF protection mechanisms can be evaluated.

The next stage is to investigate a clearly defined protection mechanism, establish its formal privacy properties and measure the trade-off between attack resistance and legitimate authentication reliability.

---

**Research status:** Clean multi-seed, three-model software baseline completed.

**Evidence classification:** Simulated APUF experiments; no physical-device or FPGA validation claimed.
