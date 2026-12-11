import numpy as np
from src.features.parity_features import parity_features


class ArbiterPUF:

    def __init__(self, n_stages=64, seed=42):

        if n_stages <= 0:
            raise ValueError("n_stages must be positive.")

        self.n_stages = n_stages
        self.seed = seed

        rng = np.random.default_rng(seed)

        self.weights = rng.standard_normal(n_stages + 1)

    def generate_challenges(self, n_samples, seed=123):

        if n_samples <= 0:
            raise ValueError("n_samples must be positive.")

        rng = np.random.default_rng(seed)

        return rng.integers(
            0, 2,
            size=(n_samples, self.n_stages),
            dtype=np.int8
        )

    def predict(self, challenges):

        challenges = np.asarray(challenges)

        if challenges.ndim != 2:
            raise ValueError("Challenges must be a 2D array.")

        if challenges.shape[1] != self.n_stages:
            raise ValueError("Incorrect challenge length.")

        features = parity_features(challenges)

        delay_difference = features @ self.weights

        return (delay_difference > 0).astype(np.int8)

    def generate_crps(self, n_samples, challenge_seed=123):

        challenges = self.generate_challenges(
            n_samples,
            seed=challenge_seed
        )

        features = parity_features(challenges)

        responses = self.predict(challenges)

        return challenges, features, responses
