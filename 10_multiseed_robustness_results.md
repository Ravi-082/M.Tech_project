
# 10 - Multi-Seed Robustness Experiment Results

## 1. Objective

Evaluate the stability of Logistic Regression modeling
attacks across independently seeded simulated APUF instances
and different CRP dataset sizes.

## 2. Experimental configuration

| Parameter | Value |
|---|---|
| Architecture | 64-stage simulated APUF |
| PUF seeds | 42, 43, 44, 45, 46 |
| CRP sizes | 5,000; 10,000; 25,000; 50,000; 100,000 |
| Attack | Logistic Regression |
| Solver | LBFGS |
| Maximum iterations | 2,000 |
| Training split | 70% |
| Validation split | 15% |
| Test split | 15% |
| Challenge seed | 123 |
| Split seed | 42 |
| Total experiments | 25 |

Each PUF seed generates an independent random delay-weight
vector in the mathematical simulator.

## 3. Aggregate test accuracy

| CRPs | Mean accuracy | Standard deviation |
|---:|---:|---:|
| 5,000 | 98.93% | 0.28% |
| 10,000 | 99.29% | 0.23% |
| 25,000 | 99.56% | 0.06% |
| 50,000 | 99.70% | 0.07% |
| 100,000 | 99.85% | 0.06% |

Standard deviations are calculated across the five PUF seeds.

## 4. Observations

1. Test accuracy increases with CRP dataset size.
2. Logistic Regression achieves high prediction accuracy
   across all five simulated PUF instances.
3. The standard deviation across the five instances is
   relatively small.
4. The results indicate that the implemented APUF model
   is highly learnable from challenge-response observations.

## 5. Interpretation

The simulator generates responses using a linear delay
model and parity feature representation.

Logistic Regression is therefore well matched to the
mathematical structure of the simulated response function.

The high accuracy demonstrates the effectiveness of this
baseline modeling attack under the implemented simulation
assumptions.

## 6. Limitations

1. The experiments use mathematical simulations rather
   than physical PUF devices.
2. Only five independently seeded PUF weight vectors
   were evaluated.
3. The challenge-generation seed was fixed across runs.
4. The data-split seed was fixed across runs.
5. The experiments do not establish resistance against
   other PUF architectures or stronger attack models.
6. No differential privacy mechanism has been evaluated
   in this experiment.

## 7. Reproducibility

Implementation:

`src/experiments/multiseed_experiment.py`

Attack:

`src/attacks/logistic_regression_attack.py`

PUF simulator:

`src/puf/apuf.py`

Results:

`results/metrics/multiseed_results.csv`

`results/metrics/multiseed_results.json`

## 8. Research conclusion

The initial multi-seed experiments establish a strong
clean-data Logistic Regression baseline for the implemented
simulated 64-stage APUF.

Further experiments should examine additional challenge
seeds, larger numbers of independent PUF instances,
additional modeling attacks, and the proposed protection
mechanism.

Status: 25 initial multi-seed experiments completed.
