# Experimental Design and Baseline Reproduction

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Proposed Experimental Protocol  
**Date:** 11 December 2026

---

## 1. Purpose

This document defines the experimental methodology for evaluating PUF modeling attacks and candidate protection mechanisms.

The objectives are:

1. Establish reproducible unprotected PUF baselines.
2. Reproduce the main experiments from the previous project where possible.
3. Evaluate multiple machine learning modeling attacks.
4. Investigate the effect of training dataset size.
5. Evaluate generalization across independent PUF instances.
6. Establish a correct procedure for applying and evaluating protection mechanisms.
7. Define security, reliability, and computational evaluation metrics.
8. Ensure that experimental results are statistically meaningful.

**Important:** No protection mechanism will be considered successful based only on a reduction in machine learning prediction accuracy.

## 2. Experimental Research Questions

The experiments will investigate the following research questions.

### RQ1: Baseline modeling vulnerability

How accurately can machine learning algorithms predict responses from different PUF architectures without protection?

### RQ2: Dataset size

How does the number of available challenge-response pairs affect modeling attack performance?

### RQ3: Attack algorithm

How does the choice of machine learning algorithm affect the attacker's ability to model different PUF architectures?

### RQ4: Protection effectiveness

Does a candidate protection mechanism reduce the information available to an attacker?

### RQ5: Authentication reliability

Can legitimate authentication remain reliable when a protection mechanism is applied?

### RQ6: Generalization

Does the evaluated protection remain effective across independently generated PUF instances?

### RQ7: Computational feasibility

What are the computational and implementation costs of the proposed approach?

## 3. PUF Architectures

The initial experiments will consider three PUF architectures.

### 3.1 Arbiter PUF (APUF)

An Arbiter PUF uses a race between two signal paths to produce a response bit.

The experiment will use the established mathematical model of an Arbiter PUF.

### 3.2 XOR Arbiter PUF

An XOR-APUF combines the outputs of multiple Arbiter PUF instances.

The number of constituent Arbiter PUFs must be recorded as an experimental parameter.

### 3.3 Interpose PUF (IPUF)

An Interpose PUF combines lower and upper Arbiter PUF components with an interposed response bit.

Its architectural parameters must be recorded and kept consistent across experiments.

### 3.4 Configuration control

For every architecture, record:

- Architecture name.
- Number of stages.
- Number of constituent PUFs, where applicable.
- Interpose configuration, where applicable.
- Response length.
- Challenge length.
- Model parameters.
- Random seed.
- Software implementation version.

The same configuration must be used when comparing protected and unprotected experiments.

## 4. Dataset Generation

Each dataset will contain challenge-response pairs.

Let:

\[
D=\{(C_i,R_i)\}_{i=1}^{N}
\]

where:

- \(C_i\) is the challenge.
- \(R_i\) is the corresponding response.
- \(N\) is the total number of challenge-response pairs.

The dataset generator must record:

1. Challenge-generation method.
2. PUF instance parameters.
3. Response-generation method.
4. Random seed.
5. Architecture configuration.
6. Dataset size.
7. Any filtering or preprocessing.

### 4.1 Dataset sizes

The previous project used the following dataset sizes:

| Dataset | Number of CRPs |
|---|---:|
| D1 | 200,000 |
| D2 | 500,000 |
| D3 | 1,000,000 |
| D4 | 2,000,000 |

These sizes will be retained as historical reproduction targets.

A smaller pilot dataset may be used initially to validate the implementation before running larger experiments.

### 4.2 Challenge generation

The challenge-generation method must be specified and documented.

If uniformly random binary challenges are used, each challenge bit will be generated according to:

\[
C_j\sim Bernoulli(0.5)
\]

The generation process must also ensure that duplicate challenges are handled consistently.

### 4.3 Independent PUF instances

A single simulated PUF instance is not sufficient to establish generalization.

Experiments should use multiple independently generated PUF instances.

The number of instances will be determined after the pilot experiments and computational feasibility assessment.

Results must distinguish:

- Performance on a known PUF instance.
- Performance across independently generated PUF instances.

## 5. Dataset Splitting and Leakage Prevention

The dataset must be divided into training, validation, and test sets.

A preliminary split is:

| Subset | Percentage |
|---|---:|
| Training | 70% |
| Validation | 15% |
| Testing | 15% |

The split must be performed before model training and before any training-only data augmentation or noise injection.

### 5.1 Training set

Used to fit model parameters.

### 5.2 Validation set

Used for hyperparameter selection, model selection, and early stopping.

### 5.3 Test set

Used only for final evaluation.

The test set must not be used to select hyperparameters or repeatedly tune the model.

### 5.4 Challenge separation

The same challenge must not appear in multiple subsets when the experiment is intended to evaluate generalization to unseen challenges.

The splitting procedure must be documented.

### 5.5 Leakage prevention

The implementation must ensure:

- No training samples appear in the test set.
- No test labels are used during training.
- Preprocessing parameters are fitted using training data only.
- Noise generation follows the declared experimental protocol.
- Validation data is not treated as final test data.
- Results are not selected only from favorable random seeds.

The previous project contained a potential mismatch between the stated training-only noise methodology and the code execution order. The new implementation must explicitly test and prevent this problem.

## 6. Feature Extraction

For Arbiter PUF modeling attacks, the conventional parity feature representation may be investigated.

For an \(n\)-bit challenge:

\[
\phi(C)=[\phi_1,\phi_2,\ldots,\phi_n,1]
\]

The feature-generation function must be implemented and independently tested.

The following must be recorded:

- Input challenge format.
- Feature-vector length.
- Bit ordering.
- Feature transformation.
- Output response encoding.

The feature representation must match the architecture and attack model being evaluated.

## 7. Machine Learning Attack Models

The initial baseline will consider the following algorithms.

### 7.1 Logistic Regression

A conventional linear modeling baseline.

Record:

- Regularization method.
- Regularization strength.
- Solver.
- Maximum iterations.
- Convergence status.

### 7.2 XGBoost

A gradient-boosted tree-based modeling attack.

Record:

- Number of estimators.
- Maximum tree depth.
- Learning rate.
- Subsampling parameters.
- Regularization parameters.

### 7.3 Multi-Layer Perceptron

A feed-forward neural network.

Record:

- Number of hidden layers.
- Number of neurons per layer.
- Activation functions.
- Optimizer.
- Learning rate.
- Batch size.
- Epoch count.
- Early-stopping criteria.

### 7.4 Deep Neural Network

A deeper neural-network configuration.

Its architecture and hyperparameters must be documented separately from the MLP.

### 7.5 Adaptive attack evaluation

After the baseline experiments, investigate stronger attacks appropriate to each PUF architecture.

Possible candidates include:

- CMA-ES-based modeling attacks.
- Reliability-based attacks.
- Architecture-specific modeling attacks.

The selected attacks must be supported by relevant literature and implemented using clearly documented assumptions.

The initial baseline results must not be described as resistance against all possible modeling attacks.

## 8. Baseline Experiment

The first major experiment will evaluate the PUF architectures without any protection mechanism.

The procedure is:

1. Generate the PUF instance.
2. Generate challenge-response pairs.
3. Create the training, validation, and test splits.
4. Extract the required features.
5. Train each selected attack model.
6. Evaluate the model on the untouched test set.
7. Record the metrics.
8. Repeat with additional random seeds and independent PUF instances.

The baseline establishes the modeling vulnerability against which later protection mechanisms will be compared.

## 9. Historical Gaussian Noise Reproduction

The previous project investigated Gaussian noise with:

\[
\sigma\in\{0,0.01,0.05,0.10,0.20,0.30,0.50\}
\]

These values may be retained for historical comparison.

However, the experiments must distinguish two different noise scenarios.

### 9.1 Scenario A: Training-feature noise

Noise is applied only to the training features:

\[
X_{\text{train}}'=X_{\text{train}}+\mathcal{N}(0,\sigma^2 I)
\]

The test data remains unchanged.

This experiment evaluates the effect of perturbing the attacker's training data.

It does not establish protection of a live physical PUF interface.

### 9.2 Scenario B: Released-response noise

The PUF response passes through a declared information-release mechanism.

The attacker receives the protected output rather than the raw response.

The training and test datasets must both represent outputs from the same declared release mechanism.

This scenario requires a corresponding authentication and verification procedure.

### 9.3 Critical distinction

Training-feature noise and live response-interface protection are different experiments.

Their results must never be combined or described as equivalent.

Gaussian perturbation alone must not be described as a formal differential privacy guarantee unless the privacy unit, adjacency relation, sensitivity, mechanism, and privacy accounting are established.

## 10. Evaluation Metrics

### 10.1 Modeling attack metrics

Record:

- Accuracy.
- Balanced accuracy.
- Precision.
- Recall.
- F1-score.
- ROC-AUC, where applicable.
- Prediction error rate.
- Training time.
- Prediction time.

### 10.2 Reliability metrics

Where a valid authentication protocol is implemented, record:

- Bit Error Rate (BER).
- Intra-device Hamming distance.
- Inter-device Hamming distance.
- False Acceptance Rate (FAR).
- False Rejection Rate (FRR).
- Equal Error Rate (EER).

These metrics must be evaluated using clearly defined legitimate and unauthorized test populations.

### 10.3 Privacy metrics

If a formal DP mechanism is selected, record:

- Privacy unit.
- Adjacency relation.
- Sensitivity.
- Epsilon.
- Delta.
- Composition method.
- Total privacy budget.
- Assumptions and limitations.

A noise standard deviation is not itself a privacy metric.

### 10.4 Computational metrics

Record:

- CPU model.
- GPU model, if used.
- RAM.
- Operating system.
- Python version.
- Library versions.
- Training time.
- Inference time.
- Peak memory usage.

## 11. Statistical Evaluation

Experiments must be repeated using multiple random seeds and independent PUF instances.

Report:

- Mean performance.
- Standard deviation.
- Number of independent runs.
- Confidence intervals where appropriate.

Do not report only the best-performing run.

The comparison between protected and unprotected systems must use consistent experimental conditions.

## 12. Experimental Result Tables

The following table formats will be used.

### 12.1 Baseline modeling performance

| PUF | Dataset Size | Attack | Accuracy | Balanced Accuracy | ROC-AUC | Training Time |
|---|---:|---|---:|---:|---:|---:|
| APUF | | | | | | |
| XOR-APUF | | | | | | |
| IPUF | | | | | | |

### 12.2 Protection comparison

| PUF | Attack | Unprotected Accuracy | Protected Accuracy | Change | Reliability |
|---|---|---:|---:|---:|---:|
| | | | | | |

### 12.3 Reliability comparison

| Configuration | BER | FAR | FRR | EER |
|---|---:|---:|---:|---:|
| Unprotected | | | | |
| Protected | | | | |

### 12.4 Computational overhead

| Configuration | Training Time | Inference Time | Memory Usage |
|---|---:|---:|---:|
| Baseline | | | |
| Protected | | | |

These tables are templates. No results should be entered until experiments have actually been executed.

## 13. Reproducibility Requirements

All experiments must be reproducible.

The implementation must maintain:

1. Fixed and recorded random seeds.
2. Version-controlled source code.
3. Configuration files for experiments.
4. Dataset-generation scripts.
5. Model-training scripts.
6. Evaluation scripts.
7. Saved model configurations.
8. Experiment logs.
9. Result files.
10. Documentation of deviations from the experimental protocol.

Large datasets and model checkpoints do not need to be committed directly to GitHub. Their generation instructions, metadata, checksums, and storage locations should be documented.

## 14. Proposed Experiment Execution Order

The experiments will follow this order:

**Phase 1: Environment validation**

- Confirm Python environment.
- Confirm required libraries.
- Confirm available CPU, RAM, and GPU resources.
- Create the project directory structure.

**Phase 2: PUF implementation validation**

- Implement or inspect the APUF model.
- Validate challenge and response generation.
- Test the feature transformation.
- Check output reproducibility.

**Phase 3: Baseline reproduction**

- Reproduce the unprotected APUF baseline.
- Reproduce XOR-APUF and IPUF baselines.
- Compare results with the historical project.
- Investigate discrepancies.

**Phase 4: Attack evaluation**

- Run LR.
- Run XGBoost.
- Run MLP.
- Run DNN.
- Evaluate stronger attacks after baseline validation.

**Phase 5: Protection experiments**

- Reproduce the historical training-feature noise experiment.
- Evaluate any selected live-interface protection mechanism separately.
- Evaluate authentication reliability.

**Phase 6: Statistical analysis**

- Repeat across seeds.
- Repeat across independent PUF instances.
- Calculate confidence intervals.
- Compare security and reliability.

**Phase 7: Hardware preparation**

- Identify the available Xilinx FPGA board.
- Select the relevant development tools.
- Prepare the hardware architecture after the software methodology is validated.

## 15. Go/No-Go Criteria Before Protection Implementation

Protection implementation must not begin until:

1. The unprotected PUF implementations pass validation.
2. The dataset generation procedure is reproducible.
3. The train/validation/test separation is correct.
4. Baseline attack results are consistent across repeated runs.
5. The attacker's observable information is clearly defined.
6. The proposed protection mechanism has a mathematically justified objective.
7. Authentication reliability can be evaluated.

If a baseline cannot be reproduced, the issue must be investigated before adding a protection mechanism.

## 16. Current Experimental Status

| Component | Status |
|---|---|
| Experimental protocol | Defined provisionally |
| PUF implementation validation | Pending |
| Dataset generation | Pending |
| Dataset split validation | Pending |
| Baseline APUF | Pending |
| Baseline XOR-APUF | Pending |
| Baseline IPUF | Pending |
| ML attack evaluation | Pending |
| Adaptive attacks | Pending |
| Historical noise reproduction | Pending |
| Live-interface protection | Pending |
| Reliability evaluation | Pending |
| Statistical analysis | Pending |
| FPGA implementation | Planned |

---

**Research principle:** Establish a reproducible and independently validated unprotected baseline before evaluating any protection mechanism. Security claims must be supported by the attacker's actual observation model, and authentication reliability must be measured independently.
