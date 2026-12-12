# 16. Device-Level Differential Privacy Accounting

## 1. Experiment Overview

This experiment establishes the initial privacy-accounting framework for protecting individual device contributions in shared Strong PUF challenge-response datasets.

The objective is to calculate formal device-level differential privacy guarantees for a Poisson-sampled Gaussian mechanism using Rényi Differential Privacy (RDP).

This is the first implementation milestone for the proposed research direction:

**Device-Level Differential Privacy for Strong PUF Information Release Against Machine-Learning Modeling Attacks.**

This experiment evaluates theoretical privacy budgets. It does not yet implement DP-SGD or demonstrate resistance to machine-learning attacks.

## 2. Research Objective

The experiment investigates how the following parameters affect the device-level privacy budget:

- Number of independent PUF devices.
- Gaussian noise multiplier.
- Number of training steps.
- Expected batch size.
- Target delta.

The central research question is:

How does increasing the number of independent device-level privacy units and changing the Gaussian noise multiplier affect the formal privacy guarantee of a differentially private learning mechanism?

## 3. Device-Level Privacy Model

Let the population dataset be:

\[
\mathcal{D}=\{D_1,D_2,\ldots,D_N\}
\]

where each device contributes a complete bounded dataset:

\[
D_j=\{(C_{j,i},R_{j,i})\}_{i=1}^{m}
\]

Here:

- \(N\): Number of independent devices.
- \(m\): Number of CRPs contributed by each device.
- \(C_{j,i}\): Challenge supplied to device \(j\).
- \(R_{j,i}\): Corresponding PUF response.

The privacy unit is one complete device contribution, not one individual CRP.

### 3.1 Add/Remove-One-Device Adjacency

Two datasets are adjacent if one complete device contribution is added or removed:

\[
\mathcal{D}\sim_{\mathrm{dev}}\mathcal{D}'
\]

This is the add/remove-one-device adjacency relation.

The mechanism must satisfy:

\[
P[M(\mathcal{D})\in S]
\leq
e^\epsilon P[M(\mathcal{D}')\in S]+\delta
\]

for every measurable output set \(S\) and every pair of adjacent datasets.

This experiment uses add/remove adjacency. It does not claim replace-one-device differential privacy.

## 4. Poisson-Sampled Gaussian Mechanism

The accountant models a Poisson-sampled Gaussian mechanism.

Let:

\[
q=\frac{B_{\mathrm{expected}}}{N}
\]

where:

- \(q\): Device sampling probability.
- \(B_{\mathrm{expected}}\): Expected number of sampled devices.
- \(N\): Total number of devices.

Each device is independently sampled with probability \(q\).

The underlying DP-SGD mechanism is intended to use per-device gradient clipping:

\[
g_j=\nabla_\theta L_j(\theta)
\]

\[
\bar g_j=
g_j\min\left(1,\frac{C_g}{\|g_j\|_2}\right)
\]

The clipped gradients are aggregated and Gaussian noise is added:

\[
\widetilde g_t=
\frac{
\sum_{j\in\mathcal B_t}\bar g_j+
\mathcal N(0,\sigma^2 C_g^2 I)
}{
qN
}
\]

where:

- \(C_g\): Per-device gradient clipping norm.
- \(\sigma\): Gaussian noise multiplier.
- \(\mathcal B_t\): Poisson-sampled device batch.
- \(t\): Training step.

**Important:** The current experiment calculates privacy accounting for this assumed mechanism. The actual gradient clipping and noise addition have not yet been implemented or experimentally verified.

## 5. Rényi Differential Privacy Accounting

The privacy accountant uses the `dp-accounting` Python library.

The Gaussian mechanism is represented by:

\[
\operatorname{GaussianDpEvent}(\sigma)
\]

Poisson sampling is represented by:

\[
\operatorname{PoissonSampledDpEvent}(q,\operatorname{GaussianDpEvent}(\sigma))
\]

For \(T\) repeated training steps, the accountant composes the same sampled Gaussian event \(T\) times.

The resulting RDP guarantee is converted into an approximate differential privacy guarantee:

\[
\epsilon(\delta)=
\min_{\alpha>1}
\left[
\epsilon_{\mathrm{RDP}}(\alpha)
+
\frac{\ln(1/\delta)}{\alpha-1}
\right]
\]

The accountant evaluates the configured RDP orders and returns the smallest calculated epsilon together with its selected order.

### 5.1 Accountant Configuration

| Parameter | Value |
|---|---:|
| Adjacency | Add/remove one device |
| Sampling mechanism | Poisson sampling |
| Gaussian mechanism | Gaussian DP event |
| Accountant | RDP accountant |
| Training steps | 1,000 |
| Expected batch size | 5 devices |
| Target delta | \(10^{-5}\) |
| RDP orders | Integer orders 2–256 |
| Noise multipliers | 1, 2, 4, 8 |
| Device populations | 50, 100, 500 |

## 6. Experimental Environment

The experiment was executed in an isolated Python environment.

| Component | Version |
|---|---|
| Operating system | Linux |
| Python | 3.10.12 |
| dp-accounting | 0.7.0 |
| NumPy | 2.2.6 |
| RDP accountant | dp_accounting.rdp.RdpAccountant |

The dedicated environment is:

`~/puf_dp_env`

The existing repository `.venv` was not modified for this experiment.

## 7. Experimental Results

The experiment evaluated 12 configurations.

### 7.1 Privacy Budget Results

| Devices | Noise 1 | Noise 2 | Noise 4 | Noise 8 |
|---:|---:|---:|---:|---:|
| 50 | 27.163494 | 9.091145 | 3.743129 | 1.692198 |
| 100 | 12.062935 | 4.025976 | 1.728782 | 0.794014 |
| 500 | 2.107753 | 0.686185 | 0.301161 | 0.139349 |

All results use:

\[
T=1000,\quad B_{\mathrm{expected}}=5,\quad
\delta=10^{-5}
\]

### 7.2 Optimal RDP Orders

| Devices | Noise 1 | Noise 2 | Noise 4 | Noise 8 |
|---:|---:|---:|---:|---:|
| 50 | 2 | 4 | 6 | 12 |
| 100 | 3 | 6 | 11 | 21 |
| 500 | 8 | 24 | 48 | 94 |

These are optimal orders only among the tested integer orders from 2 through 256.

The 50-device, noise-multiplier-1 configuration selects order 2, which is the lower boundary of the tested range. Its numerical optimum therefore requires further refinement.

## 8. Analysis and Interpretation

### 8.1 Effect of Device Population

Increasing the number of independent devices reduces the sampling probability when expected batch size is held constant.

For example:

\[
q_{50}=\frac{5}{50}=0.10
\]

\[
q_{100}=\frac{5}{100}=0.05
\]

\[
q_{500}=\frac{5}{500}=0.01
\]

The results show that increasing the number of independent privacy units can substantially reduce the calculated privacy budget.

For noise multiplier 4:

- 50 devices: \(\epsilon=3.743129\).
- 100 devices: \(\epsilon=1.728782\).
- 500 devices: \(\epsilon=0.301161\).

### 8.2 Effect of Gaussian Noise

Increasing the Gaussian noise multiplier reduces the calculated privacy budget.

For 500 devices:

- Noise 1: \(\epsilon=2.107753\).
- Noise 2: \(\epsilon=0.686185\).
- Noise 4: \(\epsilon=0.301161\).
- Noise 8: \(\epsilon=0.139349\).

However, stronger noise can reduce the utility of the trained model. This must be measured through subsequent experiments.

### 8.3 Expected Training Exposure

The expected number of device exposures per training step is \(qN\).

The approximate expected epochs are:

\[
E_{\mathrm{epochs}}=Tq
\]

| Devices | Sampling probability | Expected epochs |
|---:|---:|---:|
| 50 | 0.10 | 100 |
| 100 | 0.05 | 50 |
| 500 | 0.01 | 10 |

Therefore, the three population configurations do not have equal training exposure.

Future privacy-utility comparisons must control for training exposure or explicitly account for the difference.

## 9. Numerical and Methodological Limitations

1. The accountant uses a finite integer RDP order grid from 2 to 256. The selected order is not necessarily the global optimum over all real orders.

2. The earlier fractional-order calculation generated convergence warnings for some orders at sampling probability 0.1 and noise multiplier 1. Those orders were excluded by the accountant.

3. The current experiment does not implement gradient clipping, Gaussian noise addition, model optimization or DP-SGD.

4. No machine-learning attack has yet been evaluated against a DP-trained model.

5. More CRPs from the same device do not increase the number of independent device-level privacy units.

6. The privacy guarantee applies to the modeled device contributions and mechanism. It does not automatically protect a target PUF whose raw CRPs are independently exposed to an attacker.

7. The privacy guarantee depends on the complete implementation following the accounted sampling, clipping, noise and release assumptions.

8. Hyperparameter selection, model selection and any additional private-data-dependent releases must also be considered in the final privacy analysis.

## 10. Implementation Files

The experiment created the following files:

**Python implementation**

`src/experiments/device_level_dp_accounting.py`

**CSV results**

`results/dp_privacy_accounting/device_level_dp_privacy_results.csv`

**Experiment metadata**

`results/dp_privacy_accounting/experiment_metadata.json`

The Python script calculates all 12 configurations and saves the results and configuration metadata.

## 11. Reproduction Instructions

Activate the dedicated environment:

```bash
source ~/puf_dp_env/bin/activate
```

Navigate to the repository:

```bash
cd ~/BandlaRavi/M.Tech_project
```

Run the experiment:

```bash
python -m src.experiments.device_level_dp_accounting
```

The output CSV and JSON metadata are regenerated in:

`results/dp_privacy_accounting/`

## 12. Next Research Milestones

The following work remains:

1. Refine the RDP order grid and numerical accounting.
2. Establish a population of independent simulated APUF devices.
3. Implement per-device loss computation.
4. Implement whole-device gradient clipping.
5. Implement Poisson device sampling.
6. Implement Gaussian noise addition and DP-SGD optimization.
7. Evaluate non-private and DP-trained models under matched training exposure.
8. Evaluate response-prediction attacks on unseen challenges.
9. Evaluate device-membership inference against the released model.
10. Compare privacy, prediction utility and attack performance across noise multipliers.
11. Extend the experiments to additional PUF architectures where feasible.

## 13. Current Research Status

**Completed:** Initial device-level RDP privacy-accounting experiment.

**Not yet completed:** DP-SGD implementation, protected model training, attack evaluation, physical FPGA validation and end-to-end authentication evaluation.

The present results establish an initial theoretical accounting baseline. They do not yet establish that the proposed approach prevents machine-learning modeling attacks.

The next major milestone is implementing and validating device-level DP-SGD using independent simulated PUF instances.
