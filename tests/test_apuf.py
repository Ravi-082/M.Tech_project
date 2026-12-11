import numpy as np
import pytest

from src.puf.apuf import ArbiterPUF
from src.features.parity_features import parity_features


def test_feature_dimensions():

    challenges = np.array([
        [0, 0, 0],
        [0, 1, 0],
        [1, 1, 1]
    ])

    features = parity_features(challenges)

    assert features.shape == (3, 4)


def test_known_features():

    challenges = np.array([[0, 0, 0]])

    expected = np.array([[1, 1, 1, 1]])

    np.testing.assert_array_equal(
        parity_features(challenges),
        expected
    )


def test_invalid_challenges():

    with pytest.raises(ValueError):
        parity_features(np.array([[0, 1, 2]]))


def test_reproducibility():

    puf1 = ArbiterPUF(64, seed=42)
    puf2 = ArbiterPUF(64, seed=42)

    challenges = puf1.generate_challenges(1000)

    np.testing.assert_array_equal(
        puf1.predict(challenges),
        puf2.predict(challenges)
    )


def test_response_values():

    puf = ArbiterPUF(64)

    challenges = puf.generate_challenges(1000)

    responses = puf.predict(challenges)

    assert responses.shape == (1000,)
    assert set(np.unique(responses)).issubset({0, 1})


def test_invalid_stage_count():

    with pytest.raises(ValueError):
        ArbiterPUF(0)


def test_invalid_challenge_length():

    puf = ArbiterPUF(64)

    with pytest.raises(ValueError):
        puf.predict(np.zeros((10, 32)))
