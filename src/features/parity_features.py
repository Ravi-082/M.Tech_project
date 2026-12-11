import numpy as np


def parity_features(challenges: np.ndarray) -> np.ndarray:
    """
    Convert binary challenges into APUF parity features.
    """
    challenges = np.asarray(challenges)

    if challenges.ndim != 2:
        raise ValueError("Challenges must be a 2D array.")

    if challenges.shape[1] == 0:
        raise ValueError("Challenges must contain at least one stage.")

    if not np.all(np.isin(challenges, [0, 1])):
        raise ValueError("Challenges must contain only binary values.")

    signed = 1 - 2 * challenges.astype(np.int8)

    features = np.cumprod(
        signed[:, ::-1],
        axis=1
    )[:, ::-1]

    bias = np.ones((challenges.shape[0], 1), dtype=np.int8)

    return np.hstack((features, bias))
