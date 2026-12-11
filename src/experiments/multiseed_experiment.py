
import csv
import json
import time
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
)

from src.puf.apuf import ArbiterPUF
from src.attacks.logistic_regression_attack import (
    LogisticRegressionAttack,
)


# Experiment configuration
PUF_SEEDS = [42, 43, 44, 45, 46]

CRP_SIZES = [
    5000,
    10000,
    25000,
    50000,
    100000,
]

N_STAGES = 64
CHALLENGE_SEED = 123
SPLIT_SEED = 42

CSV_PATH = Path("results/metrics/multiseed_results.csv")
JSON_PATH = Path("results/metrics/multiseed_results.json")


def run_single_experiment(puf_seed, n_samples):

    start_time = time.time()

    # Generate an independent PUF instance.
    puf = ArbiterPUF(
        n_stages=N_STAGES,
        seed=puf_seed,
    )

    challenges, features, responses = puf.generate_crps(
        n_samples=n_samples,
        challenge_seed=CHALLENGE_SEED,
    )

    X = features.astype(np.float64)
    y = responses.astype(np.int8)

    # Split: 70% training, 15% validation, 15% testing.
    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=SPLIT_SEED,
        stratify=y,
    )

    X_validation, X_test, y_validation, y_test = (
        train_test_split(
            X_temp,
            y_temp,
            test_size=0.50,
            random_state=SPLIT_SEED,
            stratify=y_temp,
        )
    )

    # Train the attacker using training data only.
    attack = LogisticRegressionAttack()
    attack.train(X_train, y_train)

    # Evaluate validation and test separately.
    validation_predictions = attack.model.predict(X_validation)
    test_predictions = attack.model.predict(X_test)
    test_probabilities = attack.model.predict_proba(X_test)[:, 1]

    elapsed = time.time() - start_time

    result = {
        "puf_seed": puf_seed,
        "challenge_seed": CHALLENGE_SEED,
        "n_stages": N_STAGES,
        "n_samples": n_samples,
        "training_samples": len(y_train),
        "validation_samples": len(y_validation),
        "test_samples": len(y_test),
        "validation_accuracy": accuracy_score(
            y_validation, validation_predictions
        ),
        "test_accuracy": accuracy_score(
            y_test, test_predictions
        ),
        "test_balanced_accuracy": balanced_accuracy_score(
            y_test, test_predictions
        ),
        "test_roc_auc": roc_auc_score(
            y_test, test_probabilities
        ),
        "runtime_seconds": elapsed,
    }

    return result


def main():

    results = []

    total = len(PUF_SEEDS) * len(CRP_SIZES)
    experiment_number = 0

    for puf_seed in PUF_SEEDS:

        for n_samples in CRP_SIZES:

            experiment_number += 1

            print(
                f"\nExperiment {experiment_number}/{total}"
                f" | PUF seed={puf_seed}"
                f" | CRPs={n_samples}"
            )

            result = run_single_experiment(
                puf_seed=puf_seed,
                n_samples=n_samples,
            )

            results.append(result)

            print(
                f"Test accuracy: "
                f"{result['test_accuracy']:.4f}"
            )
            print(
                f"Balanced accuracy: "
                f"{result['test_balanced_accuracy']:.4f}"
            )
            print(
                f"ROC-AUC: {result['test_roc_auc']:.4f}"
            )
            print(
                f"Runtime: "
                f"{result['runtime_seconds']:.2f} seconds"
            )

    # Save results.
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

    with CSV_PATH.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys()),
        )
        writer.writeheader()
        writer.writerows(results)

    with JSON_PATH.open("w") as file:
        json.dump(results, file, indent=4)

    print("\nAll experiments completed.")
    print("Total experiments:", len(results))
    print("CSV:", CSV_PATH)
    print("JSON:", JSON_PATH)

    # Summary by CRP size.
    print("\nSUMMARY BY CRP SIZE")

    for size in CRP_SIZES:

        accuracies = [
            r["test_accuracy"]
            for r in results
            if r["n_samples"] == size
        ]

        print(
            f"{size:>7} CRPs | "
            f"Mean accuracy: {np.mean(accuracies):.4f} | "
            f"Std: {np.std(accuracies, ddof=1):.4f}"
        )


if __name__ == "__main__":
    main()
