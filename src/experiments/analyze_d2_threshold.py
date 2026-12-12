import json
from pathlib import Path

import numpy as np
import torch

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
    log_loss,
    confusion_matrix,
    roc_curve,
)

from src.models.shared_extractor_device_heads import (
    SharedExtractorDeviceHeads,
)


DATASET_PATH = "data/raw/multi_device_apuf_50_devices.npz"

MODEL_PATH = (
    "results/shared_extractor_device_heads_baseline/"
    "shared_extractor_device_heads.pt"
)

OUTPUT_PATH = Path(
    "results/shared_extractor_device_heads_baseline/"
    "threshold_analysis.json"
)


def load_data():
    data = np.load(DATASET_PATH)

    features = data["features"].astype(np.float32)
    responses = data["responses"].astype(np.float32)

    num_devices = responses.shape[0]

    def prepare(indices):
        x = np.tile(features[indices], (num_devices, 1))

        y = responses[:, indices].reshape(-1)

        device_ids = np.repeat(
            np.arange(num_devices),
            len(indices)
        )

        return (
            torch.tensor(x, dtype=torch.float32),
            torch.tensor(y, dtype=torch.float32),
            torch.tensor(device_ids, dtype=torch.long),
        )

    validation = prepare(data["validation_indices"])
    test = prepare(data["test_indices"])

    data.close()

    return validation, test, num_devices


def get_probabilities(model, dataset):
    x, y, device_ids = dataset

    model.eval()

    with torch.no_grad():
        logits = model(x, device_ids)
        probabilities = torch.sigmoid(logits).numpy()

    return y.numpy(), probabilities


def evaluate_threshold(labels, probabilities, threshold):
    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        labels,
        predictions,
        labels=[0, 1]
    ).ravel()

    return {
        "threshold": float(threshold),

        "accuracy": float(
            accuracy_score(labels, predictions)
        ),

        "balanced_accuracy": float(
            balanced_accuracy_score(labels, predictions)
        ),

        "sensitivity": float(
            tp / (tp + fn)
        ),

        "specificity": float(
            tn / (tn + fp)
        ),

        "roc_auc": float(
            roc_auc_score(labels, probabilities)
        ),

        "log_loss": float(
            log_loss(
                labels,
                probabilities,
                labels=[0, 1]
            )
        ),
    }


def run_analysis():

    device = torch.device("cpu")

    validation, test, num_devices = load_data()

    model = SharedExtractorDeviceHeads(
        input_dim=65,
        hidden_dim1=128,
        hidden_dim2=64,
        num_devices=num_devices,
    ).to(device)

    model.load_state_dict(
        torch.load(
            MODEL_PATH,
            map_location=device,
            weights_only=True
        )
    )

    val_labels, val_probabilities = get_probabilities(
        model,
        validation
    )

    test_labels, test_probabilities = get_probabilities(
        model,
        test
    )

    # Select threshold using validation data only.
    fpr, tpr, thresholds = roc_curve(
        val_labels,
        val_probabilities
    )

    balanced_accuracies = (
        tpr + (1.0 - fpr)
    ) / 2.0

    best_index = int(
        np.argmax(balanced_accuracies)
    )

    best_threshold = float(
        thresholds[best_index]
    )

    # Evaluate both thresholds on untouched test data.
    default_results = evaluate_threshold(
        test_labels,
        test_probabilities,
        0.5
    )

    optimized_results = evaluate_threshold(
        test_labels,
        test_probabilities,
        best_threshold
    )

    results = {
        "experiment": "D2 decision threshold sensitivity",

        "threshold_selection": (
            "Maximum validation balanced accuracy"
        ),

        "validation_best_threshold": best_threshold,

        "validation_best_balanced_accuracy": float(
            balanced_accuracies[best_index]
        ),

        "test_default_threshold": default_results,

        "test_validation_optimized_threshold": (
            optimized_results
        ),
    }

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_PATH, "w") as file:
        json.dump(results, file, indent=4)

    print("\nDEFAULT TEST THRESHOLD (0.5)")
    print(json.dumps(default_results, indent=4))

    print("\nVALIDATION-OPTIMIZED THRESHOLD")
    print("Selected threshold:", best_threshold)
    print(json.dumps(optimized_results, indent=4))

    print("\nSaved results to:", OUTPUT_PATH)


if __name__ == "__main__":
    run_analysis()
