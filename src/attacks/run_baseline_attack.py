
import json
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

from src.attacks.logistic_regression_attack import (
    LogisticRegressionAttack,
)


DATASET_PATH = "data/raw/apuf_n64_10000_seed42.npz"
RESULT_PATH = "results/metrics/apuf_lr_baseline.json"


def main():

    data = np.load(DATASET_PATH)

    X = data["features"].astype(np.float64)
    y = data["responses"].astype(np.int8)

    # 70% training, 15% validation, 15% testing.
    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    X_validation, X_test, y_validation, y_test = (
        train_test_split(
            X_temp,
            y_temp,
            test_size=0.50,
            random_state=42,
            stratify=y_temp,
        )
    )

    print("Dataset split:")
    print("Training:", X_train.shape)
    print("Validation:", X_validation.shape)
    print("Testing:", X_test.shape)

    attack = LogisticRegressionAttack()
    attack.train(X_train, y_train)

    # Validation set is kept separate from final test evaluation.
    validation_results = attack.evaluate(
        X_validation,
        y_validation,
    )

    test_results = attack.evaluate(X_test, y_test)

    results = {
        "attack": "Logistic Regression",
        "dataset": DATASET_PATH,
        "split": {
            "training_samples": len(y_train),
            "validation_samples": len(y_validation),
            "test_samples": len(y_test),
        },
        "validation": validation_results,
        "test": test_results,
        "note": (
            "Simulated APUF baseline. "
            "Validation and test sets were not used for fitting."
        ),
    }

    output = Path(RESULT_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w") as file:
        json.dump(results, file, indent=4)

    print("\nValidation results:")
    print(json.dumps(validation_results, indent=4))

    print("\nFinal test results:")
    print(json.dumps(test_results, indent=4))

    print("\nResults saved to:", RESULT_PATH)


if __name__ == "__main__":
    main()
