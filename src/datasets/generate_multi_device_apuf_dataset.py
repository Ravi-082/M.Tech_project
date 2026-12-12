"""
Generate a multi-device simulated APUF dataset for device-level DP research.

Each device has independently generated APUF weights.
All devices receive the same challenge set for controlled experiments.

The dataset is split by challenge into disjoint training, validation,
and test sets. The complete response dataset of each device is treated
as one device-level privacy unit.
"""

import argparse
import json
import secrets
from pathlib import Path

import numpy as np

from src.features.parity_features import parity_features
from src.puf.apuf import ArbiterPUF


def generate_multi_device_dataset(
    n_devices: int,
    n_samples: int,
    n_stages: int,
    challenge_seed: int,
    split_seed: int,
    output_path: str,
    private_manifest_path: str | None = None,
):
    """Generate reproducible CRPs for multiple independent APUFs."""

    if n_devices <= 1:
        raise ValueError("At least two devices are required.")

    if n_samples < 20:
        raise ValueError("At least 20 challenges are required.")

    if n_stages <= 0:
        raise ValueError("Number of stages must be positive.")

    # -------------------------------------------------
    # 1. Generate one common challenge set
    # -------------------------------------------------

    challenge_rng = np.random.default_rng(challenge_seed)

    challenges = challenge_rng.integers(
        0,
        2,
        size=(n_samples, n_stages),
        dtype=np.int8,
    )

    if np.unique(challenges, axis=0).shape[0] != n_samples:
        raise RuntimeError("Duplicate challenges detected.")

    features = parity_features(challenges)

    # -------------------------------------------------
    # 2. Generate independent PUF devices
    # -------------------------------------------------

    device_seeds = [secrets.randbits(63) for _ in range(n_devices)]

    if len(set(device_seeds)) != n_devices:
        raise RuntimeError("Duplicate PUF seeds generated.")

    responses = np.empty(
        (n_devices, n_samples),
        dtype=np.int8,
    )

    weight_vectors = []

    for device_index, device_seed in enumerate(device_seeds):

        puf = ArbiterPUF(
            n_stages=n_stages,
            seed=int(device_seed),
        )

        responses[device_index] = puf.predict(challenges)

        weight_vectors.append(puf.weights.copy())

    weight_vectors = np.asarray(weight_vectors)

    # Check that every generated device has different weights.
    if np.unique(weight_vectors, axis=0).shape[0] != n_devices:
        raise RuntimeError("Duplicate PUF weight vectors detected.")

    # -------------------------------------------------
    # 3. Create disjoint challenge splits
    # -------------------------------------------------

    split_rng = np.random.default_rng(split_seed)

    indices = split_rng.permutation(n_samples)

    n_train = int(0.70 * n_samples)
    n_validation = int(0.15 * n_samples)

    train_indices = indices[:n_train]

    validation_indices = indices[
        n_train:n_train + n_validation
    ]

    test_indices = indices[
        n_train + n_validation:
    ]

    # Verify split integrity.
    assert len(np.intersect1d(
        train_indices, validation_indices
    )) == 0

    assert len(np.intersect1d(
        train_indices, test_indices
    )) == 0

    assert len(np.intersect1d(
        validation_indices, test_indices
    )) == 0

    # -------------------------------------------------
    # 4. Calculate response statistics
    # -------------------------------------------------

    response_zero_counts = np.sum(responses == 0, axis=1)
    response_one_counts = np.sum(responses == 1, axis=1)

    response_balance = np.mean(responses, axis=1)

    # -------------------------------------------------
    # 5. Record metadata
    # -------------------------------------------------

    if private_manifest_path is None:
        private_manifest_path = Path("data/private") / f"{Path(output_path).stem}_seed_manifest.json"

    manifest_path = Path(private_manifest_path)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as file:
        json.dump({"description": "PRIVATE - do not publish", "n_devices": n_devices, "n_stages": n_stages, "device_seeds": device_seeds}, file, indent=2)

    metadata = {
        "experiment": "Multi-device APUF dataset",
        "puf_type": "Simulated Arbiter PUF",
        "simulation_only": True,
        "n_devices": int(n_devices),
        "n_samples_per_device": int(n_samples),
        "n_stages": int(n_stages),
        "n_features": int(features.shape[1]),
        "challenge_seed": int(challenge_seed),
        "split_seed": int(split_seed),
        "challenge_policy": (
            "Common challenge set shared across all devices"
        ),
        "privacy_unit": "One complete device contribution",
        "train_samples": int(len(train_indices)),
        "validation_samples": int(len(validation_indices)),
        "test_samples": int(len(test_indices)),
        "train_fraction": 0.70,
        "validation_fraction": 0.15,
        "test_fraction": 0.15,
        "challenge_overlap_between_splits": False,
        "unique_challenges": True,
        "unique_puf_weight_vectors": True,
        "response_zero_counts": response_zero_counts.tolist(),
        "response_one_counts": response_one_counts.tolist(),
        "response_one_fraction_per_device": response_balance.tolist(),
        "response_array_shape": list(responses.shape),
        "feature_array_shape": list(features.shape),
    }

    # -------------------------------------------------
    # 6. Save dataset
    # -------------------------------------------------

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    np.savez_compressed(
        output,
        challenges=challenges,
        features=features,
        responses=responses,
        train_indices=train_indices,
        validation_indices=validation_indices,
        test_indices=test_indices,
        metadata=json.dumps(metadata),
    )

    print("\nMULTI-DEVICE APUF DATASET GENERATED")
    print("=" * 65)
    print("Output:", output)
    print("Devices:", n_devices)
    print("Stages:", n_stages)
    print("Challenges per device:", n_samples)
    print("Challenges:", challenges.shape)
    print("Features:", features.shape)
    print("Responses:", responses.shape)

    print("\nDATA SPLITS")
    print("Training:", len(train_indices))
    print("Validation:", len(validation_indices))
    print("Testing:", len(test_indices))

    print("\nINDEPENDENCE CHECKS")
    print("Unique challenges: PASSED")
    print("Unique PUF weight vectors: PASSED")
    print("Disjoint challenge splits: PASSED")

    print("\nRESPONSE BALANCE")
    print(
        "Minimum response-1 fraction:",
        round(float(response_balance.min()), 4),
    )
    print(
        "Maximum response-1 fraction:",
        round(float(response_balance.max()), 4),
    )

    print("\nMetadata saved inside NPZ file.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Generate a multi-device APUF dataset."
    )

    parser.add_argument("--devices", type=int, default=50)
    parser.add_argument("--samples", type=int, default=5000)
    parser.add_argument("--stages", type=int, default=64)
    parser.add_argument("--challenge-seed", type=int, default=500)
    parser.add_argument("--split-seed", type=int, default=42)

    parser.add_argument(
        "--output",
        type=str,
        default="data/raw/multi_device_apuf_50_devices.npz",
    )

    args = parser.parse_args()

    generate_multi_device_dataset(
        n_devices=args.devices,
        n_samples=args.samples,
        n_stages=args.stages,
        challenge_seed=args.challenge_seed,
        split_seed=args.split_seed,
        output_path=args.output,
    )
