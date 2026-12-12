"""
Device-Level Differential Privacy Accounting for PUF Research.

Adjacency: Add/remove one complete device.
Mechanism: Poisson-sampled Gaussian mechanism.
Accountant: Google dp-accounting RDP accountant.

Run from the repository root using the dedicated puf_dp_env.
"""

import csv
import json
import platform
from importlib.metadata import version
from pathlib import Path

import numpy as np
from dp_accounting import dp_event, rdp
from dp_accounting.privacy_accountant import NeighboringRelation


# ---------------------------------------------------------
# 1. EXPERIMENT CONFIGURATION
# ---------------------------------------------------------

DEVICE_COUNTS = [50, 100, 500]
NOISE_MULTIPLIERS = [1.0, 2.0, 4.0, 8.0]

TRAINING_STEPS = 1000
EXPECTED_BATCH_SIZE = 5
TARGET_DELTA = 1e-5

# Integer Renyi Differential Privacy orders.
RDP_ORDERS = list(range(2, 257))

ADJACENCY = NeighboringRelation.ADD_OR_REMOVE_ONE

OUTPUT_DIR = Path("results/dp_privacy_accounting")
CSV_PATH = OUTPUT_DIR / "device_level_dp_privacy_results.csv"
METADATA_PATH = OUTPUT_DIR / "experiment_metadata.json"


# ---------------------------------------------------------
# 2. PRIVACY ACCOUNTING
# ---------------------------------------------------------

def calculate_epsilon(
    num_devices: int,
    noise_multiplier: float,
) -> tuple[float, float]:

    sampling_probability = EXPECTED_BATCH_SIZE / num_devices

    if not 0 < sampling_probability <= 1:
        raise ValueError("Sampling probability must be in (0, 1].")

    accountant = rdp.RdpAccountant(
        orders=RDP_ORDERS,
        neighboring_relation=ADJACENCY,
    )

    gaussian_event = dp_event.GaussianDpEvent(
        noise_multiplier
    )

    sampled_event = dp_event.PoissonSampledDpEvent(
        sampling_probability,
        gaussian_event,
    )

    accountant.compose(
        sampled_event,
        count=TRAINING_STEPS,
    )

    epsilon, optimal_order = (
        accountant.get_epsilon_and_optimal_order(TARGET_DELTA)
    )

    return float(epsilon), float(optimal_order)


# ---------------------------------------------------------
# 3. RUN ALL CONFIGURATIONS
# ---------------------------------------------------------

def run_experiment():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    print("\nDEVICE-LEVEL DP PRIVACY ACCOUNTING")
    print("=" * 75)
    print("Adjacency: Add/remove one device")
    print("Mechanism: Poisson-sampled Gaussian")
    print(f"Training steps: {TRAINING_STEPS}")
    print(f"Expected batch size: {EXPECTED_BATCH_SIZE}")
    print(f"Target delta: {TARGET_DELTA}")
    print(f"RDP orders: {RDP_ORDERS[0]} to {RDP_ORDERS[-1]}")
    print("=" * 75)

    for num_devices in DEVICE_COUNTS:

        sampling_probability = EXPECTED_BATCH_SIZE / num_devices

        for noise_multiplier in NOISE_MULTIPLIERS:

            epsilon, optimal_order = calculate_epsilon(
                num_devices,
                noise_multiplier,
            )

            expected_epochs = TRAINING_STEPS * sampling_probability

            result = {
                "num_devices": num_devices,
                "expected_batch_size": EXPECTED_BATCH_SIZE,
                "sampling_probability": sampling_probability,
                "noise_multiplier": noise_multiplier,
                "training_steps": TRAINING_STEPS,
                "expected_epochs": expected_epochs,
                "delta": TARGET_DELTA,
                "epsilon": epsilon,
                "optimal_rdp_order": optimal_order,
                "adjacency": "add_remove_one_device",
                "accountant": "dp_accounting.RdpAccountant",
            }

            results.append(result)

            print(
                f"N={num_devices:3d} | "
                f"Noise={noise_multiplier:4.1f} | "
                f"Epsilon={epsilon:.6f} | "
                f"Optimal order={optimal_order:g}"
            )

    # -----------------------------------------------------
    # 4. SAVE CSV RESULTS
    # -----------------------------------------------------

    fieldnames = list(results[0].keys())

    with CSV_PATH.open("w", newline="") as csvfile:

        writer = csv.DictWriter(
            csvfile,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(results)

    # -----------------------------------------------------
    # 5. SAVE EXPERIMENT METADATA
    # -----------------------------------------------------

    metadata = {
        "experiment": "Device-Level DP Privacy Accounting",
        "purpose": (
            "Calculate device-level privacy guarantees "
            "for a Poisson-sampled Gaussian mechanism."
        ),
        "python_version": platform.python_version(),
        "dp_accounting_version": version("dp-accounting"),
        "numpy_version": np.__version__,
        "adjacency": "ADD_OR_REMOVE_ONE",
        "mechanism": "PoissonSampledDpEvent(GaussianDpEvent)",
        "training_steps": TRAINING_STEPS,
        "expected_batch_size": EXPECTED_BATCH_SIZE,
        "target_delta": TARGET_DELTA,
        "device_counts": DEVICE_COUNTS,
        "noise_multipliers": NOISE_MULTIPLIERS,
        "rdp_orders": RDP_ORDERS,
        "order_selection_note": (
            "Optimal order is selected only among the tested "
            "integer orders from 2 through 256."
        ),
        "num_configurations": len(results),
    }

    with METADATA_PATH.open("w") as jsonfile:
        json.dump(metadata, jsonfile, indent=4)

    print("\n" + "=" * 75)
    print("EXPERIMENT COMPLETED")
    print(f"CSV results: {CSV_PATH}")
    print(f"Metadata:    {METADATA_PATH}")
    print(f"Configurations calculated: {len(results)}")
    print("=" * 75)


if __name__ == "__main__":
    run_experiment()
