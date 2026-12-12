import json
import time
from pathlib import Path

import numpy as np
import sklearn
import xgboost

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
)
from xgboost import XGBClassifier


def evaluate_model(model, X, y):
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]

    return {
        "accuracy": float(accuracy_score(y, predictions)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y, predictions)
        ),
        "roc_auc": float(roc_auc_score(y, probabilities)),
    }


def main():

    # 1. Load the existing simulated APUF dataset
    data_path = Path("data/raw/apuf_n64_10000_seed42.npz")
    data = np.load(data_path)

    X = data["features"]
    y = data["responses"]

    print("Dataset:", data_path)
    print("Features:", X.shape)
    print("Responses:", y.shape)

    # 2. Reproduce the existing stratified 70:15:15 split.
    # The test partition is deliberately not used in this experiment.
    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    X_val, _, y_val, _ = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        random_state=42,
        stratify=y_temp,
    )

    print("\nTraining samples:", len(X_train))
    print("Validation samples:", len(X_val))
    print("Test partition reserved and not evaluated.")

    # 3. Define 12 configurations
    configurations = []

    for n_estimators in [200, 500]:
        for max_depth in [2, 3, 5]:
            for learning_rate in [0.03, 0.10]:
                configurations.append({
                    "n_estimators": n_estimators,
                    "max_depth": max_depth,
                    "learning_rate": learning_rate,
                    "subsample": 0.8,
                    "colsample_bytree": 0.8,
                })

    # 4. Record experiment information
    results = {
        "dataset": str(data_path),
        "dataset_samples": int(len(X)),
        "feature_count": int(X.shape[1]),
        "training_samples": int(len(X_train)),
        "validation_samples": int(len(X_val)),
        "split_random_state": 42,
        "test_set_used_for_tuning": False,
        "selection_metric": "validation_roc_auc",
        "software_versions": {
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
        },
        "configurations_tested": [],
    }

    # 5. Train and evaluate each configuration
    for index, config in enumerate(configurations, start=1):

        print(f"\nExperiment {index}/{len(configurations)}")
        print("Configuration:", config)

        model = XGBClassifier(
            **config,
            objective="binary:logistic",
            eval_metric="logloss",
            tree_method="hist",
            device="cpu",
            n_jobs=8,
            random_state=42,
        )

        start_time = time.time()
        model.fit(X_train, y_train)
        training_time = time.time() - start_time

        validation_metrics = evaluate_model(
            model, X_val, y_val
        )

        result = {
            "configuration": config,
            "training_time_seconds": float(training_time),
            "validation": validation_metrics,
        }

        results["configurations_tested"].append(result)

        print("Validation metrics:", validation_metrics)
        print("Training time:", round(training_time, 3), "seconds")

    # 6. Rank configurations using validation ROC-AUC
    results["configurations_tested"].sort(
        key=lambda item: item["validation"]["roc_auc"],
        reverse=True,
    )

    results["best_configuration"] = (
        results["configurations_tested"][0]
    )

    # 7. Save results
    output_path = Path("results/metrics/xgboost_tuning.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as file:
        json.dump(results, file, indent=4)

    print("\n====================================")
    print("XGBOOST TUNING COMPLETED")
    print("====================================")
    print("Best configuration:")
    print(results["best_configuration"])
    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    main()
