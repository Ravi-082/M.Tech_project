import torch
import torch.nn as nn


class DeviceSpecificLinear(nn.Module):
    """
    Joint model with an independent linear classifier
    for each PUF device.

    Each device has its own:
    - 65-dimensional weight vector
    - Bias parameter
    """

    def __init__(self, num_devices=50, input_dim=65):
        super().__init__()

        self.num_devices = num_devices
        self.input_dim = input_dim

        self.device_weights = nn.Parameter(
            torch.empty(num_devices, input_dim)
        )

        self.device_biases = nn.Parameter(
            torch.zeros(num_devices)
        )

        nn.init.xavier_uniform_(self.device_weights)

    def forward(self, features, device_ids):
        selected_weights = self.device_weights[device_ids]
        selected_biases = self.device_biases[device_ids]

        logits = torch.sum(
            features * selected_weights,
            dim=1
        ) + selected_biases

        return logits
