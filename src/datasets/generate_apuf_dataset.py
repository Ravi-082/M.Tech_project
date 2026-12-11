
import argparse
import json
from pathlib import Path

import numpy as np

from src.puf.apuf import ArbiterPUF


def generate_dataset(
    n_samples: int,
    n_stages: int,
    puf_seed: int,
    challenge_seed: int,
    output_path: str,
):
    """Generate and save a reproducible simulated APUF CRP dataset."""

    if n_samples <= 0:
        raise ValueError("n_samples must be positive.")

    if n_stages <= 0:
        raise ValueError("n_stages must be positive.")

    puf = ArbiterPUF(
        n_stages=n_stages,
        seed=puf_seed,
    )

    challenges, features, responses = puf.generate_crps(
        n_samples=n_samples,
        challenge_seed=challenge_seed,
    )

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    metadata = {
        "puf_type": "Simulated Arbiter PUF",
        "n_samples": n_samples,
        "n_stages": n_stages,
        "puf_seed": puf_seed,
        "challenge_seed": challenge_seed,
        "challenge_shape": list(challenges.shape),
        "feature_shape": list(features.shape),
        "response_shape": list(responses.shape),
        "response_0_count": int(np.sum(responses == 0)),
        "response_1_count": int(np.sum(responses == 1)),
        "simulation_only": True,
    }

    np.savez_compressed(
        output,
        challenges=challenges,
        features=features,
        responses=responses,
        metadata=json.dumps(metadata),
    )

    print("Dataset generated successfully.")
    print("Output:", output)
    print("Challenges:", challenges.shape)
    print("Features:", features.shape)
    print("Responses:", responses.shape)
    print("Response distribution:", {
        0: int(np.sum(responses == 0)),
        1: int(np.sum(responses == 1)),
    })
    print("Metadata:", json.dumps(metadata, indent=4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate a reproducible simulated APUF dataset."
    )

    parser.add_argument("--samples", type=int, default=10000)
    parser.add_argument("--stages", type=int, default=64)
    parser.add_argument("--puf-seed", type=int, default=42)
    parser.add_argument("--challenge-seed", type=int, default=123)
    parser.add_argument(
        "--output",
        type=str,
        default="data/raw/apuf_n64_10000_seed42.npz",
    )

    args = parser.parse_args()

    generate_dataset(
        n_samples=args.samples,
        n_stages=args.stages,
        puf_seed=args.puf_seed,
        challenge_seed=args.challenge_seed,
        output_path=args.output,
    )
