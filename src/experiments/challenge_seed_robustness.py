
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


PUF_SEEDS = [42, 43, 44, 45, 46]
CHALLENGE_SEEDS = [123, 456, 789]

CRP_SIZES = [5000, 10000, 25000, 50000, 100000]

N_STAGES = 64
SPLIT_SEED = 42

CSV_PATH = Path(
    "results/metrics/challenge_seed_robustness.csv"
)
JSON_PATH = Path(
    "results/metrics/challenge_seed_robustness.json"
)


def run_single_experiment(puf_seed, challenge_seed, n_samples):

    start_time = time.time()

    puf = ArbiterPUF(
        n_stages=N_STAGES,
        seed=puf_seed,
    )

    challenges, features, responses = puf.generate_crps(
        n_samples=n_samples,
        challenge_seed=challenge_seed,
    )

    X = features.astype(np.float64)
    y = responses.astype(np.int8)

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

    attack = LogisticRegressionAttack()
    attack.train(X_train, y_train)

    validation_predictions = attack.model.predict(X_validation)
    test_predictions = attack.model.predict(X_test)
    test_probabilities = attack.model.predict_proba(X_test)[:, 1]

    return {
        "puf_seed": puf_seed,
        "challenge_seed": challenge_seed,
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
        "runtime_seconds": time.time() - start_time,
    }


def main():

    results = []

    total = (
        len(PUF_SEEDS)
        * len(CHALLENGE_SEEDS)
        * len(CRP_SIZES)
    )

    experiment_number = 0

    for puf_seed in PUF_SEEDS:
        for challenge_seed in CHALLENGE_SEEDS:
            for n_samples in CRP_SIZES:

                experiment_number += 1

                print(
                    f"\nExperiment {experiment_number}/{total}"
                    f" | PUF seed={puf_seed}"
                    f" | Challenge seed={challenge_seed}"
                    f" | CRPs={n_samples}"
                )

                result = run_single_experiment(
                    puf_seed,
                    challenge_seed,
                    n_samples,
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

    print("\nSUMMARY BY CRP SIZE")

    for size in CRP_SIZES:

        accuracies = [
            result["test_accuracy"]
            for result in results
            if result["n_samples"] == size
        ]

        print(
            f"{size:>7} CRPs | "
            f"Mean accuracy: {np.mean(accuracies):.4f} | "
            f"Std: {np.std(accuracies, ddof=1):.4f} | "
            f"Runs: {len(accuracies)}"
        )


if __name__ == "__main__":
    main()
