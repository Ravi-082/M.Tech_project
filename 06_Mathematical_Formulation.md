# Mathematical Formulation of the PUF Protection Framework

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Preliminary Mathematical Formulation  
**Date:** 11 December 2026

---

## 1. Purpose

This document establishes the mathematical foundation for the proposed PUF protection framework.

The objectives are to:

1. Define the PUF response-generation model.
2. Define the information available to an attacker.
3. Formalize the authentication process.
4. Identify possible privacy units and adjacency relations.
5. Establish the requirements for a differentially private mechanism.
6. Identify how repeated queries affect privacy.
7. Define authentication reliability constraints.
8. Establish mathematical conditions for evaluating protection effectiveness.

No final protection mechanism or differential privacy guarantee is claimed at this stage.

## 2. PUF Response-Generation Model

Let:

- \(C\) represent an input challenge.
- \(K\) represent device-specific physical characteristics.
- \(E\) represent environmental conditions.
- \(R\) represent the generated PUF response.

The PUF response is modeled as:

\[
R=F_K(C;E)
\]

For an ideal deterministic PUF under fixed environmental conditions:

\[
R=F_K(C)
\]

In a physical implementation, environmental and measurement variations may affect the response.

For the initial software experiments, the following architectures will be considered:

- Arbiter PUF (APUF).
- XOR Arbiter PUF (XOR-APUF).
- Interpose PUF (IPUF).

The architecture-specific response-generation functions must be defined separately.

## 3. Attacker Observation Model

Let the attacker submit a challenge \(C_i\) and observe an externally released value \(Y_i\).

The general information-release function is:

\[
Y_i=M(C_i,R_i,S_i)
\]

where:

- \(M\) is the protection or information-release mechanism.
- \(R_i\) is the internally generated PUF response.
- \(S_i\) represents mechanism state.

The attacker observes:

\[
D_A=\{(C_1,Y_1),(C_2,Y_2),\ldots,(C_n,Y_n)\}
\]

where \(D_A\) is the attacker's collected dataset.

The attacker uses this dataset to construct a prediction function:

\[
\hat{F}(C)\rightarrow \hat{Y}
\]

The objective of modeling protection is to limit an attacker's ability to predict the protected information while preserving legitimate authentication.

**Important:** The attacker-observation model must match the actual hardware interface. If raw responses are accessible through another path, protecting only \(Y_i\) is insufficient.

## 4. Authentication Model

Let:

- \(Y\) be the information released by the device.
- \(T\) be the verifier's stored reference information.
- \(V\) be the verification function.
- \(A\) be the authentication decision.

The verification process is:

\[
A=V(Y,T)
\]

The authentication decision is:

\[
A\in\{\text{Accept},\text{Reject}\}
\]

A valid protection mechanism must preserve the ability of a legitimate device to authenticate.

The authentication reliability must be evaluated separately from the attacker's prediction performance.

## 5. Privacy Unit: Candidate Definitions

The privacy unit determines what information a privacy guarantee protects.

The following candidates will be investigated.

### 5.1 CRP-level privacy

One challenge-response pair is treated as the privacy unit.

A neighboring dataset differs in one CRP.

### 5.2 Response-level privacy

One response value is treated as the privacy unit.

A neighboring dataset differs in the response associated with a defined challenge.

### 5.3 Device-level privacy

All records associated with one physical PUF device are treated as the privacy unit.

A neighboring dataset differs in the complete contribution of one device.

### 5.4 Selection requirement

These definitions are not interchangeable.

The final privacy unit must be selected based on the actual security objective and attacker capabilities.

A CRP-level guarantee must not be described as device-level protection.

## 6. Differential Privacy Definition

A randomized mechanism \(M\) satisfies \((\epsilon,\delta)\)-differential privacy if, for every pair of neighboring inputs \(D\) and \(D'\), and every measurable output set \(S\):

\[
P[M(D)\in S]\leq e^\epsilon P[M(D')\in S]+\delta
\]

where:

- \(\epsilon\) controls the privacy loss.
- \(\delta\) represents the probability of exceeding the approximate privacy guarantee.
- \(D,D'\) are neighboring inputs.
- \(M\) is the randomized mechanism.

The neighboring relation must be explicitly defined before this guarantee can be applied.

## 7. Sensitivity Analysis

For a numerical query \(f\), the global \(L_2\) sensitivity is:

\[
\Delta_2(f)=\max_{D\sim D'}\|f(D)-f(D')\|_2
\]

where \(D\sim D'\) denotes the selected neighboring relation.

Sensitivity must be derived from the actual query and privacy unit.

It must not be assumed without justification.

The following must be documented:

1. Query function.
2. Neighboring relation.
3. Input bounds or clipping procedure, if required.
4. Sensitivity derivation.
5. Effect of sensitivity on the selected mechanism.

## 8. Gaussian Mechanism: Candidate Baseline

For a query with \(L_2\) sensitivity \(\Delta_2\), a Gaussian mechanism may be investigated.

The mechanism is:

\[
M(D)=f(D)+\mathcal{N}(0,\sigma^2 I)
\]

For the classical sufficient calibration under \(0<\epsilon<1\):

\[
\sigma\geq
\frac{\Delta_2\sqrt{2\ln(1.25/\delta)}}{\epsilon}
\]

This expression is a candidate baseline, not a complete privacy proof for the proposed PUF system.

The following must be established before using it:

- Correct sensitivity.
- Valid neighboring relation.
- Correct privacy unit.
- Appropriate mechanism output.
- Repeated-release composition.
- Whether the mechanism protects the actual attacker-visible interface.

## 9. Repeated Query and Privacy Composition

An attacker may collect information through multiple queries.

If a mechanism is invoked repeatedly, the total privacy loss must be analyzed.

For a basic sequential composition of \(n\) mechanisms, each satisfying \((\epsilon_i,\delta_i)\)-DP, a basic bound is:

\[
\epsilon_{\text{total}}=\sum_{i=1}^{n}\epsilon_i
\]

\[
\delta_{\text{total}}=\sum_{i=1}^{n}\delta_i
\]

More advanced composition or privacy accounting may provide tighter bounds, depending on the mechanism and assumptions.

The final framework must define:

- Whether repeated challenges are allowed.
- Whether responses are deterministic or randomized.
- Whether random state is reused.
- Whether the verifier tracks queries.
- Whether privacy accounting is maintained.
- Whether query limits are enforced.

## 10. Authentication Reliability Metrics

Protection must not make legitimate authentication unusable.

The following metrics will be considered.

### 10.1 Bit Error Rate

\[
BER=\frac{\text{Number of incorrect response bits}}
{\text{Total number of response bits}}
\]

### 10.2 False Acceptance Rate

\[
FAR=\frac{\text{Unauthorized attempts accepted}}
{\text{Total unauthorized attempts}}
\]

### 10.3 False Rejection Rate

\[
FRR=\frac{\text{Legitimate attempts rejected}}
{\text{Total legitimate attempts}}
\]

### 10.4 Equal Error Rate

EER is the operating point at which FAR and FRR are equal or approximately equal.

These metrics will be evaluated under relevant environmental and response-variation conditions.

## 11. Machine Learning Modeling Attack Metrics

The attacker's ability to predict responses will be evaluated using:

### 11.1 Prediction Accuracy

\[
Accuracy=\frac{TP+TN}{TP+TN+FP+FN}
\]

### 11.2 Balanced Accuracy

\[
BalancedAccuracy=\frac{TPR+TNR}{2}
\]

### 11.3 Prediction Error Rate

\[
ErrorRate=1-Accuracy
\]

Additional metrics may include ROC-AUC, attack advantage, and confidence intervals.

The final evaluation must compare:

1. Unprotected PUF baseline.
2. Protected PUF output.
3. Different modeling attack algorithms.
4. Different training dataset sizes.
5. Multiple independent PUF instances.
6. Multiple experimental seeds.

## 12. Security-Reliability Trade-off

The proposed framework must be evaluated using two independent objectives:

**Security objective:**

Reduce the attacker's ability to predict the protected information.

**Reliability objective:**

Preserve legitimate authentication performance.

A reduction in machine learning accuracy alone does not establish a valid security guarantee.

Similarly, a formal DP guarantee alone does not establish that the authentication system is reliable.

Both must be demonstrated.

## 13. Mathematical Questions to Resolve

The following questions remain open:

1. Which privacy unit is appropriate for the proposed system?
2. What neighboring relation represents the intended security objective?
3. What information is actually exposed by the hardware interface?
4. Can a valid sensitivity bound be derived?
5. Which DP mechanism, if any, is appropriate?
6. How should repeated queries be accounted for?
7. How can a verifier authenticate a randomized response?
8. What reliability threshold is acceptable?
9. Can the selected mechanism be implemented efficiently on a Xilinx FPGA?
10. Does the formal privacy guarantee meaningfully constrain the modeling attack?

## 14. Current Mathematical Status

| Component | Status |
|---|---|
| PUF response model | Defined at abstract level |
| Attacker observation model | Preliminary |
| Authentication model | Preliminary |
| Privacy unit | Pending |
| Adjacency relation | Pending |
| Mechanism selection | Pending |
| Sensitivity derivation | Pending |
| Privacy accounting | Pending |
| Authentication reliability constraints | Metrics identified |
| Security evaluation metrics | Metrics identified |
| Formal DP proof | Not established |

---

**Research principle:** No differential privacy claim will be made until the privacy unit, adjacency relation, mechanism, sensitivity, and composition are mathematically justified and correspond to the information actually observable by the attacker.
