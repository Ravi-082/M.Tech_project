# D1 vs D2: Five-Seed Multi-Device Robustness Analysis

## 1. Objective

This experiment evaluates the stability and predictive performance of two device-conditioned neural architectures across five training seeds and 50 simulated Arbiter PUF devices.

The purpose is to establish a reproducible non-private baseline before implementing device-level differential privacy.

## 2. Experimental configuration

- Dataset: `data/raw/multi_device_apuf_50_devices.npz`
- PUF type: Simulated 64-stage Arbiter PUF
- Number of devices: 50
- CRPs per device: 5,000
- Training samples per device: 3,500
- Validation samples per device: 750
- Test samples per device: 750
- Training seeds: 42, 43, 44, 45, 46
- Device and data splits: Common across all five seeds
- Optimizer: Adam
- Learning rate: 0.001
- Weight decay: 0.0001
- Batch size: 1,024
- Maximum epochs: 200
- Early stopping patience: 15
- Loss function: Binary cross-entropy with logits
- Execution device: CPU

### D1 architecture

D1 uses device-specific linear classification heads. Each device has an independent linear head operating on the 65-dimensional challenge feature representation.

Total parameters: 3,300.

### D2 architecture

D2 uses a shared feature extractor with layers 65 → 128 → 64, followed by device-specific linear classification heads.

Total parameters: 19,954.

The architectures are not parameter-matched.

## 3. Pooled test performance across five seeds

Values are mean ± sample standard deviation across five training seeds.

| Metric | D1 | D2 |
|---|---:|---:|
| Accuracy | 0.980325 ± 0.000058 | 0.953179 ± 0.000792 |
| Balanced accuracy | 0.980314 ± 0.000057 | 0.953179 ± 0.000738 |
| ROC-AUC | 0.998808 ± 0.000004 | 0.993128 ± 0.000138 |
| Log loss | 0.131768 ± 0.000017 | 0.106326 ± 0.000996 |

### Paired differences across seeds

Differences are calculated as D2 minus D1. Values are mean ± sample standard deviation across the five paired seeds.

| Metric | D2 − D1 | Direction |
|---|---:|---|
| Accuracy | -0.027147 ± 0.000770 | D1 higher in 5/5 seeds |
| Balanced accuracy | -0.027135 ± 0.000714 | D1 higher in 5/5 seeds |
| ROC-AUC | -0.005680 ± 0.000138 | D1 higher in 5/5 seeds |
| Log loss | -0.025442 ± 0.000986 | D2 lower in 5/5 seeds |

## 4. Per-device performance

For each device, its results were averaged across the five training seeds. The following table reports the mean and sample standard deviation across the 50 device-level averages.

| Metric | D1 mean ± SD | D2 mean ± SD |
|---|---:|---:|
| Accuracy | 0.980325 ± 0.005862 | 0.953179 ± 0.005239 |
| Balanced accuracy | 0.979762 ± 0.006362 | 0.952533 ± 0.005377 |
| ROC-AUC | 0.998807 ± 0.000587 | 0.993741 ± 0.001062 |
| Log loss | 0.131768 ± 0.006355 | 0.106326 ± 0.009692 |

## 5. Paired device-level differences

For each device, the five-seed average for D2 was subtracted from the corresponding five-seed average for D1. The table reports D2 minus D1 across the 50 devices.

| Metric | Mean difference | SD | Minimum | Maximum |
|---|---:|---:|---:|---:|
| Accuracy | -0.027147 | 0.007040 | -0.041333 | -0.011733 |
| Balanced accuracy | -0.027229 | 0.007186 | -0.041281 | -0.010905 |
| ROC-AUC | -0.005066 | 0.001036 | -0.007752 | -0.003439 |
| Log loss | -0.025442 | 0.007883 | -0.046248 | -0.011305 |

### Device-level consistency

- D1 has higher accuracy on 50/50 devices.
- D1 has higher balanced accuracy on 50/50 devices.
- D1 has higher ROC-AUC on 50/50 devices.
- D2 has lower log loss on 50/50 devices.

The minimum and maximum paired differences retain the same direction for each metric. Thus, the observed architecture trade-off is not confined to a small subset of devices.

## 6. Interpretation

D1 consistently provides stronger classification performance than D2. Its higher accuracy, balanced accuracy, and ROC-AUC are observed across all five training seeds and all 50 simulated devices.

D2 consistently produces lower log loss. This indicates better performance under the probability-based loss metric, despite its lower classification accuracy and ROC-AUC.

These results reveal an architecture trade-off:

1. D1 is stronger when the primary objective is correct response classification and discrimination.
2. D2 is stronger under the evaluated log-loss criterion.
3. D1 also exhibits lower variation across training seeds for the reported pooled metrics.

The results do not establish that either architecture is universally superior. Model selection depends on the intended evaluation objective.

## 7. Relevance to device-level differential privacy

The experiment establishes non-private reference architectures for subsequent device-level DP experiments.

The privacy unit in the planned research is one complete device contribution, consisting of all CRPs contributed by that device.

The next experiments should investigate whether device-level DP training can limit the influence of an individual device on a released model while preserving useful predictive performance.

Both D1 and D2 should remain candidates for further investigation. Their different parameter structures and performance profiles may lead to different privacy-utility trade-offs.

No differential privacy guarantee is established by the present experiment.

## 8. Limitations

1. The evaluation uses simulated APUFs rather than physical FPGA measurements.
2. Only one dataset and one fixed train/validation/test split are used.
3. Five training seeds provide evidence of optimization stability but are not a substitute for independent datasets or hardware replications.
4. The 50 devices are simulated devices within one dataset, not 50 independently manufactured physical devices.
5. D1 and D2 have different parameter counts and architectures; this is not a parameter-matched comparison.
6. The current test protocol evaluates unseen challenges from devices represented during training. It does not establish generalization to previously unseen devices.
7. No membership-inference, model-extraction, or other privacy attack has been evaluated here.
8. No DP-SGD training or formal privacy accounting is evaluated in this document.
9. The five-seed results are descriptive. No formal statistical significance test is claimed.

## 9. Conclusion

Across five training seeds and 50 simulated devices, D1 consistently achieves higher accuracy, balanced accuracy, and ROC-AUC, while D2 consistently achieves lower log loss.

The consistency of these results provides a useful non-private reference for the next stage of the research: implementing and evaluating device-level differential privacy.

All reported results are derived from:

`results/d1_d2_multiseed_comparison/all_seed_results.json`

The experiment implementation is:

`src/experiments/compare_d1_d2_multiseed.py`
