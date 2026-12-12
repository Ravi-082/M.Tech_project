
import json
import time
from pathlib import Path

import numpy as np
import sklearn
import xgboost

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
)

from src.attacks.mlp_attack import MLPAttack
from src.attacks.xgboost_attack import XGBoostAttack


def evaluate_model(model, X_data, y_data):
    """Evaluate a fitted binary classification model."""

    predictions = model.predict(X_data)
    probabilities = model.predict_proba(X_data)[:, 1]

    return {
        "accuracy": float(accuracy_score(y_data, predictions)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y_data, predictions)
        ),
        "roc_auc": float(roc_auc_score(y_data, probabilities)),
    }


def main():

    # 1. Load the existing APUF dataset
    data_path = Path("data/raw/apuf_n64_10000_seed42.npz")
    data = np.load(data_path)

    X = data["features"]
    y = data["responses"]

    print("Dataset loaded successfully.")
    print("Features:", X.shape)
    print("Responses:", y.shape)

    # 2. Create identical train/validation/test splits
    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        random_state=42,
        stratify=y_temp,
    )

    print("\nDataset split:")
    print("Training:", X_train.shape)
    print("Validation:", X_val.shape)
    print("Testing:", X_test.shape)

    # 3. Define the three attackers
    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            solver="lbfgs",
            random_state=42,
        ),
        "MLP": MLPAttack(
            hidden_layer_sizes=(128, 64),
            max_iter=500,
            random_state=42,
        ),
        "XGBoost": XGBoostAttack(
            n_estimators=300,
            max_depth=5,
            learning_rate=0.05,
            random_state=42,
        ),
    }

    # 4. Record experiment configuration
    results = {
        "dataset": str(data_path),
        "dataset_samples": int(len(X)),
        "feature_count": int(X.shape[1]),
        "split": {
            "training": len(X_train),
            "validation": len(X_val),
            "testing": len(X_test),
            "random_state": 42,
        },
        "software_versions": {
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
        },
        "models": {},
    }

    # 5. Train and evaluate each attacker
    for name, model in models.items():

        print(f"\nTraining {name}...")

        start_time = time.time()

        if name in ("MLP", "XGBoost"):
            model.train(X_train, y_train)
            fitted_model = model.model
        else:
            model.fit(X_train, y_train)
            fitted_model = model

        training_time = time.time() - start_time

        validation_results = evaluate_model(
            fitted_model, X_val, y_val
        )

        test_results = evaluate_model(
            fitted_model, X_test, y_test
        )

        results["models"][name] = {
            "training_time_seconds": float(training_time),
            "validation": validation_results,
            "test": test_results,
        }

        if name == "MLP":
            results["models"][name]["iterations"] = int(
                model.get_iterations()
            )

        print("Validation:", validation_results)
        print("Test:", test_results)
        print("Training time:", round(training_time, 3), "seconds")

    # 6. Save results
    output_path = Path(
        "results/metrics/three_attack_comparison.json"
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as file:
        json.dump(results, file, indent=4)

    print("\n====================================")
    print("THREE ATTACK COMPARISON COMPLETED")
    print("====================================")
    print("Results saved to:", output_path)


# Execute only when this file is run directly.
if __name__ == "__main__":
    main()
