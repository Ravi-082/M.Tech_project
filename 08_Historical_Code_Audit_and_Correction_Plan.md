# Historical Code Audit and Correction Plan

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Initial Source-Code Audit  
**Date:** 11 December 2026

---

## 1. Purpose

This document records the inspection of the historical implementation in:

https://github.com/Ravi-082/puf-dp-defense

The objective is to identify which components can be reused, which require correction, and which require further mathematical or architectural validation.

The historical implementation is treated as a baseline for investigation, not as a validated final research framework.

## 2. Files Inspected

| File | Purpose |
|---|---|
| `apuf_simulation.py` | PUF response generation |
| `experiment_runner.py` | Experiment execution |
| `ml_attacks.py` | Machine learning attacks |
| `noise_injection.py` | Gaussian noise and DP calibration |
| `requirements.txt` | Python dependencies |

## 3. Findings: Experiment Runner

### 3.1 Architecture coverage

The experiment runner imports:

- `generate_apuf_crps`
- `generate_xor_apuf_crps`
- `generate_interpose_puf_crps`

However, the actual experiment loop executes only:

`generate_apuf_crps`

Therefore, the runner does not reproduce experiments for all three PUF architectures.

**Required correction:** Implement separate, independently validated experiment pipelines for APUF, XOR-APUF, and IPUF.

### 3.2 Noise applied before data splitting

The runner applies Gaussian noise to the complete feature matrix:

`noisy = inject_gaussian_noise(feats, sigma)`

The attack functions subsequently perform their own train/test splits.

Consequently, the test features are also perturbed.

This does not implement a training-only noise experiment.

**Required correction:** Split the data first. Apply training-only perturbation exclusively to the training subset when reproducing that particular experiment.

### 3.3 Experiment reproducibility

The runner uses repeated calls to attack functions but does not centrally manage the complete experimental configuration.

**Required correction:**

- Use explicit experiment configuration files.
- Record random seeds.
- Record model parameters.
- Record dataset identifiers.
- Record software versions.
- Save individual run results.

## 4. Findings: PUF Simulation

### 4.1 APUF

The APUF simulator uses:

- Random binary challenges.
- Normally distributed delay weights.
- Parity-based feature transformation.
- A linear delay-difference model.
- Binary response generation based on the delay sign.

This provides a useful starting point for a simulated APUF baseline.

**Required validation:**

1. Verify challenge-to-feature conversion.
2. Verify the feature-vector dimensions.
3. Verify response generation.
4. Verify deterministic output for a fixed seed.
5. Compare against an independently implemented reference or established model.

### 4.2 XOR-APUF

The XOR-APUF simulator generates multiple APUF responses and combines them using XOR.

The implementation must be validated for:

- Independent component delay parameters.
- Correct shared challenge usage.
- Correct XOR response combination.
- Configurable XOR width.
- Reproducibility.

### 4.3 Interpose PUF

The historical IPUF implementation generates an upper response, inserts it into the challenge, and generates a lower response.

The architectural implementation requires further verification.

In particular, the current implementation truncates the modified challenge to `n_stages`. The implications for challenge length, interposition position, and lower-stage configuration must be investigated.

**Required correction:** Validate the implementation against a precise IPUF architecture definition before using its results.

## 5. Findings: Machine Learning Attacks

### 5.1 Logistic Regression

The implementation uses scikit-learn Logistic Regression with L2 regularization and the SAGA solver.

It can be retained as an initial baseline after centralizing the dataset split and recording model parameters.

### 5.2 XGBoost

The implementation supplies the test set as an evaluation set during model fitting.

Although no early-stopping configuration is specified in the inspected code, the test set should not be used for model selection or training monitoring.

**Required correction:** Use the validation set for model evaluation during development and reserve the test set for final evaluation.

### 5.3 MLP and DNN

The implementation uses PyTorch feed-forward networks.

The current training function independently splits the input dataset.

**Required correction:**

- Use centrally generated training, validation, and test indices.
- Introduce validation-based early stopping where appropriate.
- Record model initialization seeds.
- Record training history.
- Save model configurations.
- Evaluate only on the untouched test set.

## 6. Findings: Gaussian Noise and Differential Privacy

The historical noise module provides:

1. Additive Gaussian noise injection.
2. A function that calculates a Gaussian noise scale using a classical sufficient calibration expression.

The existence of this function does not establish a valid DP guarantee.

A formal guarantee still requires:

- A defined privacy unit.
- A neighboring relation.
- A precisely defined query.
- A justified sensitivity bound.
- Valid mechanism calibration.
- Repeated-release privacy accounting.
- A correspondence between the mechanism and attacker-visible information.

**Required correction:** Preserve Gaussian noise as an experimental baseline, but do not label the historical implementation formally differentially private until these requirements are demonstrated.

## 7. Historical Implementation Defect Register

| ID | Finding | Impact | Required action |
|---|---|---|---|
| AUD-01 | Only APUF executed by runner | Incomplete architecture coverage | Add separate validated pipelines |
| AUD-02 | Noise applied before splitting | Incorrect training-only experiment | Split before perturbation |
| AUD-03 | Test set used as XGBoost evaluation set | Test-set contamination risk | Use validation set |
| AUD-04 | Attack functions split data independently | Inconsistent experimental control | Centralize splitting |
| AUD-05 | IPUF architecture needs validation | Architecture correctness uncertain | Verify against reference model |
| AUD-06 | DP calibration lacks complete proof | Privacy claim unsupported | Derive formal guarantee |
| AUD-07 | Limited experiment configuration tracking | Reproducibility risk | Introduce configuration files |
| AUD-08 | No central multi-instance evaluation | Generalization not established | Evaluate independent PUF instances |

## 8. Components That May Be Reused

| Component | Decision | Reason |
|---|---|---|
| APUF simulator | Reuse after validation | Useful initial analytic model |
| XOR-APUF simulator | Reuse after validation | Useful starting implementation |
| IPUF simulator | Rework or validate first | Architectural details require checking |
| Feature transformation | Reuse after unit tests | Must verify bit ordering and mathematical convention |
| Logistic Regression | Reuse | Standard baseline |
| XGBoost | Reuse with corrected evaluation | Separate validation and test data |
| MLP | Reuse with corrected pipeline | Centralized data splitting and validation |
| DNN | Reuse with corrected pipeline | Centralized data splitting and validation |
| Gaussian noise function | Reuse for historical baseline | Does not itself establish DP |
| DP calibration function | Do not rely on as proof | Requires sensitivity and privacy analysis |

## 9. New Implementation Requirements

The new implementation must follow these principles.

### 9.1 Separation of responsibilities

Separate modules should be created for:

- PUF simulation.
- Feature extraction.
- Dataset generation.
- Dataset splitting.
- Machine learning attacks.
- Protection mechanisms.
- Authentication evaluation.
- Statistical analysis.
- Experiment orchestration.

### 9.2 Centralized dataset management

All attack models in a given experiment must use the same dataset split.

The split identifiers must be saved so that results can be reproduced.

### 9.3 Separate experiment types

The following experiments must remain separate:

1. Unprotected PUF modeling baseline.
2. Training-feature noise reproduction.
3. Protected-response modeling experiment.
4. Authentication reliability experiment.
5. Formal differential privacy evaluation, if applicable.

### 9.4 Reproducibility

Every experiment must record:

- PUF architecture.
- PUF instance identifier.
- Dataset size.
- Random seed.
- Attack model.
- Model hyperparameters.
- Protection configuration.
- Training and evaluation split.
- Software environment.
- Evaluation results.

## 10. Proposed New Project Structure

The following structure is proposed for the new implementation.

```text
M.Tech_project/
│
├── docs/
│
├── configs/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── metadata/
│
├── src/
│   ├── puf/
│   ├── features/
│   ├── datasets/
│   ├── attacks/
│   ├── protection/
│   ├── authentication/
│   ├── evaluation/
│   └── utils/
│
├── experiments/
│   ├── baseline/
│   ├── historical_noise/
│   └── protection/
│
├── results/
│   ├── metrics/
│   ├── figures/
│   └── logs/
│
├── tests/
│
├── requirements.txt
├── environment.yml
└── README.md
```

Large generated datasets, model checkpoints, and temporary outputs should not be committed directly to GitHub unless there is a specific reason.

## 11. Audit Conclusion

The historical implementation provides useful starting components for simulated PUF generation, feature extraction, machine learning attacks, and Gaussian noise experiments.

However, the experiment runner does not execute all imported architectures, the noise experiment does not isolate training-only perturbation, and the current implementation does not establish a complete formal differential privacy guarantee.

The IPUF simulator also requires architectural validation.

The new project should therefore use a corrected and modular experimental pipeline rather than directly extending the historical runner.

## 12. Current Status

| Task | Status |
|---|---|
| Historical source inspection | Completed |
| Experiment runner audit | Completed |
| APUF implementation review | Initial review completed |
| XOR-APUF implementation review | Initial review completed |
| IPUF architectural validation | Pending |
| ML attack pipeline correction | Pending |
| Dataset split correction | Pending |
| DP mathematical validation | Pending |
| New modular implementation | Not started |

---

**Research principle:** Historical code is a starting point for reproducibility, not proof of correctness. Every reused component must pass independent validation before its results are included in the new research.
