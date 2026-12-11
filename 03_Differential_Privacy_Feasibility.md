# Differential Privacy Feasibility Analysis for PUF Security

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Preliminary Technical Investigation  
**Date:** 11 December 2026

---

## 1. Purpose

This document investigates whether Differential Privacy (DP) can provide a mathematically valid and practically useful protection mechanism for Physical Unclonable Function (PUF) architectures.

The investigation focuses on:

1. Understanding the mathematical requirements of DP.
2. Identifying the correct privacy unit for PUF information.
3. Distinguishing differential privacy from general privacy-preserving authentication.
4. Examining existing hardware-based DP implementations.
5. Investigating the relationship between DP and ML-based PUF modeling attacks.
6. Identifying possible software and FPGA implementation approaches.

The objective is not to assume that DP is suitable, but to determine whether its formal guarantees can address a clearly defined PUF security problem.

## 2. Background

Differential Privacy is a mathematical framework that quantifies how much the output of a mechanism can change when one unit of private information is modified.

A randomized mechanism is said to satisfy (epsilon, delta)-differential privacy when, for every pair of neighboring datasets D and D', and every possible output event S:

P[M(D) in S] <= exp(epsilon) P[M(D') in S] + delta

where:

- M is the randomized mechanism.
- D and D' are neighboring datasets.
- epsilon controls the privacy loss.
- delta is the approximate-DP failure parameter.
- S represents an event in the mechanism's output space.

The neighboring-dataset definition is fundamental. It determines what information the guarantee actually protects.

A Gaussian mechanism can provide an approximate differential privacy guarantee when noise is calibrated using the global L2 sensitivity of the function being released and the chosen privacy parameters.

## 3. Important Existing Research

### 3.1 Differential Privacy by Low-Power SRAM Memory (2024)

**Title:** Two Birds With One Stone: Differential Privacy by Low-Power SRAM Memory.

**Authors:** Jianqing Liu, Na Gong and Hritom Das.

**Journal:** IEEE Transactions on Dependable and Secure Computing, Volume 21, Issue 6, 2024, Pages 5706–5719.

**DOI:** https://doi.org/10.1109/TDSC.2024.3382630

**Research approach:**

- Investigates hardware-based local differential privacy.
- Uses controlled SRAM noise rather than relying entirely on software-generated noise.
- Studies theoretical privacy properties.
- Includes hardware design and experimental evaluation.
- Investigates privacy and power-efficiency trade-offs.

**Relevance to this research:**

This paper demonstrates that hardware-based DP is an established research direction.

Our work must therefore not claim that merely implementing Gaussian noise or differential privacy in hardware is a new contribution.

### 3.2 Theoretical Framework for PUF Interfaces (2023)

**Title:** A Theoretical Framework for the Analysis of Physical Unclonable Function Interfaces and Its Relation to the Random Oracle Model.

**Authors:** Marten van Dijk and Chenglu Jin.

**Journal:** Journal of Cryptology, Volume 36, Article 35, 2023.

**DOI:** https://doi.org/10.1007/s00145-023-09475-1

**Research approach:**

- Formally investigates PUF interfaces.
- Studies the security implications of challenge-response observations.
- Considers adversarial prediction models.
- Develops theoretical security analysis for a PUF-based construction.

**Relevance to this research:**

This paper is important for defining the actual information exposed to an attacker.

Our DP mechanism must be integrated into a well-defined PUF information-release process.

### 3.3 NIST SP 800-226 (2025)

**Title:** Guidelines for Evaluating Differential Privacy Guarantees.

**Authors:** Joseph Near, David Darais and Naomi Lefkovitz.

**Publication:** NIST Special Publication 800-226, March 2025.

**DOI:** https://doi.org/10.6028/NIST.SP.800-226

**Important topics:**

- Privacy parameters.
- Unit of privacy.
- Utility and bias.
- Algorithm correctness.
- Query model.
- Trust model.
- Side-channel exposure.
- Security and access control.

**Relevance to this research:**

This publication will be used as a methodological reference when defining and evaluating our DP guarantee.

## 4. The Critical Question: What Is the Privacy Unit in a PUF?

Before designing a DP mechanism, we must determine what information is private.

Several possible definitions exist.

### 4.1 CRP-Level Privacy

A single challenge-response pair is treated as one protected unit.

The mechanism would investigate limiting how much an individual CRP affects a released dataset or output.

Important limitation:

Protecting one CRP does not automatically protect the entire challenge-response mapping. Multiple observations and privacy composition must be considered.

### 4.2 Device-Level Privacy

All challenge-response information belonging to a particular physical device is treated as one protected unit.

The mechanism would investigate the effect of including or excluding an entire device's information.

Important limitation:

This definition may be relevant to multi-device datasets or shared-model training, but it does not automatically protect a physical PUF that an attacker can query directly.

### 4.3 Response-Level Privacy

An individual response or response vector is considered protected information.

This requires a precise definition of neighboring responses, the output mechanism and the sensitivity metric.

Important limitation:

Changing one response bit and changing an entire response vector represent very different privacy assumptions.

### 4.4 Secret-Level Privacy

The underlying PUF-dependent information or device fingerprint is considered private.

This is a more demanding formulation. We must define what it means for two PUF instances or secret states to be neighboring and how the mechanism hides the relevant information.

Standard record-level DP cannot simply be assumed to provide this guarantee.

## 5. Candidate DP Mechanisms to Investigate

### 5.1 Gaussian Mechanism

The classical Gaussian mechanism releases:

M(D) = f(D) + N(0, sigma^2 I)

where f(D) is the defined query result and the noise is calibrated using its global L2 sensitivity.

A commonly used sufficient calibration for 0 < epsilon < 1 is:

sigma >= Delta2 * sqrt(2 ln(1.25/delta)) / epsilon

where Delta2 is the global L2 sensitivity.

Research requirements:

- Define the query function.
- Define neighboring datasets.
- Derive global L2 sensitivity.
- Select valid epsilon and delta.
- Account for multiple releases.
- Evaluate utility and authentication reliability.

### 5.2 Local Differential Privacy

Local differential privacy applies randomized protection at the data source before the data is collected by an external party.

Potential relevance:

- Response reporting.
- Device telemetry.
- CRP statistics.
- Information released by a PUF interface.

Research requirement:

The randomized response mechanism must be designed so that it has a defensible privacy guarantee and does not make legitimate authentication unusable.

### 5.3 Hardware-Assisted Differential Privacy

Investigate whether hardware noise sources can support a formally calibrated privacy mechanism.

Relevant research:

Liu, Gong and Das (2024), who investigate controlled SRAM noise for local differential privacy.

Research questions:

- Can an available FPGA platform demonstrate suitable controlled noise?
- Can the mechanism provide the required probability distribution?
- Can the theoretical privacy guarantee be preserved under finite precision?
- Are hardware side channels relevant?
- What is the overhead?

An FPGA implementation must not be represented as equivalent to a custom SRAM silicon implementation unless the underlying hardware mechanism is actually reproduced.

## 6. Why the Previous Gaussian Noise Experiment Was Insufficient

The previous research added Gaussian noise to parity-based feature vectors before machine learning evaluation.

This demonstrated an experimental relationship between feature perturbation and attack performance.

However, the following questions remain unresolved:

1. What is the precise private dataset?
2. What constitutes neighboring data?
3. What is the global sensitivity of the released function?
4. Does the noise operate on the actual information available to the attacker?
5. How is privacy loss accumulated across repeated CRP observations?
6. Does the mechanism preserve legitimate authentication?
7. Does the mechanism remain effective when the attacker knows the defense?

Consequently, the previous experiment will be retained as a historical baseline, not accepted as a proven deployable DP defense.

## 7. Relationship Between Differential Privacy and PUF Modeling Attacks

Differential privacy limits changes in the output distribution caused by a defined change in private input information.

PUF modeling attacks attempt to learn the relationship between challenges and responses.

These are related but different security objectives.

A DP guarantee does not automatically imply that an attacker cannot model a PUF.

Similarly, a reduction in ML prediction accuracy does not automatically establish differential privacy.

Our research must experimentally and mathematically evaluate both properties separately.

## 8. Candidate Research Scenarios

### Scenario A: DP for Released CRP Datasets

Investigate whether a useful DP mechanism can protect a dataset of PUF observations released to an external analyst or service.

Evaluation:

- Privacy guarantee.
- Attack performance.
- Dataset utility.
- Composition.
- Reliability implications.

### Scenario B: DP at a PUF Information-Release Interface

Investigate whether a PUF interface can release carefully randomized information while maintaining useful authentication functionality.

Evaluation:

- Attacker observations.
- Privacy guarantee.
- Adaptive modeling attacks.
- Authentication error.
- Interface overhead.

### Scenario C: Hardware-Assisted Privacy Mechanism

Investigate whether a hardware-based mechanism can provide privacy protection for a defined PUF information-release process.

Evaluation:

- Mathematical privacy analysis.
- Hardware architecture.
- Noise quality.
- Power and area.
- Authentication reliability.

These scenarios are alternatives for research investigation, not finalized architectures.

## 9. Preliminary Feasibility Assessment

| Criterion | Current assessment | Further requirement |
|---|---|---|
| Mathematical DP formulation | Unresolved | Define privacy unit and adjacency |
| PUF interface protection | Unresolved | Formal system and attacker model |
| Resistance to adaptive attacks | Unresolved | Strong attack experiments |
| Authentication reliability | Unresolved | BER, FAR, FRR and EER |
| Hardware feasibility | Possible in principle | Select hardware mechanism |
| FPGA validation | Planned | Determine available board and toolchain |
| Research novelty | Not established | Complete targeted literature review |

## 10. Go/No-Go Conditions for Retaining DP

Differential privacy will remain central to the proposed research only if we can establish:

1. A meaningful and defensible privacy unit.
2. A clear neighboring-input definition.
3. A formally defined randomized mechanism.
4. A valid sensitivity derivation.
5. A correct privacy accountant for repeated releases.
6. A connection between the protected output and the attacker's actual observations.
7. Measurable legitimate authentication utility.
8. A feasible implementation strategy.

If these conditions cannot be met, we will investigate a different formally justified PUF protection approach rather than retain DP merely because it appears in the original paper title.

## 11. Current Research Decision

**Decision: Differential privacy remains a candidate mechanism, not a confirmed solution.**

The next stage will investigate the three candidate scenarios and compare their mathematical validity, practical relevance, implementation feasibility and research novelty.

No DP guarantee or resistance-to-modeling-attack claim will be made without supporting proof and experimental results.

## 12. References

1. Liu, J., Gong, N., & Das, H. (2024). Two Birds With One Stone: Differential Privacy by Low-Power SRAM Memory. IEEE Transactions on Dependable and Secure Computing, 21(6), 5706–5719. https://doi.org/10.1109/TDSC.2024.3382630

2. van Dijk, M., & Jin, C. (2023). A Theoretical Framework for the Analysis of Physical Unclonable Function Interfaces and Its Relation to the Random Oracle Model. Journal of Cryptology, 36, 35. https://doi.org/10.1007/s00145-023-09475-1

3. Near, J., Darais, D., & Lefkovitz, N. (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST Special Publication 800-226. https://doi.org/10.6028/NIST.SP.800-226

---

**Status:** Preliminary feasibility investigation. The final DP mechanism and research contribution have not been selected.
