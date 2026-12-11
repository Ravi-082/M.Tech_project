import json
import time
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
)

from src.attacks.mlp_attack import MLPAttack


# 1. Load the existing APUF dataset
data_path = Path("data/raw/apuf_n64_10000_seed42.npz")
data = np.load(data_path)

X = data["features"]
y = data["responses"]


# 2. Split data: 70% training, 15% validation, 15% testing
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.30, random_state=42, stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
)

print("Dataset loaded successfully.")
print(f"Training samples: {len(X_train)}")
print(f"Validation samples: {len(X_val)}")
print(f"Testing samples: {len(X_test)}")


# 3. Define evaluation function
def evaluate_model(model, X_data, y_data, model_name):
    predictions = model.predict(X_data)
    probabilities = model.predict_proba(X_data)[:, 1]

    return {
        "model": model_name,
        "accuracy": float(accuracy_score(y_data, predictions)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y_data, predictions)
        ),
        "roc_auc": float(roc_auc_score(y_data, probabilities)),
    }


# 4. Train Logistic Regression
print("\nTraining Logistic Regression...")

lr_model = LogisticRegression(
    max_iter=2000,
    random_state=42,
    solver="lbfgs",
)

start = time.time()
lr_model.fit(X_train, y_train)
lr_time = time.time() - start

# 5. Train MLP
print("\nTraining MLP...")

mlp_model = MLPAttack(
    hidden_layer_sizes=(128, 64),
    max_iter=500,
    random_state=42,
)

start = time.time()
mlp_model.train(X_train, y_train)
mlp_time = time.time() - start


# 6. Evaluate both models
results = {
    "dataset": str(data_path),
    "split": {
        "training": len(X_train),
        "validation": len(X_val),
        "testing": len(X_test),
    },
    "logistic_regression": {
        "training_time_seconds": lr_time,
        "validation": evaluate_model(lr_model, X_val, y_val, "LR"),
        "test": evaluate_model(lr_model, X_test, y_test, "LR"),
    },
    "mlp": {
        "training_time_seconds": mlp_time,
        "iterations": mlp_model.get_iterations(),
        "validation": evaluate_model(mlp_model.model, X_val, y_val, "MLP"),
        "test": evaluate_model(mlp_model.model, X_test, y_test, "MLP"),
    },
}


# 7. Display results
print("\n========== MODEL COMPARISON ==========")

for model_name in ["logistic_regression", "mlp"]:
    print(f"\n{model_name.upper()}")
    print("Validation:", results[model_name]["validation"])
    print("Test:", results[model_name]["test"])
    print(
        "Training time:",
        round(results[model_name]["training_time_seconds"], 3),
        "seconds",
    )

print("\nMLP iterations:", results["mlp"]["iterations"])


# 8. Save results
output_path = Path("results/metrics/lr_mlp_comparison.json")
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w") as file:
    json.dump(results, file, indent=4)

print(f"\nResults saved to: {output_path}")
