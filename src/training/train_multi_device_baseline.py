
import json
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
)
from torch.utils.data import DataLoader, TensorDataset

from src.models.device_conditioned_mlp import (
    SharedMLP,
    DeviceConditionedMLP,
)


def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def prepare_data(dataset_path):
    data = np.load(dataset_path)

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
            np.arange(num_devices), len(indices)
        )

        return (
            torch.tensor(x, dtype=torch.float32),
            torch.tensor(y, dtype=torch.float32),
            torch.tensor(device_ids, dtype=torch.long),
        )

    train = build_split(train_idx)
    val = build_split(val_idx)
    test = build_split(test_idx)

    data.close()
    return train, val, test, num_devices


def evaluate(model, loader, device, conditioned):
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

            if conditioned:
                logits = model(x, device_ids)
            else:
                logits = model(x)

            loss = criterion(logits, y)
            total_loss += loss.item() * len(y)

            probabilities = torch.sigmoid(logits)

            all_labels.extend(y.cpu().numpy())
            all_probabilities.extend(probabilities.cpu().numpy())

    labels = np.asarray(all_labels)
    probabilities = np.asarray(all_probabilities)
    predictions = (probabilities >= 0.5).astype(int)

    return {
        "loss": total_loss / len(labels),
        "accuracy": accuracy_score(labels, predictions),
        "balanced_accuracy": balanced_accuracy_score(
            labels, predictions
        ),
        "roc_auc": roc_auc_score(labels, probabilities),
    }


def train_model(
    model,
    train_data,
    val_data,
    device,
    conditioned,
    epochs=50,
    batch_size=1024,
    learning_rate=0.001,
    patience=8,
):
    train_loader = DataLoader(
        TensorDataset(*train_data),
        batch_size=batch_size,
        shuffle=True,
    )

    val_loader = DataLoader(
        TensorDataset(*val_data),
        batch_size=batch_size,
        shuffle=False,
    )

    model = model.to(device)
    optimizer = torch.optim.Adam(
        model.parameters(), lr=learning_rate
    )
    criterion = nn.BCEWithLogitsLoss()

    best_val_loss = float("inf")
    best_state = None
    epochs_without_improvement = 0

    for epoch in range(epochs):
        model.train()
        total_train_loss = 0.0

        for x, y, device_ids in train_loader:
            x = x.to(device)
            y = y.to(device)
            device_ids = device_ids.to(device)

            optimizer.zero_grad()

            if conditioned:
                logits = model(x, device_ids)
            else:
                logits = model(x)

            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()

            total_train_loss += loss.item() * len(y)

        train_loss = total_train_loss / len(train_data[1])
        val_metrics = evaluate(
            model, val_loader, device, conditioned
        )

        print(
            f"Epoch {epoch + 1:02d} | "
            f"Train loss: {train_loss:.5f} | "
            f"Validation loss: {val_metrics['loss']:.5f}"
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

        if epochs_without_improvement >= patience:
            print("Early stopping triggered.")
            break

    if best_state is None:
        raise RuntimeError("Training did not produce a valid model.")

    model.load_state_dict(best_state)
    return model


def run_experiment(dataset_path):
    set_seed(42)

    device = torch.device("cpu")
    print("Training device:", device)

    train_data, val_data, test_data, num_devices = prepare_data(
        dataset_path
    )

    results = {}
    output_dir = Path("results/multi_device_baselines")
    output_dir.mkdir(parents=True, exist_ok=True)

    configurations = {
        "shared_mlp": (
            SharedMLP(input_dim=65),
            False,
        ),
        "device_conditioned_mlp": (
            DeviceConditionedMLP(
                input_dim=65,
                num_devices=num_devices,
                embedding_dim=16,
            ),
            True,
        ),
    }

    test_loader = DataLoader(
        TensorDataset(*test_data),
        batch_size=1024,
        shuffle=False,
    )

    for name, (model, conditioned) in configurations.items():
        print(f"\nTraining {name}")

        model = train_model(
            model=model,
            train_data=train_data,
            val_data=val_data,
            device=device,
            conditioned=conditioned,
        )

        metrics = evaluate(
            model, test_loader, device, conditioned
        )

        results[name] = metrics

        torch.save(
            model.state_dict(),
            output_dir / f"{name}.pt",
        )

        print("Test metrics:", metrics)

    with open(output_dir / "baseline_results.json", "w") as file:
        json.dump(results, file, indent=4)

    print("\nFinal results:")
    print(json.dumps(results, indent=4))


if __name__ == "__main__":
    run_experiment(
        "data/raw/multi_device_apuf_50_devices.npz"
    )
