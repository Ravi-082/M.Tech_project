import torch
import torch.nn as nn


class SharedExtractorDeviceHeads(nn.Module):
    """
    Multi-device APUF predictor.

    A shared nonlinear feature extractor learns common
    representations, while each device has an independent
    linear classification head.
    """

    def __init__(
        self,
        input_dim=65,
        hidden_dim1=128,
        hidden_dim2=64,
        num_devices=50,
    ):
        super().__init__()

        self.num_devices = num_devices

        # Shared nonlinear feature extractor
        self.feature_extractor = nn.Sequential(
            nn.Linear(input_dim, hidden_dim1),
            nn.ReLU(),
            nn.Linear(hidden_dim1, hidden_dim2),
            nn.ReLU(),
        )

        # Independent linear head for each device
        self.device_weights = nn.Parameter(
            torch.empty(num_devices, hidden_dim2)
        )

        self.device_biases = nn.Parameter(
            torch.zeros(num_devices)
        )

        nn.init.xavier_uniform_(self.device_weights)

    def forward(self, features, device_ids):
        shared_features = self.feature_extractor(features)

        selected_weights = self.device_weights[device_ids]
        selected_biases = self.device_biases[device_ids]

        logits = torch.sum(
            shared_features * selected_weights,
            dim=1
        ) + selected_biases

        return logits
