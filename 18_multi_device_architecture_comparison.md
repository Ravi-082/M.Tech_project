# 18. Multi-Device Architecture Comparison: D1 and D2

## 1. Research Objective

This experiment investigates alternative neural architectures for modeling multiple simulated Arbiter Physical Unclonable Functions (APUFs).

The objective is to establish reliable non-private multi-device machine-learning baselines before implementing device-level differential privacy.

The study compares:

- D1: Jointly trained device-specific linear heads.
- D2: Shared nonlinear feature extractor with device-specific linear heads.

The central research question is:

Can shared nonlinear representation learning improve multi-device APUF response prediction compared with independently parameterized device-specific linear models?

## 2. Dataset Description

The experiments use the existing multi-device APUF dataset.

| Parameter | Configuration |
|---|---:|
| Number of devices | 50 |
| APUF stages | 64 |
| Challenge samples per device | 5,000 |
| Feature dimensions | 65 |
| Training samples per device | 3,500 |
| Validation samples per device | 750 |
| Testing samples per device | 750 |

Dataset file:

`data/raw/multi_device_apuf_50_devices.npz`

The same challenge indices are used across devices.

The training, validation, and test partitions are disjoint. Test data are not used for model training or early stopping.

Total test observations: 37,500 device-challenge pairs.

## 3. D1: Device-Specific Linear Baseline

### 3.1 Architecture

D1 consists of 50 independent linear prediction heads.

Each device has its own weights and bias:

\[
z_d=w_d^T x+b_d
\]

The response probability is:

\[
P(y=1)=\sigma(z_d)
\]

Each model receives 65-dimensional APUF parity features.

### 3.2 Training Configuration

| Parameter | Value |
|---|---:|
| Optimizer | Adam |
| Learning rate | 0.001 |
| Batch size | 1,024 |
| Weight decay | 0.0001 |
| Maximum epochs | 200 |
| Early-stopping patience | 15 |
| Random seed | 42 |
| Parameters | 3,300 |

### 3.3 Results

| Metric | Mean | Standard deviation |
|---|---:|---:|
| Accuracy | 0.980133 | 0.005729 |
| Balanced accuracy | 0.979543 | 0.006271 |
| ROC-AUC | 0.998809 | 0.000597 |
| Log loss | 0.131755 | 0.006387 |

Accuracy range: 0.969333–0.993333.

D1 achieved approximately 98.01% mean per-device test accuracy.

## 4. D2: Shared Nonlinear Feature Extractor with Device-Specific Heads

### 4.1 Architecture

D2 uses a shared neural feature extractor and independent linear classification heads.

The shared representation is:

\[
h=f_\theta(x)
\]

The device-specific prediction is:

\[
z_d=w_d^T h+b_d
\]

The shared feature extractor consists of:

- Linear layer: 65 → 128.
- ReLU activation.
- Linear layer: 128 → 64.
- ReLU activation.

Each of the 50 devices has an independent linear head with 64 weights and one bias.

### 4.2 Training Configuration

| Parameter | Value |
|---|---:|
| Optimizer | Adam |
| Learning rate | 0.001 |
| Batch size | 1,024 |
| Weight decay | 0.0001 |
| Maximum epochs | 200 |
| Early-stopping patience | 15 |
| Random seed | 42 |
| Parameters | 19,954 |
| Epochs completed | 89 |
| Training time | 231.877 seconds |

The best checkpoint was selected using validation loss.

### 4.3 Results

| Metric | Mean | Standard deviation |
|---|---:|---:|
| Accuracy | 0.953813 | 0.007741 |
| Balanced accuracy | 0.952857 | 0.008031 |
| ROC-AUC | 0.993716 | 0.001589 |
| Log loss | 0.106201 | 0.014702 |

Accuracy range: 0.938667–0.968000.

D2 achieved approximately 95.38% mean per-device test accuracy.

## 5. Pooled Performance Comparison

| Metric | D1 | D2 |
|---|---:|---:|
| Accuracy | 0.980133 | 0.953813 |
| Balanced accuracy | 0.979543 | 0.953869 |
| ROC-AUC | 0.998809 | 0.993180 |
| Log loss | 0.131755 | 0.106201 |
| Parameters | 3,300 | 19,954 |

### 5.1 Main Observations

1. D1 achieves higher classification accuracy.
2. D1 achieves higher balanced accuracy.
3. D1 achieves higher ROC-AUC.
4. D2 achieves lower log loss.
5. D2 has approximately six times the number of parameters.
6. D2 requires substantially more training time.

The lower D2 log loss indicates better average probabilistic performance under the log-loss criterion, despite its lower classification accuracy.

## 6. Paired Device-Level Comparison

Both architectures were evaluated on the same 50 devices and test challenge indices.

| Metric | Devices favouring D1 | Devices favouring D2 |
|---|---:|---:|
| Accuracy | 50 | 0 |
| Balanced accuracy | 50 | 0 |
| ROC-AUC | 50 | 0 |
| Log loss | 1 | 49 |

For accuracy, balanced accuracy and ROC-AUC, D1 performed better on every device.

For log loss, D2 performed better on 49 devices.

The mean differences (D2 minus D1) were:

| Metric | Mean difference |
|---|---:|
| Accuracy | -0.026320 |
| Balanced accuracy | -0.026686 |
| ROC-AUC | -0.005093 |
| Log loss | -0.025554 |

These results indicate a consistent classification-performance advantage for D1 in this experimental run.

## 7. D2 Decision-Threshold Sensitivity Analysis

The default classification threshold was 0.5.

A second threshold was selected by maximizing balanced accuracy on validation data only.

Selected threshold:

\[
t=0.536181
\]

### 7.1 Test Results

| Metric | Threshold 0.5 | Threshold 0.536181 |
|---|---:|---:|
| Accuracy | 0.953813 | 0.953547 |
| Balanced accuracy | 0.953869 | 0.953506 |
| Sensitivity | 0.956451 | 0.951600 |
| Specificity | 0.951287 | 0.955412 |
| ROC-AUC | 0.993180 | 0.993180 |
| Log loss | 0.106201 | 0.106201 |

### 7.2 Interpretation

Validation-based threshold selection did not improve test accuracy or balanced accuracy.

The default threshold of 0.5 is therefore retained for the principal D2 results.

Changing the classification threshold does not change ROC-AUC or log loss because the underlying predicted probabilities remain unchanged.

## 8. Scientific Interpretation

The experiments provide several observations.

First, independently parameterized linear heads achieve strong response prediction performance across the 50 simulated APUF devices.

Second, introducing a shared nonlinear feature extractor did not improve classification performance in the current configuration.

Third, D2's lower log loss suggests that classification accuracy alone does not fully describe the quality of its predicted probabilities.

Fourth, D2 has more parameters but lower classification accuracy. This demonstrates that additional model capacity does not automatically translate into improved predictive performance.

One possible explanation is that the shared representation does not preserve the device-specific characteristics needed for accurate response prediction. Further experiments are necessary to investigate this hypothesis.

## 9. Experimental Limitations

The following limitations must be considered before drawing broader conclusions.

1. Both experiments currently use one random seed.
2. The dataset consists of simulated APUFs rather than physical FPGA measurements.
3. The models are non-private; no differential-privacy mechanism has been applied.
4. No membership-inference or model-extraction evaluation has been conducted for D1 or D2.
5. The current test protocol evaluates unseen challenges for devices represented during training, not previously unseen devices.
6. D1 and D2 have different parameter counts and optimization characteristics.
7. The comparison does not establish statistical significance across independent experimental repetitions.
8. The current experiments do not demonstrate resistance to machine-learning attacks against real physical PUF implementations.

These limitations must be addressed in subsequent research.

## 10. Implications for Device-Level Differential Privacy

The long-term research objective is to investigate device-level differential privacy.

The privacy unit is one complete PUF device contribution, rather than one individual challenge-response pair.

The proposed protection objective is:

\[
(\epsilon,\delta)\text{-Differential Privacy}
\]

The experiments documented here establish non-private reference architectures.

A future privacy mechanism must account for the influence of each device on:

- Shared model parameters.
- Device-specific parameters.
- Model updates and optimizer state.
- The final released model.

Device-specific parameters and device identity handling require particular attention when designing the privacy mechanism.

No privacy guarantee is claimed for D1 or D2.

## 11. Next Experimental Directions

The following investigations are proposed:

1. Investigate D2 optimization and representation limitations.
2. Conduct multi-seed experiments for D1 and D2.
3. Investigate parameter-matched architectural comparisons where practical.
4. Evaluate alternative device-specific neural architectures.
5. Establish a reproducible non-private baseline suitable for device-level DP-SGD.
6. Implement device-level privacy accounting and evaluate the privacy-utility trade-off.
7. Conduct membership-inference experiments against released models.

## 12. Conclusion

D1 achieved 98.01% mean per-device accuracy, while D2 achieved 95.38%.

D1 performed better in accuracy, balanced accuracy and ROC-AUC on all 50 devices in this experimental run. D2 achieved lower log loss on 49 of the 50 devices.

These findings establish D1 as the stronger classification baseline under the current experimental configuration, while D2 remains useful for investigating shared representation learning and probabilistic prediction.

Both architectures provide non-private reference points for subsequent device-level differential-privacy experiments.

---

**Repository artifacts**

- D1 model: `src/models/device_specific_linear.py`
- D1 experiment: `src/experiments/device_specific_linear_baseline.py`
- D1 results: `results/device_specific_linear_baseline/`
- D2 model: `src/models/shared_extractor_device_heads.py`
- D2 experiment: `src/experiments/shared_extractor_device_heads_baseline.py`
- D2 threshold analysis: `src/experiments/analyze_d2_threshold.py`
- D2 results: `results/shared_extractor_device_heads_baseline/`
