# Device-Level DP-SGD Implementation Design

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Proposed implementation specification — pending review  
**Date:** 14 December 2026

---

## 1. Purpose

This document specifies the proposed implementation of device-level differentially private stochastic gradient descent (DP-SGD) for the existing multi-device simulated APUF experiments.

The initial objective is to protect the influence of an individual device's complete training contribution on a released machine-learning model.

This implementation is an offline model-release experiment. It does not establish protection of a live physical PUF interface.

No formal differential privacy claim is made until the implementation, assumptions, privacy accounting and release procedure have been validated.

## 2. Initial Research Scope

The initial experiment will use:

- Existing 50-device simulated APUF dataset.
- 64-stage Arbiter PUF architecture.
- 5,000 challenges per device.
- 3,500 training CRPs per device.
- Existing D1 and D2 model architectures.
- Separate DP training runs for D1 and D2.
- Device-level add/remove adjacency.
- Poisson sampling of devices.
- Per-device gradient clipping.
- Gaussian noise addition.
- RDP privacy accounting.

The existing non-private experiments and their results must remain unchanged.

## 3. Privacy Definition

### 3.1 Privacy unit

One complete device training contribution is the privacy unit.

For device j:

D_j = {(phi(C_i), R_(j,i)) : i belongs to the training split}

The contribution contains all training CRPs associated with that device.

The privacy unit is not an individual CRP or an individual response bit.

### 3.2 Neighboring relation

Use add/remove-one-device-contribution adjacency.

The initial design assumes a fixed public universe of 50 device slots.

Two neighboring datasets have identical public slot structure and differ in whether the complete private training contribution associated with one slot is present.

The model dimensions and parameter layout must remain identical in both neighboring cases.

Device-slot identifiers and the existence of the public roster are not protected by this definition.

The guarantee concerns the contribution of a device's training data, not concealment of its identity or physical existence.

### 3.3 Public and private information assumptions

The initial design assumes:

- The 50-slot roster is public.
- Device-slot identifiers are public.
- The common challenge set and challenge features are public.
- The complete training response contribution associated with a device is private.
- Device-generation seeds and physical-model parameters are private.
- The private seed manifest is never released.

These assumptions must be reviewed before implementation.

## 4. Model Architecture and Fixed Device Slots

### 4.1 D1

D1 uses device-specific linear weights and biases.

For each device slot, the model has a separate prediction head.

The complete model gradient for one device must include:

- The applicable device-specific weight gradient.
- The applicable device-specific bias gradient.
- Zero contributions for unrelated device heads.

### 4.2 D2

D2 uses:

- A shared feature extractor.
- Device-specific prediction heads.
- Device-specific biases.

The complete gradient for one device must include:

- Gradients of all shared feature-extractor parameters.
- The applicable device-specific head gradient.
- The applicable device-specific bias gradient.
- Zero contributions for unrelated device heads.

### 4.3 Fixed architecture requirement

Both models must retain the same parameter dimensions under neighboring datasets.

Model initialization must be independent of private device responses.

All device-specific head slots remain present, including slots whose private contribution is absent in a neighboring dataset.

The initialization procedure and public device-slot mapping must be documented.

## 5. Device-Level Sampling

Let:

- N = 50 public device slots.
- q = 0.1 sampling probability.
- B = sampled device set at a training step.
- T = number of training steps.

At each step, each device slot is independently sampled with probability q.

This is Poisson sampling of devices.

The expected number of sampled devices per step is:

E[|B|] = qN = 5

The sampling procedure must not be replaced with ordinary shuffled CRP mini-batches or fixed-size device batches.

The actual sampling implementation must match the event passed to the RDP accountant.

## 6. Per-Device Loss and Gradient

For each selected device j, calculate its loss using its complete training contribution.

The initial per-device loss is the mean binary cross-entropy over that device's 3,500 training CRPs:

L_j(theta) = (1 / n_j) sum_i BCE(f_theta(phi(C_i), j), R_(j,i))

where n_j is the number of training CRPs for device j.

Calculate one complete model gradient:

g_j = grad_theta L_j(theta)

The gradient must be calculated independently for each selected device.

The gradient must include all model parameters in a consistent parameter ordering.

## 7. Per-Device Gradient Clipping

Let C be the global L2 clipping norm.

For each selected device:

gbar_j = g_j * min(1, C / ||g_j||_2)

The norm must be calculated over the complete flattened model gradient.

It must not be calculated separately for each CRP, layer, or device-specific head.

The implementation must test that every clipped device gradient has L2 norm no greater than C, subject to numerical tolerance.

The clipping norm C is a public training hyperparameter and must be recorded.

## 8. Gaussian Noise Mechanism

Let sigma be the noise multiplier.

For each training step, calculate:

g_tilde = [sum_(j in B) gbar_j + Z] / (qN)

where:

Z ~ Normal(0, sigma^2 C^2 I)

Gaussian noise is added to the complete aggregate parameter-gradient vector.

Noise must cover all model parameter coordinates, including device-specific head and bias coordinates.

The noise standard deviation is sigma multiplied by C.

The actual implementation must match this mechanism and the accountant's assumptions.

## 9. Optimizer

The first implementation should use plain stochastic gradient descent with a fixed learning rate.

This is selected initially for implementation transparency and easier auditing.

Optimizer updates must use only the noisy aggregate gradient.

No un-clipped or non-private gradient may influence model parameters.

Learning rate, initialization, clipping norm and noise multiplier must be fixed before the private training run or selected using an appropriately public or privacy-accounted procedure.

Any later change to Adam, momentum, weight decay or adaptive optimization must be separately documented and audited.

## 10. Initial Privacy Accounting Configuration

The initial accounting configuration is:

| Parameter | Proposed value |
|---|---:|
| Privacy unit | Complete device training contribution |
| Adjacency | Add/remove one device |
| Population | 50 device slots |
| Sampling probability | 0.1 |
| Expected sampled devices | 5 |
| Training steps | 1,000 |
| Delta | 0.00001 |
| Noise multipliers | 1, 2, 4, 8 |
| Accountant | dp-accounting RDP |
| Sampling event | Poisson-sampled Gaussian |
| RDP orders | To be refined |

The accountant must compose exactly the number of mechanisms executed by training.

The accountant must use the same sampling probability, noise multiplier, adjacency and number of steps as the actual implementation.

The resulting epsilon is conditional on the mechanism being implemented correctly.

The existing accounting script is a preliminary calculation, not evidence that DP-SGD has already been implemented.

## 11. Model Initialization and Randomness

Model initialization must not depend on private response data.

The random initialization procedure must be identical in neighboring executions.

Sampling and Gaussian noise must use appropriate independent randomness.

Random seeds used for private sampling and noise generation must not be disclosed with the released model.

A reproducibility procedure must be documented without publishing secret randomness that would invalidate the intended guarantee.

## 12. Validation and Checkpoint Selection

The existing non-private experiment uses validation loss for early stopping.

That procedure must not be copied automatically into DP training.

The first DP experiment will use a predetermined fixed number of training steps.

No private validation result may influence checkpoint selection, hyperparameter selection or training termination unless its privacy cost is separately accounted for.

A public or independent validation dataset may be considered if its public status and relationship to the privacy unit are justified.

## 13. Evaluation and Output Release Policy

The primary protected output is the trained model.

The DP guarantee applies to the model output under the defined mechanism and assumptions.

The guarantee does not automatically cover:

- Raw CRP datasets.
- Private seed manifests.
- Per-device test metrics.
- Private validation losses.
- Private training logs.
- Independently released checkpoints.
- Other data-dependent reports.

Per-device evaluation results must remain private unless a separate release mechanism is justified.

Aggregate test metrics calculated from private device responses also require a release analysis before publication.

The initial implementation must distinguish internal experimental evaluation from publicly released information.

## 14. Security and Utility Evaluation

Evaluate the DP-trained models against the existing non-private baselines.

Record:

- Accuracy.
- Balanced accuracy.
- ROC-AUC.
- Log loss.
- Training time.
- Inference time.
- Model configuration.
- Clipping norm.
- Noise multiplier.
- Sampling probability.
- Number of training steps.
- Epsilon.
- Delta.

Evaluate D1 and D2 separately.

The initial experiment does not establish live PUF interface protection, physical security, authentication reliability or resistance to all possible modeling attacks.

Any authentication claim requires a separately specified verification protocol and reliability evaluation.

## 15. Required Implementation Tests

Before reporting results, verify:

1. Device sampling follows independent Bernoulli sampling with probability q.
2. Sampling probability matches the accountant.
3. One complete gradient is calculated per selected device.
4. Gradient clipping covers the complete model parameter vector.
5. Every clipped gradient satisfies the clipping bound.
6. Gaussian noise is applied to every parameter coordinate.
7. Noise standard deviation equals sigma multiplied by C.
8. The aggregate normalization matches qN.
9. Model initialization is independent of private response data.
10. Fixed device-slot dimensions are preserved.
11. No private validation data influences training decisions.
12. The number of training steps matches the accountant.
13. Saved model parameters correspond to the accounted training mechanism.
14. Private data and secret random seeds are not released.

## 16. Implementation Structure

Create separate source files for the DP implementation.

Proposed files:

- src/experiments/device_level_dp_sgd.py
- src/privacy/device_level_dp_sgd.py
- src/privacy/__init__.py
- tests/test_device_level_dp_sgd.py

The existing baseline scripts must not be modified.

The existing privacy-accounting script must also remain unchanged until any required accounting improvements are documented and tested separately.

## 17. Initial Go/No-Go Conditions

Do not begin full DP experiments until:

1. The fixed-slot neighboring-dataset definition is precise.
2. The public and private data assumptions are documented.
3. The complete per-device gradient implementation is validated.
4. The clipping and noise implementation passes unit tests.
5. Actual Poisson sampling matches the accountant.
6. The optimizer uses only privatized gradients.
7. The validation and release policies are established.
8. The accounting calculation is independently checked.

## 18. Limitations

The initial experiment uses simulated APUFs and a fixed public device-slot universe.

It does not establish privacy for physical PUF hardware, raw live queries, invasive attackers or unprotected bypass interfaces.

The DP guarantee concerns the influence of a complete device training contribution on the released model.

Any broader claim requires a different or extended formal analysis.

---

**Research principle:** The privacy accountant, actual training mechanism, neighboring-dataset definition and released information must describe the same mathematical mechanism. A reported epsilon without this consistency is not a valid experimental privacy claim.

## 19. Additional Implementation Safeguards

### 19.1 Absent device contribution

Under the fixed public 50-slot universe, removing one device contribution must not remove its model head or change model dimensions.

The absent slot must receive no data-dependent gradient contribution. Its initialization must remain independent of private responses.

### 19.2 Empty sampled batches

Poisson sampling can select zero devices in a training step.

Such a step must still execute the Gaussian noise mechanism and the corresponding optimizer update. It must not be silently skipped.

### 19.3 Secure randomness

Private device sampling and Gaussian noise generation must use a cryptographically secure randomness source suitable for differential privacy.

A publicly known or disclosed seed must not be used to regenerate private sampling or noise.

The selected randomness implementation and its limitations must be documented and tested.

### 19.4 Additional tests

In addition to Section 15, test:

1. Empty sampled batches.
2. Absent device contributions and unchanged model dimensions.
3. Secure randomness configuration.
4. Final checkpoint release policy.
5. Independent executions using fresh private randomness.

