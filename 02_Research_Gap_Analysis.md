# Research Gap Analysis – PUF Security and Privacy

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Preliminary Evidence-Based Analysis  
**Date:** 11 December 2026

---

## 1. Purpose

This document evaluates existing research to identify potential research gaps in:

1. Machine learning-resistant PUF architectures.
2. Differential privacy and PUF information protection.
3. Reliability-aware PUF authentication.
4. FPGA-based hardware security.
5. PUF integration into Design for Testability (DFT).

The gaps documented here are preliminary. They must be validated through a more extensive literature review before being claimed as original contributions.

## 2. Analysis of Important Existing Research

### 2.1 Ferens et al. (2026): Systematic Literature Review

**Title:** Modeling of Physical Unclonable Functions (PUF): A Systematic Literature Review.

**Journal:** Computers & Security, Volume 166, Article 104885.

**DOI:** https://doi.org/10.1016/j.cose.2026.104885

**Key findings:**

- Systematically reviews 254 papers.
- Classifies PUF designs, applications, operational characteristics and defensive techniques.
- Examines different machine learning modeling methods.
- Discusses both successful and unsuccessful modeling attempts.
- Identifies trends and future research directions.

**Relevance:** This is the primary starting point for our literature review.

**Research implication:** A general claim that machine learning modeling attacks are a new PUF security problem is not defensible. We need a narrower and better-supported contribution.

### 2.2 van Dijk and Jin (2023): PUF Interface Security

**Title:** A Theoretical Framework for the Analysis of Physical Unclonable Function Interfaces and Its Relation to the Random Oracle Model.

**Journal:** Journal of Cryptology, Volume 36, Article 35.

**DOI:** https://doi.org/10.1007/s00145-023-09475-1

**Key findings:**

- Studies security assumptions associated with PUF interfaces.
- Discusses information leakage through challenge-response pairs.
- Develops a theoretical framework for analyzing PUF interfaces.
- Explores how an adversary with access to CRP training information affects security assumptions.

**Research implication:** The proposed defense must be evaluated at the actual information-release interface. Merely changing software training features is insufficient.

### 2.3 Machine Learning Attacks on Challenge-Response Obfuscations in Strong PUFs (2024)

**Conference:** IEEE HOST 2024.

**DOI:** https://doi.org/10.1109/HOST55342.2024.10545395

**Key findings:**

- Studies attacks against RSO-PUF and an ML-resilient Arbiter-PUF design.
- Investigates CMA-ES, Logistic Regression, SVM and MLP.
- Reports successful attacks against the evaluated obfuscation configurations.

**Research implication:** Evaluating only conventional ML algorithms is insufficient. The proposed mechanism must be tested against adaptive attacks.

### 2.4 Homogeneous and Heterogeneous Feed-Forward XOR PUFs (2020)

**Journal:** IEEE Transactions on Information Forensics and Security, Volume 15.

**DOI:** https://doi.org/10.1109/TIFS.2020.2968113

**Key findings:**

- Studies feed-forward XOR PUF architectures.
- Evaluates uniqueness, attack resistance, reliability and randomness.
- Investigates the reliability challenges of feed-forward structures.
- Includes Xilinx Artix-7 hardware implementation.

**Research implication:** Our experimental comparison must include architectural defenses and reliability measurements, not only software perturbation.

### 2.5 Reliable and Modeling-Attack-Resistant Feed-Forward Crossbar Matrix Arbiter PUF (2026)

**Journal:** Electronics, Volume 15, Issue 7, Article 1375.

**DOI:** https://doi.org/10.3390/electronics15071375

**Key findings:**

- Proposes a feed-forward crossbar matrix Arbiter PUF.
- Combines crossbar path structures and internal feed-forward control.
- Includes metastability-aware response reliability mechanisms.
- Implements the architecture on Xilinx Artix-7 FPGA.
- Evaluates modeling attacks, reliability and hardware overhead.

**Research implication:** This is a major recent competitor. Our future design must be compared against its architectural approach and reported evaluation metrics.

### 2.6 PUF-Based Hardware Security for DFT (2022)

**Title:** A Low-Overhead PUF Based Hardware Security Technique to Prevent Scan Chain Attacks for Industry-Standard DFT Architecture.

**Conference:** IEEE MWSCAS 2022.

**DOI:** https://doi.org/10.1109/MWSCAS54063.2022.9859268

**Key findings:**

- Uses PUF authentication to control access to DFT structures.
- Restricts unauthorized access to scan-chain and test circuitry.
- Reports implementation on a Zynq UltraScale+ ZCU102 FPGA.
- Evaluates area, power and latency overhead.

**Research implication:** PUF-based DFT security is an established research direction. A new contribution must go beyond simply adding a PUF authentication block to a scan chain.

### 2.7 3PAA: A Private PUF Protocol for Anonymous Authentication (2021)

**Journal:** IEEE Transactions on Information Forensics and Security, Volume 16, Pages 756–769.

**DOI:** https://doi.org/10.1109/TIFS.2020.3021917

**Key findings:**

- Proposes a private PUF-based anonymous authentication protocol.
- Avoids storing raw CRPs in a secure database.
- Provides cryptographic security analysis.
- Reports a prototype using a Z-Turn board with Artix-7 FPGA.

**Research implication:** Privacy-preserving authentication is already studied in PUF systems. However, cryptographic privacy protocols and differential privacy are different mathematical approaches.

### 2.8 Obfuscated Refresh-Key PUF (2026)

**Title:** An Obfuscated Refresh-Key PUF Resilient to Machine Learning Attacks and Privacy-Preserving Protocol.

**Journal:** Microelectronics Journal.

**DOI:** https://doi.org/10.1016/j.mejo.2026.107208

**Key findings:**

- Proposes an obfuscated refreshable-key PUF.
- Uses an optimized lightweight PRESENT-based confusion layer.
- Investigates LR, ANN, SVM and CMA-ES attacks.
- Reports FPGA implementation and reliability evaluation.
- Introduces a challenge-response partitioning authentication protocol.

**Research implication:** This is another direct competitor. Our research must identify a technically meaningful difference rather than proposing another generic obfuscation layer.

---

## 3. Preliminary Comparison of Existing Approaches

| Research direction | Existing evidence | Remaining investigation |
|---|---|---|
| ML-resistant PUF architectures | Multiple structural and obfuscation-based defenses exist | Robustness against adaptive attacks |
| PUF interface protection | Formal interface models have been developed | Deployment-specific threat assumptions |
| Privacy-preserving PUF authentication | Cryptographic protocols exist | Applicability of formal DP to the observable interface |
| Reliability-aware PUF design | Reliability metrics and hardware solutions exist | Joint privacy, attack and authentication trade-offs |
| FPGA implementation | Multiple Artix-7 and Zynq implementations exist | Hardware validation of our eventual mechanism |
| PUF-based DFT security | Scan-chain access-control architectures exist | Whether ML-resistant PUF protection adds a measurable security contribution |

## 4. Preliminary Research Gap Hypotheses

### Gap 1: Formal differential privacy for PUF information release

Investigate whether a meaningful differential privacy mechanism can be designed for a precisely defined PUF information-release process.

Questions:

- What is the private information?
- What are the neighboring datasets?
- What is the observable mechanism?
- What is the sensitivity?
- How should repeated observations be accounted for?
- Does the guarantee actually restrict information available to the modeling attacker?

This gap is not yet confirmed. A targeted review of DP, PUF interfaces, privacy-preserving protocols and hardware security is required.

### Gap 2: Resistance to adaptive attacks

Investigate whether the protection mechanism remains effective when an attacker knows its design and can adapt the attack strategy.

Evaluation should include:

- Logistic Regression.
- SVM.
- Neural networks.
- CMA-ES.
- Other relevant attacks identified through the literature.

### Gap 3: Joint security and reliability evaluation

Investigate whether a protection mechanism can improve modeling resistance without making legitimate authentication unreliable.

Evaluation should consider:

- Attack prediction performance.
- BER.
- Intra-device and inter-device Hamming distance.
- FAR and FRR.
- Environmental variation.
- Hardware overhead.

### Gap 4: Hardware-feasible protection

Investigate whether the proposed mechanism can be implemented efficiently using RTL and FPGA technology.

The design must be assessed for:

- LUT and flip-flop utilization.
- Latency.
- Power.
- Additional circuit complexity.
- Functional correctness.

### Gap 5: Connection to DFT security

Investigate whether the proposed protection mechanism can provide a measurable benefit when integrated into a PUF-authenticated DFT architecture.

Potential evaluation targets include:

- Unauthorized scan-chain access.
- Authentication failure handling.
- Test-mode access control.
- Hardware overhead.

This should remain a separate research direction until its novelty and scope are established.

---

## 5. Two Candidate Research Directions

### Direction A: Reliability-Aware PUF Response Protection

Focus:

- Protect the information exposed through a PUF interface.
- Investigate formal privacy mechanisms.
- Resist adaptive modeling attacks.
- Maintain authentication reliability.
- Prepare the architecture for FPGA implementation.

### Direction B: ML-Resistant PUF Authentication for Secure DFT

Focus:

- Develop or select a suitable PUF architecture.
- Integrate it into scan-chain or test-mode access control.
- Evaluate ML modeling resistance.
- Evaluate unauthorized DFT access.
- Measure FPGA implementation overhead.

### Preliminary comparison

| Criterion | Direction A | Direction B |
|---|---|---|
| Connection to original research | Very strong | Strong |
| Differential privacy relevance | Direct research question | Optional |
| DFT relevance | Requires application integration | Direct |
| ML attack evaluation | Central | Central |
| FPGA feasibility | To be investigated | Supported by existing DFT approaches |
| Research scope | Privacy and PUF security | PUF and DFT security |

---

## 6. Current Research Decision

**Decision:** Do not finalize Direction A or Direction B yet.

Both directions will be investigated before selecting the final research problem.

The selection will be based on:

1. Novelty supported by literature.
2. Mathematical feasibility.
3. Realistic attacker model.
4. Availability of suitable PUF datasets and simulation tools.
5. Ability to reproduce important baseline results.
6. Software implementation feasibility.
7. FPGA implementation feasibility.
8. Potential for a meaningful journal contribution.

## 7. Required Next Investigations

1. Conduct a focused search for differential privacy applied specifically to PUFs and hardware authentication.
2. Examine recent adaptive modeling attacks in detail.
3. Compare existing structural and obfuscation-based PUF defenses.
4. Examine PUF-based DFT access-control architectures.
5. Identify available open-source PUF simulators, datasets and hardware implementations.
6. Construct a research gap matrix supported by primary papers.
7. Finalize the research direction only after evidence-based comparison.

## 8. Conclusion

Existing research demonstrates that PUF modeling attacks, adaptive countermeasures, reliability-aware designs, privacy-preserving authentication and FPGA-based PUF implementations are all established areas.

Consequently, the proposed work must not rely on generic Gaussian noise injection or simple PUF authentication as its claimed novelty.

The next stage will identify a specific, measurable and mathematically defensible contribution that addresses a limitation not adequately resolved by existing approaches.

**Status:** Preliminary research gap analysis. No final novelty claim has been established.
