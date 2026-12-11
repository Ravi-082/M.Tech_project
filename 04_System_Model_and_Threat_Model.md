# System Model and Threat Model for Protected PUF Architectures

**Project:** Protection of PUF Architectures Against Machine Learning Modeling Attacks  
**Version:** 0.1  
**Status:** Preliminary System and Threat Model  
**Date:** 11 December 2026

---

## 1. Purpose

This document defines the preliminary system model and threat model for investigating protection mechanisms against machine learning modeling attacks on delay-based Physical Unclonable Functions.

The objectives are:

1. Define the components of the PUF-based security system.
2. Identify the protected assets.
3. Define the attacker objectives and capabilities.
4. Identify the information observable by an attacker.
5. Establish the trust boundaries.
6. Identify assumptions and out-of-scope attacks.
7. Establish the requirements for a deployable protection mechanism.
8. Determine whether a differential privacy mechanism can protect the defined information-release process.

The model will be refined after the architecture and privacy formulation are finalized.

## 2. System Overview

The proposed system initially considers a delay-based PUF architecture connected to a protection and authentication interface.

The conceptual processing flow is:

1. A challenge is submitted to the PUF system.
2. The physical PUF processes the challenge.
3. The PUF generates a device-dependent response.
4. A protection mechanism controls the information released through the interface.
5. The authentication system evaluates the released information.
6. An authentication decision is produced.

The exact implementation of the protection mechanism has not yet been selected.

## 3. Mathematical System Model

### 3.1 PUF Response Generation

Let:

- C represent a PUF challenge.
- K represent the device-specific physical characteristics.
- E represent operating conditions.
- F represent the PUF response-generation function.
- R represent the generated response.

The response-generation process is represented as:

R = F_K(C; E)

The output may be affected by manufacturing variation and operating conditions.

For the initial investigation, the following delay-based architectures will be considered:

1. Arbiter PUF (APUF).
2. XOR Arbiter PUF (XOR-APUF).
3. Interpose PUF (IPUF).

### 3.2 Protected Response Interface

Let M represent the proposed protection mechanism.

The information released through the interface is represented as:

Y = M(C, R, S)

where:

- C is the challenge.
- R is the raw PUF response.
- S is the protection mechanism state.
- Y is the observable output.

This is a general interface representation, not a finalized algorithm.

The research must determine whether M operates on the physical response path, the response-release process, or another precisely defined information-release mechanism.

The mechanism must not assume that an attacker receives noisy information if the raw response remains externally accessible.

### 3.3 Authentication

Let V represent the verification process.

The authentication result can be represented as:

A = V(Y, T)

where:

- Y is the released information.
- T represents the required verification information.
- A represents the authentication decision.

The exact verification protocol, enrollment procedure, and reference-data requirements remain to be defined.

## 4. System Components

The preliminary system consists of the following components.

### 4.1 Physical PUF

The physical PUF generates device-dependent responses from applied challenges.

### 4.2 Challenge Interface

The challenge interface receives challenges from a legitimate verifier or an external requester.

### 4.3 Protection Mechanism

The protection mechanism controls what information is released to an external observer.

Its implementation must be positioned so that the protected information cannot simply be bypassed through an exposed raw-response path.

### 4.4 Authentication Module

The authentication module evaluates the received information and determines whether the device or user should be authenticated.

### 4.5 Verification Information

The verifier may maintain reference information, enrollment records, or other protocol-specific data.

The exact form of this information must be selected after the authentication protocol is designed.

## 5. Protected Assets

The research will investigate protection of the following assets.

### Asset A: PUF Response Information

The device-dependent response information that may be used to construct a predictive model.

### Asset B: Challenge-Response Relationship

The underlying relationship between challenges and responses that an attacker attempts to approximate.

### Asset C: Authentication Security

The ability of the system to reject unauthorized devices or attackers.

### Asset D: Device-Dependent Secret Information

Any secret or device-specific information derived from the PUF and used in authentication.

### Asset E: Verification Information

Reference information maintained by the verifier, where applicable.

The exact privacy unit and protected information for differential privacy will be selected separately. These assets must not automatically be treated as equivalent DP privacy units.

## 6. Attacker Model

### 6.1 Attacker Objective

The primary attacker objective is to construct a predictive model that estimates the responses of a target PUF for previously unseen challenges.

A successful attacker may use these predictions to impersonate a legitimate device or undermine a PUF-based authentication system.

### 6.2 Attacker Knowledge

We assume that the attacker may know:

1. The general PUF architecture.
2. The mathematical description of the protection mechanism.
3. The machine learning algorithms used in the research.
4. The general authentication protocol.
5. The publicly available implementation details.

The security of the proposed mechanism must not depend solely on keeping its algorithm secret.

### 6.3 Attacker Capabilities

The following capabilities will be investigated:

- Collecting challenge-response observations.
- Repeating challenge queries, subject to the interface policy.
- Choosing challenges where the interface permits it.
- Training models offline.
- Selecting and tuning ML architectures.
- Using adaptive attacks after learning the protection mechanism.
- Observing released responses and other externally accessible information.

Physical access and direct access to internal circuit signals will be treated as separate attack capabilities.

## 7. Attacker Capability Levels

To avoid mixing fundamentally different threat scenarios, the experiments will distinguish the following attacker levels.

### Level 1: Dataset-Based Attacker

The attacker obtains a released dataset of challenge-response observations.

The attacker trains models using the available dataset.

Research evaluation:

- Training-data size.
- Model architecture.
- Prediction accuracy.
- Generalization to unseen challenges.

### Level 2: Interface-Query Attacker

The attacker can submit challenges to the exposed PUF interface and collect the released outputs.

The attacker may adapt the selected challenges and model based on previous observations.

Research evaluation:

- Query budget.
- Number of observations.
- Repeated queries.
- Adaptive challenge selection.
- Modeling performance.

### Level 3: Physical-Observation Attacker

The attacker can physically observe accessible response signals or external data paths.

The research must determine whether the protection mechanism prevents the attacker from obtaining an unprotected raw response.

If the raw response is directly exposed before protection, this attack is not considered defeated by software-only perturbation.

Research evaluation:

- Observable physical interface.
- Protection boundary.
- Accessible signals.
- Bypass possibilities.
- Whether raw response access is prevented.

### Level 4: Invasive Hardware Attacker

The attacker can modify or probe internal circuit structures.

This may include invasive physical access, internal signal probing, or hardware tampering.

This level is an advanced threat scenario and may be excluded from the initial implementation scope.

The exclusion must be explicitly documented rather than silently assumed away.

## 8. Trust Boundaries

The following boundaries must be considered.

### Boundary 1: Physical PUF to Protection Mechanism

This boundary determines whether raw PUF responses can be accessed before protection.

### Boundary 2: Protection Mechanism to External Interface

This boundary determines what information is released to the attacker.

### Boundary 3: Device to Verifier

This boundary determines how authentication information is transmitted and verified.

### Boundary 4: Enrollment and Verification Storage

This boundary concerns the security of reference information and any stored device-dependent data.

The final architecture must clearly identify trusted and untrusted components.

## 9. Threat Scenarios

### Scenario 1: Conventional ML Modeling Attack

The attacker collects challenge-response observations and trains a predictive model.

Objective: Predict responses to unseen challenges.

### Scenario 2: Adaptive ML Modeling Attack

The attacker knows the protection mechanism and adjusts the model or challenge-selection strategy.

Objective: Find weaknesses in the protection mechanism.

### Scenario 3: Repeated Query Attack

The attacker submits multiple challenges and collects observations over time.

Objective: Accumulate sufficient information to reconstruct the PUF response behavior.

### Scenario 4: Raw Response Observation

The attacker observes a physical interface or accessible data bus before protection.

Objective: Obtain clean PUF responses independently of the protected software dataset.

### Scenario 5: Authentication Reliability Attack

Operating variations or protection-induced randomness cause legitimate authentication failures.

Objective: Exploit reliability weaknesses or cause denial of service.

## 10. Security Requirements

The proposed architecture should satisfy the following requirements.

### SR1: Interface Protection

The mechanism must protect the information actually observable by the attacker.

### SR2: Modeling Resistance

The mechanism should reduce the effectiveness of conventional and adaptive ML modeling attacks under the defined attacker capabilities.

### SR3: Authentication Correctness

Legitimate users or devices must be able to authenticate with an acceptable error rate.

### SR4: Privacy Correctness

If differential privacy is used, the mechanism must satisfy a formally established guarantee for the specified privacy unit and information-release process.

### SR5: Repeated Observation Accounting

Repeated releases or queries must be included in the privacy analysis wherever applicable.

### SR6: Implementation Feasibility

The mechanism should be suitable for software simulation and subsequent RTL/FPGA investigation.

### SR7: Reproducibility

All experiments must record their configurations, random seeds, datasets, attack models and results.

## 11. Differential Privacy Compatibility

Differential privacy will be considered only after the following are defined:

1. The private information.
2. The privacy unit.
3. The neighboring-input relation.
4. The randomized mechanism.
5. The information released to the attacker.
6. The sensitivity of the released function.
7. The privacy parameters.
8. The composition model.

A privacy guarantee for a separately released dataset does not automatically protect raw physical responses available through another interface.

Likewise, a response-perturbation mechanism does not automatically guarantee useful authentication.

These properties must be analyzed separately.

## 12. Assumptions

The initial research model uses the following provisional assumptions:

1. The PUF architecture is known to the attacker.
2. The protection algorithm is not assumed to be secret.
3. The attacker can obtain some externally observable information.
4. The attacker can train machine learning models offline.
5. The legitimate verifier has access to the information required by the selected authentication protocol.
6. Software simulation results will be distinguished from physical hardware measurements.

These assumptions must be reviewed before the final system architecture is approved.

## 13. Out-of-Scope Attacks for the Initial Study

The following attacks are not automatically included in the first implementation:

- Full invasive chip reverse engineering.
- Advanced focused-ion-beam modifications.
- Comprehensive power-analysis attacks.
- Electromagnetic side-channel attacks.
- Fault injection.
- Physical tampering of the silicon.

If any of these attacks are excluded, the final paper must state the corresponding limitations.

## 14. Evaluation Mapping

| Security property | Evaluation |
|---|---|
| Modeling resistance | Prediction accuracy, balanced accuracy, ROC-AUC, attack advantage |
| Adaptive resistance | CMA-ES and other selected adaptive attacks |
| Interface protection | Observable signal and raw-response access analysis |
| Authentication reliability | BER, FAR, FRR, EER |
| Privacy | Epsilon, delta, sensitivity and composition, if applicable |
| Hardware efficiency | Area, latency, power and FPGA resource utilization |

## 15. Open Design Decisions

The following decisions are not yet finalized.

1. Whether the mechanism protects a released CRP dataset or the live PUF interface.
2. Whether the verifier receives raw or protected responses.
3. Whether authentication is challenge-response based or uses a derived secret.
4. Whether the attacker has arbitrary challenge access.
5. Whether the attacker has a bounded query budget.
6. Whether device-level or CRP-level privacy is the appropriate DP definition.
7. Whether DFT scan-chain protection should be included in the final architecture.
8. Which hardware platform and implementation flow will be used.

These decisions will be resolved through mathematical analysis and literature comparison.

## 16. Current Status

| Component | Status |
|---|---|
| PUF response model | Preliminary |
| Protection interface | Conceptual |
| Authentication protocol | Pending |
| Protected asset definition | Preliminary |
| Attacker objectives | Defined provisionally |
| Attacker capability levels | Defined provisionally |
| Trust boundaries | Identified |
| DP privacy unit | Pending |
| Final system architecture | Pending |
| FPGA implementation | Planned |

---

**Research principle:** The proposed protection mechanism must be evaluated against the information an attacker can actually observe. Security claims must be restricted to the attacker capabilities explicitly covered by the design and experiments.
