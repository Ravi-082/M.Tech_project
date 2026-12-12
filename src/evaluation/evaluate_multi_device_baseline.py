
import csv
import numpy as np
import torch
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
)

from src.models.device_conditioned_mlp import (
    SharedMLP,
    DeviceConditionedMLP,
)


def main():
    dataset_path = "data/raw/multi_device_apuf_50_devices.npz"
    result_dir = Path("results/multi_device_baselines")

    data = np.load(dataset_path)
    features = data["features"].astype(np.float32)
    responses = data["responses"]
    test_indices = data["test_indices"]
    num_devices = responses.shape[0]

    x = torch.tensor(features[test_indices], dtype=torch.float32)

    models = {
        "shared_mlp": SharedMLP(input_dim=65),
        "device_conditioned_mlp": DeviceConditionedMLP(
            input_dim=65,
            num_devices=num_devices,
            embedding_dim=16,
        ),
    }

    rows = []

    for name, model in models.items():
        checkpoint = torch.load(
            result_dir / f"{name}.pt",
            map_location="cpu",
            weights_only=True,
        )
        model.load_state_dict(checkpoint)
        model.eval()

        with torch.no_grad():
            for device_id in range(num_devices):
                y_true = responses[device_id, test_indices]

                if name == "shared_mlp":
                    logits = model(x)
                else:
                    ids = torch.full(
                        (len(test_indices),),
                        device_id,
                        dtype=torch.long,
                    )
                    logits = model(x, ids)

                probabilities = torch.sigmoid(logits).numpy()
                predictions = (probabilities >= 0.5).astype(int)

                rows.append({
                    "model": name,
                    "device_id": device_id,
                    "accuracy": accuracy_score(
                        y_true, predictions
                    ),
                    "balanced_accuracy": balanced_accuracy_score(
                        y_true, predictions
                    ),
                    "roc_auc": roc_auc_score(
                        y_true, probabilities
                    ),
                })

    output_file = result_dir / "per_device_metrics.csv"

    with open(output_file, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "model",
                "device_id",
                "accuracy",
                "balanced_accuracy",
                "roc_auc",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    for name in models:
        values = [
            row["accuracy"]
            for row in rows
            if row["model"] == name
        ]

        print(f"\n{name}")
        print(f"Minimum accuracy: {min(values):.4f}")
        print(f"Median accuracy: {np.median(values):.4f}")
        print(f"Maximum accuracy: {max(values):.4f}")

    print(f"\nDetailed metrics saved to: {output_file}")
    data.close()


if __name__ == "__main__":
    main()
