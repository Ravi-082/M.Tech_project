
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    log_loss,
    roc_auc_score,
)


DATASET_PATH = "data/raw/multi_device_apuf_50_devices.npz"
OUTPUT_DIR = Path("results/per_device_logistic_baseline")

C_VALUES = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]


def load_dataset(path):
    data = np.load(path)

    return (
        data["features"].astype(np.float64),
        data["responses"].astype(np.int8),
        data["train_indices"],
        data["validation_indices"],
        data["test_indices"],
    )


def train_and_select_c(X_train, y_train, X_val, y_val):
    best_model = None
    best_c = None
    best_val_loss = float("inf")

    for c_value in C_VALUES:
        model = LogisticRegression(
            C=c_value,
            max_iter=5000,
            random_state=42,
            solver="lbfgs",
        )

        model.fit(X_train, y_train)

        val_probabilities = model.predict_proba(X_val)[:, 1]
        val_loss = log_loss(
            y_val,
            val_probabilities,
            labels=[0, 1],
        )

        print(f"    C={c_value:<8} Validation log loss={val_loss:.6f}")

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_model = model
            best_c = c_value

    return best_model, best_c, best_val_loss


def evaluate_model(model, X_test, y_test):
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= 0.5).astype(np.int8)

    return {
        "test_accuracy": float(
            accuracy_score(y_test, predictions)
        ),
        "test_balanced_accuracy": float(
            balanced_accuracy_score(y_test, predictions)
        ),
        "test_roc_auc": float(
            roc_auc_score(y_test, probabilities)
        ),
        "test_log_loss": float(
            log_loss(y_test, probabilities, labels=[0, 1])
        ),
    }


def summarize(results, metric):
    values = np.array([row[metric] for row in results])

    return {
        "mean": float(np.mean(values)),
        "std": float(np.std(values, ddof=1)),
        "median": float(np.median(values)),
        "min": float(np.min(values)),
        "max": float(np.max(values)),
    }


def run_experiment():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    features, responses, train_idx, val_idx, test_idx = (
        load_dataset(DATASET_PATH)
    )

    num_devices = responses.shape[0]
    results = []

    print("Per-device Logistic Regression baseline")
    print("Number of devices:", num_devices)
    print("Training samples per device:", len(train_idx))
    print("Validation samples per device:", len(val_idx))
    print("Test samples per device:", len(test_idx))

    for device_id in range(num_devices):
        print(f"\nDevice {device_id + 1}/{num_devices}")

        y = responses[device_id]

        X_train = features[train_idx]
        y_train = y[train_idx]

        X_val = features[val_idx]
        y_val = y[val_idx]

        X_test = features[test_idx]
        y_test = y[test_idx]

        if len(np.unique(y_train)) != 2:
            raise ValueError(
                f"Device {device_id} training labels lack a class."
            )

        model, best_c, best_val_loss = train_and_select_c(
            X_train,
            y_train,
            X_val,
            y_val,
        )

        metrics = evaluate_model(model, X_test, y_test)

        row = {
            "device_id": device_id,
            "selected_C": best_c,
            "validation_log_loss": float(best_val_loss),
            **metrics,
        }

        results.append(row)

        print(
            f"  Selected C={best_c} | "
            f"Test accuracy={metrics['test_accuracy']:.4f} | "
            f"Balanced accuracy={metrics['test_balanced_accuracy']:.4f} | "
            f"ROC-AUC={metrics['test_roc_auc']:.4f}"
        )

    csv_path = OUTPUT_DIR / "per_device_metrics.csv"

    with open(csv_path, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys()),
        )
        writer.writeheader()
        writer.writerows(results)

    summary = {
        "experiment": "Independent per-device Logistic Regression",
        "num_devices": num_devices,
        "samples_per_device": {
            "training": len(train_idx),
            "validation": len(val_idx),
            "testing": len(test_idx),
        },
        "C_values_tested": C_VALUES,
        "selection_criterion": "Validation log loss",
        "test_metrics": {
            metric: summarize(results, metric)
            for metric in [
                "test_accuracy",
                "test_balanced_accuracy",
                "test_roc_auc",
                "test_log_loss",
            ]
        },
        "device_results": results,
    }

    json_path = OUTPUT_DIR / "experiment_summary.json"

    with open(json_path, "w") as file:
        json.dump(summary, file, indent=4)

    print("\nFINAL AGGREGATE RESULTS")
    print(json.dumps(summary["test_metrics"], indent=4))
    print("\nSaved:", csv_path)
    print("Saved:", json_path)


if __name__ == "__main__":
    run_experiment()
