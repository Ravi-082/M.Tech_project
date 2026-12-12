
import torch
import torch.nn as nn


class SharedMLP(nn.Module):
    """
    Shared APUF response predictor.
    Uses challenge features without device identity.
    """

    def __init__(self, input_dim=65):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )

    def forward(self, features):
        return self.network(features).squeeze(-1)


class DeviceConditionedMLP(nn.Module):
    """
    Device-conditioned APUF response predictor.
    Combines challenge features with a learnable device embedding.
    """

    def __init__(
        self,
        input_dim=65,
        num_devices=50,
        embedding_dim=16
    ):
        super().__init__()

        self.feature_extractor = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU()
        )

        self.device_embedding = nn.Embedding(
            num_devices,
            embedding_dim
        )

        self.classifier = nn.Sequential(
            nn.Linear(64 + embedding_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 1)
        )

    def forward(self, features, device_ids):
        feature_representation = self.feature_extractor(features)

        device_representation = self.device_embedding(device_ids)

        combined = torch.cat(
            [feature_representation, device_representation],
            dim=1
        )

        return self.classifier(combined).squeeze(-1)
