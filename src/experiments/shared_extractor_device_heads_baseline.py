import csv
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    log_loss,
    roc_auc_score,
)

from torch.utils.data import DataLoader, TensorDataset

from src.models.shared_extractor_device_heads import (
    SharedExtractorDeviceHeads,
)


DATASET_PATH = "data/raw/multi_device_apuf_50_devices.npz"

OUTPUT_DIR = Path(
    "results/shared_extractor_device_heads_baseline"
)

SEED = 42
BATCH_SIZE = 1024
LEARNING_RATE = 0.001
MAX_EPOCHS = 200
PATIENCE = 15
WEIGHT_DECAY = 0.0001


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def load_dataset():
    data = np.load(DATASET_PATH)

    features = data["features"].astype(np.float32)
    responses = data["responses"].astype(np.float32)

    train_idx = data["train_indices"]
    val_idx = data["validation_indices"]
    test_idx = data["test_indices"]

    num_devices = responses.shape[0]

    def build_split(indices):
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

    train = build_split(train_idx)
    validation = build_split(val_idx)
    test = build_split(test_idx)

    data.close()

    return train, validation, test, num_devices


def evaluate(model, loader, device):
    model.eval()

    all_labels = []
    all_probabilities = []
    total_loss = 0.0

    criterion = nn.BCEWithLogitsLoss()

    with torch.no_grad():
        for x, y, device_ids in loader:

            x = x.to(device)
            y = y.to(device)
            device_ids = device_ids.to(device)

            logits = model(x, device_ids)

            loss = criterion(logits, y)

            probabilities = torch.sigmoid(logits)

            total_loss += loss.item() * len(y)

            all_labels.extend(y.cpu().numpy())
            all_probabilities.extend(
                probabilities.cpu().numpy()
            )

    labels = np.asarray(all_labels)
    probabilities = np.asarray(all_probabilities)

    predictions = (probabilities >= 0.5).astype(int)

    return {
        "loss": float(total_loss / len(labels)),
        "accuracy": float(
            accuracy_score(labels, predictions)
        ),
        "balanced_accuracy": float(
            balanced_accuracy_score(labels, predictions)
        ),
        "roc_auc": float(
            roc_auc_score(labels, probabilities)
        ),
        "log_loss": float(
            log_loss(labels, probabilities, labels=[0, 1])
        ),
    }


def evaluate_per_device(model, test_data, num_devices, device):

    x, y, device_ids = test_data

    model.eval()

    with torch.no_grad():
        logits = model(
            x.to(device),
            device_ids.to(device)
        )

        probabilities = torch.sigmoid(logits).cpu().numpy()

    labels = y.numpy()
    ids = device_ids.numpy()

    predictions = (probabilities >= 0.5).astype(int)

    results = []

    for device_id in range(num_devices):

        mask = ids == device_id

        device_labels = labels[mask]
        device_probabilities = probabilities[mask]
        device_predictions = predictions[mask]

        results.append({
            "device_id": device_id,

            "accuracy": float(
                accuracy_score(
                    device_labels,
                    device_predictions
                )
            ),

            "balanced_accuracy": float(
                balanced_accuracy_score(
                    device_labels,
                    device_predictions
                )
            ),

            "roc_auc": float(
                roc_auc_score(
                    device_labels,
                    device_probabilities
                )
            ),

            "log_loss": float(
                log_loss(
                    device_labels,
                    device_probabilities,
                    labels=[0, 1]
                )
            ),
        })

    return results


def run_experiment():

    set_seed(SEED)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    device = torch.device("cpu")

    print("D2: Shared extractor + device-specific heads")
    print("Execution device:", device)

    train_data, val_data, test_data, num_devices = (
        load_dataset()
    )

    train_loader = DataLoader(
        TensorDataset(*train_data),
        batch_size=BATCH_SIZE,
        shuffle=True,
    )

    val_loader = DataLoader(
        TensorDataset(*val_data),
        batch_size=BATCH_SIZE,
        shuffle=False,
    )

    model = SharedExtractorDeviceHeads(
        input_dim=65,
        hidden_dim1=128,
        hidden_dim2=64,
        num_devices=num_devices,
    ).to(device)

    print(
        "Total parameters:",
        sum(p.numel() for p in model.parameters())
    )

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY,
    )

    criterion = nn.BCEWithLogitsLoss()

    best_val_loss = float("inf")
    best_state = None

    epochs_without_improvement = 0
    history = []

    start_time = time.time()

    for epoch in range(MAX_EPOCHS):

        model.train()

        total_train_loss = 0.0

        for x, y, device_ids in train_loader:

            x = x.to(device)
            y = y.to(device)
            device_ids = device_ids.to(device)

            optimizer.zero_grad()

            logits = model(x, device_ids)

            loss = criterion(logits, y)

            loss.backward()

            optimizer.step()

            total_train_loss += loss.item() * len(y)

        train_loss = (
            total_train_loss / len(train_data[1])
        )

        val_metrics = evaluate(
            model,
            val_loader,
            device
        )

        history.append({
            "epoch": epoch + 1,
            "train_loss": train_loss,
            "validation_loss": val_metrics["loss"],
        })

        print(
            f"Epoch {epoch + 1:03d} | "
            f"Train loss: {train_loss:.6f} | "
            f"Validation loss: {val_metrics['loss']:.6f}"
        )

        if val_metrics["loss"] < best_val_loss:

            best_val_loss = val_metrics["loss"]

            best_state = {
                key: value.detach().cpu().clone()
                for key, value in model.state_dict().items()
            }

            epochs_without_improvement = 0

        else:

            epochs_without_improvement += 1

        if epochs_without_improvement >= PATIENCE:

            print("Early stopping triggered.")
            break

    training_time = time.time() - start_time

    if best_state is None:
        raise RuntimeError(
            "Training did not produce a valid model."
        )

    model.load_state_dict(best_state)

    test_loader = DataLoader(
        TensorDataset(*test_data),
        batch_size=BATCH_SIZE,
        shuffle=False,
    )

    pooled_metrics = evaluate(
        model,
        test_loader,
        device
    )

    per_device_results = evaluate_per_device(
        model,
        test_data,
        num_devices,
        device
    )

    print("\nPOOLED TEST RESULTS")

    print(
        json.dumps(
            pooled_metrics,
            indent=4
        )
    )

    csv_path = OUTPUT_DIR / "per_device_metrics.csv"

    with open(csv_path, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(per_device_results[0].keys())
        )

        writer.writeheader()
        writer.writerows(per_device_results)

    summary = {
        "experiment": (
            "Shared nonlinear extractor with "
            "device-specific linear heads"
        ),

        "architecture": {
            "input_dim": 65,
            "hidden_dim1": 128,
            "hidden_dim2": 64,
            "num_devices": num_devices,
            "head_type": "independent_linear",
        },

        "num_parameters": sum(
            p.numel() for p in model.parameters()
        ),

        "seed": SEED,
        "batch_size": BATCH_SIZE,
        "learning_rate": LEARNING_RATE,
        "max_epochs": MAX_EPOCHS,
        "patience": PATIENCE,
        "weight_decay": WEIGHT_DECAY,

        "best_validation_loss": best_val_loss,
        "epochs_trained": len(history),
        "training_time_seconds": training_time,

        "pooled_test_metrics": pooled_metrics,
        "per_device_metrics": per_device_results,
        "training_history": history,
    }

    with open(
        OUTPUT_DIR / "experiment_summary.json",
        "w"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4
        )

    torch.save(
        model.state_dict(),
        OUTPUT_DIR / "shared_extractor_device_heads.pt"
    )

    print("\nTraining time:", round(training_time, 3), "seconds")

    print("\nSaved D2 results to:", OUTPUT_DIR)


if __name__ == "__main__":
    run_experiment()
