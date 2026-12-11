# Literature Review – PUF Security Against Machine Learning Attacks

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Initial Literature Screening  
**Date:** 11 December 2026

---

## 1. Purpose

The purpose of this literature review is to identify existing research on:

1. Machine learning modeling attacks against PUF architectures.
2. Countermeasures against PUF modeling attacks.
3. Differential privacy and privacy-preserving PUF mechanisms.
4. PUF reliability and authentication.
5. FPGA-based PUF implementation.
6. Secure Design for Testability (DFT) architectures.

The review will identify established methods, their limitations, and potential research opportunities.

## 2. Preliminary Literature Matrix

| No. | Research paper | Year | Research area | Relevance |
|---|---|---:|---|---|
| 1 | Modeling of Physical Unclonable Functions: A Systematic Literature Review | 2026 | PUF modeling survey | Very high |
| 2 | A Theoretical Framework for the Analysis of PUF Interfaces and Its Relation to the Random Oracle Model | 2023 | PUF interface security | Very high |
| 3 | Machine Learning Attacks on Challenge-Response Obfuscations in Strong PUFs | 2024 | Adaptive modeling attacks | Very high |
| 4 | Homogeneous and Heterogeneous Feed-Forward XOR PUFs | 2020 | Reliability and attack resistance | High |
| 5 | Reliable and Modeling-Attack-Resistant Feed-Forward Crossbar Matrix Arbiter PUF | 2026 | FPGA and reliability | Very high |
| 6 | A Low-Overhead PUF Based Hardware Security Technique to Prevent Scan Chain Attacks | 2022 | PUF and DFT security | Very high |
| 7 | 3PAA: A Private PUF Protocol for Anonymous Authentication | 2021 | Privacy-preserving authentication | High |
| 8 | An Obfuscated Refresh-Key PUF Resilient to ML Attacks and Privacy-Preserving Protocol | 2026 | PUF protection and privacy | Very high |

## 3. Initial Research Observations

### 3.1 Machine Learning Modeling Attacks

Conventional delay-based PUFs can be vulnerable to modeling attacks when an adversary obtains sufficient challenge-response observations.

Relevant algorithms include:

- Logistic Regression
- Support Vector Machines
- Artificial Neural Networks
- Deep Neural Networks
- CMA-ES and other evolutionary optimization methods

The review must investigate both conventional and adaptive attacks.

### 3.2 Protection Mechanisms

Existing approaches include:

- Structural PUF modifications.
- XOR and feed-forward architectures.
- Challenge obfuscation.
- Response obfuscation.
- Controlled PUF interfaces.
- Cryptographic authentication protocols.

Our proposed mechanism must be compared against these approaches.

### 3.3 Differential Privacy

Differential privacy must be investigated separately from general privacy-preserving cryptographic protocols.

The research must establish:

- The protected dataset or information.
- The neighboring-dataset definition.
- The privacy mechanism.
- Sensitivity.
- Epsilon and delta.
- Privacy composition.
- The relationship between the mathematical guarantee and the attacker's observations.

No DP claim will be made without a valid formal analysis.

### 3.4 Reliability

Security improvements must be evaluated alongside:

- Bit Error Rate.
- Intra-device Hamming Distance.
- Inter-device Hamming Distance.
- False Acceptance Rate.
- False Rejection Rate.
- Equal Error Rate.

Temperature and voltage variations should be considered where experimental facilities permit.

### 3.5 Design for Testability

The review will investigate how PUF-based authentication can protect DFT interfaces, especially scan-chain access.

We must determine whether the final research should focus on:

1. PUF response protection against ML modeling attacks; or
2. Integrating an ML-resistant PUF mechanism into a secure DFT architecture.

These are related but distinct research problems.

## 4. Preliminary Research Gaps to Investigate

The following are hypotheses for further investigation, not confirmed research gaps:

1. Whether formal differential privacy can be applied meaningfully to a practical PUF information-release interface.
2. Whether protection mechanisms remain effective against adaptive ML attacks.
3. Whether security improvements can be achieved without unacceptable authentication reliability loss.
4. Whether a protection architecture can provide measurable hardware efficiency.
5. Whether PUF-based DFT authentication can benefit from an ML-resistant response architecture.

## 5. Important Research Principle

A reduction in ML prediction accuracy alone is not sufficient to establish PUF security.

The research must evaluate the actual attacker interface, legitimate authentication reliability, formal security properties, and implementation overhead.

## 6. References and Links

1. Ferens, M., Dushku, E., and Kosta, S. (2026). *Modeling of Physical Unclonable Functions (PUF): A Systematic Literature Review*. Computers & Security, 166, 104885. https://doi.org/10.1016/j.cose.2026.104885

2. van Dijk, M., and Jin, C. (2023). *A Theoretical Framework for the Analysis of Physical Unclonable Function Interfaces and Its Relation to the Random Oracle Model*. Journal of Cryptology, 36, 35. https://doi.org/10.1007/s00145-023-09475-1

3. *Machine Learning Attacks on Challenge-Response Obfuscations in Strong PUFs*. IEEE HOST, 2024. https://doi.org/10.1109/HOST55342.2024.10545395

4. *Homogeneous and Heterogeneous Feed-Forward XOR Physical Unclonable Functions*. IEEE Transactions on Information Forensics and Security, 2020. https://doi.org/10.1109/TIFS.2020.2968113

5. Yan, X., Zhang, C., Wu, H., and Zhang, Y. (2026). *Reliable and Modeling-Attack-Resistant Feed-Forward Crossbar Matrix Arbiter PUF for Anti-Counterfeiting Authentication*. Electronics, 15(7), 1375. https://doi.org/10.3390/electronics15071375

6. *A Low-Overhead PUF Based Hardware Security Technique to Prevent Scan Chain Attacks for Industry-Standard DFT Architecture*. IEEE MWSCAS, 2022. https://doi.org/10.1109/MWSCAS54063.2022.9859268

7. Chaterjee, U., Mukhopadhyay, D., and Chakraborty, R. S. (2021). *3PAA: A Private PUF Protocol for Anonymous Authentication*. IEEE Transactions on Information Forensics and Security, 16.

8. *An Obfuscated Refresh-Key PUF Resilient to Machine Learning Attacks and Privacy-Preserving Protocol*. Microelectronics Journal, 2026. https://doi.org/10.1016/j.mejo.2026.107208

---

**Status:** Initial screening only. Each paper must be examined in detail before the research gap and novelty are finalized.
