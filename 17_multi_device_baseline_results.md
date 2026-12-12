
# 17. Multi-Device APUF Baseline Results

## 1. Experiment Objective

Evaluate whether a device-conditioned neural network improves APUF response prediction compared with a shared neural network across multiple independent APUF devices.

This is a preliminary, non-private baseline experiment.

## 2. Dataset Configuration

| Parameter | Value |
|---|---:|
| PUF type | Simulated Arbiter PUF |
| Number of devices | 50 |
| APUF stages | 64 |
| CRPs per device | 5,000 |
| Total CRPs | 250,000 |
| Training challenges | 3,500 |
| Validation challenges | 750 |
| Testing challenges | 750 |
| Feature dimensions | 65 |

All devices use a common challenge set. Each device has an independently generated APUF configuration.

The training, validation and testing challenge indices are disjoint.

## 3. Compared Architectures

### 3.1 Shared MLP

Input: 65 parity features.

Architecture:

65 -> 128 -> 64 -> 1

Activation: ReLU.

The model does not receive device identity.

### 3.2 Device-Conditioned MLP

The model combines a shared feature extractor with a learnable device embedding.

Feature extractor:

65 -> 128 -> 64

Device embedding dimension: 16.

Classifier:

80 -> 32 -> 1

The device ID is supplied as an additional input.

## 4. Training Configuration

| Parameter | Value |
|---|---|
| Optimizer | Adam |
| Learning rate | 0.001 |
| Loss | BCEWithLogitsLoss |
| Batch size | 1,024 |
| Maximum epochs | 50 |
| Early stopping patience | 8 |
| Random seed | 42 |
| Execution | CPU |
| DP mechanism | None |

## 5. Pooled Test Results

| Metric | Shared MLP | Device-Conditioned MLP |
|---|---:|---:|
| Test loss | 0.6889 | 0.4459 |
| Accuracy | 53.68% | 78.41% |
| Balanced accuracy | 53.55% | 78.40% |
| ROC-AUC | 0.5513 | 0.8735 |

## 6. Per-Device Results

Statistics across 50 devices.

| Metric | Statistic | Shared MLP | Device-Conditioned MLP |
|---|---|---:|---:|
| Accuracy | Mean | 0.5368 | 0.7841 |
| Accuracy | Std. dev. | 0.0443 | 0.0312 |
| Accuracy | Median | 0.5387 | 0.7873 |
| Accuracy | Minimum | 0.4507 | 0.6867 |
| Accuracy | Maximum | 0.6280 | 0.8347 |
| Balanced accuracy | Mean | 0.5362 | 0.7806 |
| Balanced accuracy | Std. dev. | 0.0453 | 0.0326 |
| ROC-AUC | Mean | 0.5522 | 0.8735 |
| ROC-AUC | Std. dev. | 0.0603 | 0.0326 |
| ROC-AUC | Median | 0.5536 | 0.8793 |
| ROC-AUC | Minimum | 0.4272 | 0.7803 |
| ROC-AUC | Maximum | 0.6762 | 0.9231 |

## 7. Preliminary Observations

1. Device conditioning improves pooled test accuracy by approximately 24.73 percentage points.
2. The device-conditioned model has better mean balanced accuracy and ROC-AUC.
3. Its per-device accuracy has lower standard deviation than the shared model.
4. The shared model performs poorly when predicting responses across independently generated APUFs without device identity.

These observations support further investigation of device-conditioned learning.

## 8. Limitations

1. Results are from one random initialization seed.
2. Devices are simulated APUFs, not physical FPGA implementations.
3. The test set contains unseen challenges from already enrolled devices.
4. Generalization to previously unseen PUF devices has not been evaluated.
5. No differential privacy mechanism was used.
6. No membership inference or other privacy attack was conducted.
7. The results do not establish formal privacy guarantees or resistance to conventional PUF modeling attacks.

## 9. Next Experiments

1. Repeat baseline training across multiple random seeds.
2. Investigate model capacity and training convergence.
3. Implement device-level DP-SGD.
4. Compare privacy-utility trade-offs at different noise multipliers.
5. Conduct device-level membership inference attacks.
6. Evaluate the approach on larger device populations.
7. Investigate physical PUF validation when FPGA access becomes available.

## 10. Generated Artifacts

- `src/models/device_conditioned_mlp.py`
- `src/training/train_multi_device_baseline.py`
- `src/evaluation/evaluate_multi_device_baseline.py`
- `results/multi_device_baselines/baseline_results.json`
- `results/multi_device_baselines/per_device_metrics.csv`
- `results/multi_device_baselines/shared_mlp.pt`
- `results/multi_device_baselines/device_conditioned_mlp.pt`
