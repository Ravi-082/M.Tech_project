
import argparse
import csv
import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy
import sklearn
import xgboost
from scipy.stats import t
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

from src.puf.apuf import ArbiterPUF
from src.attacks.logistic_regression_attack import LogisticRegressionAttack
from src.attacks.mlp_attack import MLPAttack
from src.attacks.xgboost_attack import XGBoostAttack


# Experiment configuration
PUF_SEEDS = [101, 102, 103, 104, 105]
CHALLENGE_SEED = 2026
CRP_SIZES = [5000, 10000, 25000, 50000, 100000]
N_STAGES = 64
SPLIT_SEED = 42

OUTPUT_DIR = Path("results/metrics")


def create_models():
    """Create the three attackers with fixed hyperparameters."""

    return {
        "Logistic Regression": LogisticRegressionAttack(
            max_iter=2000,
            random_state=42,
        ),
        "MLP": MLPAttack(
            hidden_layer_sizes=(128, 64),
            max_iter=500,
            random_state=42,
        ),
        "XGBoost": XGBoostAttack(
            n_estimators=500,
            max_depth=3,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
        ),
    }



def evaluate_model(model, X, y):
    """Calculate classification performance metrics."""

    # Access the underlying fitted model inside the attack wrapper.
    fitted_model = getattr(model, "model", model)

    predictions = fitted_model.predict(X)
    probabilities = fitted_model.predict_proba(X)[:, 1]

    return {
        "accuracy": float(accuracy_score(y, predictions)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y, predictions)
        ),
        "roc_auc": float(roc_auc_score(y, probabilities)),
    }



def run_experiment(puf_seed, n_samples):
    """Generate one simulated PUF dataset and evaluate all three attacks."""

    print(
        f"\nPUF seed={puf_seed}, CRPs={n_samples}",
        flush=True,
    )

    puf = ArbiterPUF(
        n_stages=N_STAGES,
        seed=puf_seed,
    )

    challenges, features, responses = puf.generate_crps(
        n_samples=n_samples,
        challenge_seed=CHALLENGE_SEED,
    )

    # Identical stratified partitions for all three attackers.
    X_train, X_temp, y_train, y_temp = train_test_split(
        features,
        responses,
        test_size=0.30,
        random_state=SPLIT_SEED,
        stratify=responses,
    )

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        random_state=SPLIT_SEED,
        stratify=y_temp,
    )

    print(
        f"Training={len(y_train)}, "
        f"Validation={len(y_val)}, "
        f"Testing={len(y_test)}",
        flush=True,
    )

    results = []

    for model_name, model in create_models().items():

        print(f"Training {model_name}...", flush=True)

        start_time = time.perf_counter()
        model.train(X_train, y_train)
        training_time = time.perf_counter() - start_time

        validation_metrics = evaluate_model(
            model, X_val, y_val
        )

        test_metrics = evaluate_model(
            model, X_test, y_test
        )

        row = {
            "puf_seed": puf_seed,
            "challenge_seed": CHALLENGE_SEED,
            "n_stages": N_STAGES,
            "n_samples": n_samples,
            "train_samples": len(y_train),
            "validation_samples": len(y_val),
            "test_samples": len(y_test),
            "model": model_name,
            "training_time_seconds": training_time,
        }

        for metric, value in validation_metrics.items():
            row[f"validation_{metric}"] = value

        for metric, value in test_metrics.items():
            row[f"test_{metric}"] = value

        results.append(row)

        print(
            f"{model_name}: "
            f"Test accuracy={test_metrics['accuracy']:.4f}, "
            f"Balanced accuracy={test_metrics['balanced_accuracy']:.4f}, "
            f"ROC-AUC={test_metrics['roc_auc']:.4f}, "
            f"Training time={training_time:.2f}s",
            flush=True,
        )

    return results

def summarize_results(results):
    """Calculate summary statistics across PUF instances."""

    groups = defaultdict(list)

    for row in results:
        key = (row["model"], row["n_samples"])
        groups[key].append(row)

    summary = []

    for (model_name, n_samples), rows in sorted(groups.items()):

        item = {
            "model": model_name,
            "n_samples": n_samples,
            "number_of_puf_instances": len(rows),
        }

        metrics = [
            "test_accuracy",
            "test_balanced_accuracy",
            "test_roc_auc",
            "training_time_seconds",
        ]

        for metric in metrics:

            values = np.array(
                [row[metric] for row in rows],
                dtype=float,
            )

            mean_value = float(np.mean(values))

            std_value = (
                float(np.std(values, ddof=1))
                if len(values) > 1
                else None
            )

            item[f"{metric}_mean"] = mean_value
            item[f"{metric}_std"] = std_value

            if len(values) > 1:

                margin = (
                    float(t.ppf(0.975, df=len(values) - 1))
                    * std_value
                    / np.sqrt(len(values))
                )

                item[f"{metric}_ci95_lower"] = mean_value - margin
                item[f"{metric}_ci95_upper"] = mean_value + margin

            else:
                item[f"{metric}_ci95_lower"] = None
                item[f"{metric}_ci95_upper"] = None

        summary.append(item)

    return summary

def save_results(results, summary, suffix):
    """Save individual results and summary in CSV and JSON."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results_json = OUTPUT_DIR / f"three_attack_multiseed_{suffix}.json"
    results_csv = OUTPUT_DIR / f"three_attack_multiseed_{suffix}.csv"

    summary_json = (
        OUTPUT_DIR / f"three_attack_multiseed_summary_{suffix}.json"
    )
    summary_csv = (
        OUTPUT_DIR / f"three_attack_multiseed_summary_{suffix}.csv"
    )

    metadata = {
        "experiment": "Three-model multi-seed APUF comparison",
        "simulation_only": True,
        "puf_seeds": sorted(
            set(row["puf_seed"] for row in results)
        ),
        "challenge_seed": CHALLENGE_SEED,
        "crp_sizes": sorted(
            set(row["n_samples"] for row in results)
        ),
        "n_stages": N_STAGES,
        "split_seed": SPLIT_SEED,
        "split_ratio": "70% training, 15% validation, 15% testing",
        "hyperparameters_frozen_before_test_evaluation": True,
        "software_versions": {
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
        },
    }

    with results_json.open("w") as file:
        json.dump(
            {"metadata": metadata, "results": results},
            file,
            indent=4,
        )

    with results_csv.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys()),
        )
        writer.writeheader()
        writer.writerows(results)

    with summary_json.open("w") as file:
        json.dump(summary, file, indent=4)

    with summary_csv.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(summary[0].keys()),
        )
        writer.writeheader()
        writer.writerows(summary)

    print("\nSaved experiment outputs:")
    print(results_json)
    print(results_csv)
    print(summary_json)
    print(summary_csv)

def main():
    parser = argparse.ArgumentParser(
        description="Compare three APUF modeling attacks across multiple seeds."
    )

    parser.add_argument(
        "--pilot",
        action="store_true",
        help="Run one PUF seed and two CRP sizes as a pilot.",
    )

    args = parser.parse_args()

    if args.pilot:
        puf_seeds = [101]
        crp_sizes = [5000, 10000]
        suffix = "pilot"
    else:
        puf_seeds = PUF_SEEDS
        crp_sizes = CRP_SIZES
        suffix = "full"

    all_results = []

    print("Starting three-model APUF comparison.")
    print("PUF seeds:", puf_seeds)
    print("CRP sizes:", crp_sizes)
    print("XGBoost execution device: CPU")
    print("Hyperparameters are fixed before test evaluation.")

    for puf_seed in puf_seeds:

        for n_samples in crp_sizes:

            results = run_experiment(
                puf_seed,
                n_samples,
            )

            all_results.extend(results)

    summary = summarize_results(all_results)

    save_results(
        all_results,
        summary,
        suffix,
    )

    print("\n======================================")
    print("THREE-ATTACK EXPERIMENT COMPLETED")
    print("======================================")


if __name__ == "__main__":
    main()
