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

from src.models.device_specific_linear import DeviceSpecificLinear
from src.models.shared_extractor_device_heads import (
    SharedExtractorDeviceHeads,
)


DATASET_PATH = "data/raw/multi_device_apuf_50_devices.npz"

OUTPUT_DIR = Path(
    "results/d1_d2_multiseed_comparison"
)

SEEDS = [42, 43, 44, 45, 46]

BATCH_SIZE = 1024
LEARNING_RATE = 0.001
MAX_EPOCHS = 200
PATIENCE = 15
WEIGHT_DECAY = 0.0001

DEVICE = torch.device("cpu")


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
def evaluate(model, loader):
    model.eval()

    all_labels = []
    all_probabilities = []
    total_loss = 0.0

    criterion = nn.BCEWithLogitsLoss()

    with torch.no_grad():
        for x, y, device_ids in loader:
            x = x.to(DEVICE)
            y = y.to(DEVICE)
            device_ids = device_ids.to(DEVICE)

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


def evaluate_per_device(model, test_data, num_devices):
    x, y, device_ids = test_data

    model.eval()

    with torch.no_grad():
        logits = model(x.to(DEVICE), device_ids.to(DEVICE))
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
                accuracy_score(device_labels, device_predictions)
            ),
            "balanced_accuracy": float(
                balanced_accuracy_score(
                    device_labels, device_predictions
                )
            ),
            "roc_auc": float(
                roc_auc_score(
                    device_labels, device_probabilities
                )
            ),
            "log_loss": float(
                log_loss(
                    device_labels,
                    device_probabilities,
                    labels=[0, 1],
                )
            ),
        })

    return results
def train_model(model, train_data, val_data, seed, model_name):
    set_seed(seed)

    train_generator = torch.Generator()
    train_generator.manual_seed(seed)

    train_loader = DataLoader(
        TensorDataset(*train_data),
        batch_size=BATCH_SIZE,
        shuffle=True,
        generator=train_generator,
    )

    val_loader = DataLoader(
        TensorDataset(*val_data),
        batch_size=BATCH_SIZE,
        shuffle=False,
    )

    model = model.to(DEVICE)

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
            x = x.to(DEVICE)
            y = y.to(DEVICE)
            device_ids = device_ids.to(DEVICE)

            optimizer.zero_grad()

            logits = model(x, device_ids)
            loss = criterion(logits, y)

            loss.backward()
            optimizer.step()

            total_train_loss += loss.item() * len(y)

        train_loss = total_train_loss / len(train_data[1])

        val_metrics = evaluate(model, val_loader)

        history.append({
            "epoch": epoch + 1,
            "train_loss": train_loss,
            "validation_loss": val_metrics["loss"],
        })

        print(
            f"{model_name} | Seed {seed} | "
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
            print(f"{model_name}: early stopping triggered.")
            break

    training_time = time.time() - start_time

    if best_state is None:
        raise RuntimeError(
            f"{model_name}: no valid model checkpoint."
        )

    model.load_state_dict(best_state)

    return model, best_val_loss, len(history), training_time
def run_experiment():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    train_data, val_data, test_data, num_devices = load_dataset()

    all_results = []

    for seed in SEEDS:
        print("\n" + "=" * 60)
        print(f"STARTING EXPERIMENT WITH SEED {seed}")
        print("=" * 60)

        seed_dir = OUTPUT_DIR / f"seed_{seed}"
        seed_dir.mkdir(parents=True, exist_ok=True)

        # ---------------- D1 ----------------
        set_seed(seed)

        d1_model = DeviceSpecificLinear(
            num_devices=num_devices,
            input_dim=65,
        )

        d1_model, d1_val_loss, d1_epochs, d1_time = train_model(
            d1_model,
            train_data,
            val_data,
            seed,
            "D1",
        )

        test_loader = DataLoader(
            TensorDataset(*test_data),
            batch_size=BATCH_SIZE,
            shuffle=False,
        )

        d1_metrics = evaluate(d1_model, test_loader)
        d1_per_device = evaluate_per_device(
            d1_model, test_data, num_devices
        )

        torch.save(
            d1_model.state_dict(),
            seed_dir / "d1_model.pt",
        )

        # ---------------- D2 ----------------
        set_seed(seed)

        d2_model = SharedExtractorDeviceHeads(
            input_dim=65,
            hidden_dim1=128,
            hidden_dim2=64,
            num_devices=num_devices,
        )

        d2_model, d2_val_loss, d2_epochs, d2_time = train_model(
            d2_model,
            train_data,
            val_data,
            seed,
            "D2",
        )

        d2_metrics = evaluate(d2_model, test_loader)
        d2_per_device = evaluate_per_device(
            d2_model, test_data, num_devices
        )

        torch.save(
            d2_model.state_dict(),
            seed_dir / "d2_model.pt",
        )

        result = {
            "seed": seed,
            "D1": {
                "best_validation_loss": d1_val_loss,
                "epochs_trained": d1_epochs,
                "training_time_seconds": d1_time,
                "pooled_test_metrics": d1_metrics,
                "per_device_metrics": d1_per_device,
            },
            "D2": {
                "best_validation_loss": d2_val_loss,
                "epochs_trained": d2_epochs,
                "training_time_seconds": d2_time,
                "pooled_test_metrics": d2_metrics,
                "per_device_metrics": d2_per_device,
            },
        }

        all_results.append(result)

        with open(seed_dir / "results.json", "w") as file:
            json.dump(result, file, indent=4)

        print("\nD1 TEST RESULTS")
        print(json.dumps(d1_metrics, indent=4))

        print("\nD2 TEST RESULTS")
        print(json.dumps(d2_metrics, indent=4))

        print(f"\nCompleted seed {seed}")

    with open(OUTPUT_DIR / "all_seed_results.json", "w") as file:
        json.dump(all_results, file, indent=4)

    print("\nAll seed experiments completed.")
    print("Results saved to:", OUTPUT_DIR)


if __name__ == "__main__":
    run_experiment()
