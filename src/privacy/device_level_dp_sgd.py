import torch
import torch.nn.functional as F


def compute_per_device_gradient(
    model,
    features,
    responses,
    device_id,
):
    """Calculate one device's mean-loss gradient."""

    if features.ndim != 2:
        raise ValueError("features must be 2D")

    if responses.ndim != 1:
        raise ValueError("responses must be 1D")

    if features.shape[0] != responses.shape[0]:
        raise ValueError("Sample counts do not match")

    if features.shape[0] == 0:
        raise ValueError("Device training data is empty")

    device_ids = torch.full(
        (features.shape[0],),
        int(device_id),
        dtype=torch.long,
        device=features.device,
    )

    parameters = [
        p for p in model.parameters()
        if p.requires_grad
    ]

    logits = model(features, device_ids)

    loss = F.binary_cross_entropy_with_logits(
        logits,
        responses,
        reduction="mean",
    )

    gradients = torch.autograd.grad(
        loss,
        parameters,
        allow_unused=True,
    )

    flattened = []

    for parameter, gradient in zip(parameters, gradients):
        if gradient is None:
            gradient = torch.zeros_like(parameter)

        flattened.append(gradient.reshape(-1))

    return torch.cat(flattened).detach()


def clip_gradient(gradient, max_norm):
    """Clip one complete device gradient using its global L2 norm."""

    if gradient.ndim != 1:
        raise ValueError("gradient must be one-dimensional")

    if max_norm <= 0:
        raise ValueError("max_norm must be positive")

    gradient_norm = torch.linalg.vector_norm(gradient)

    scale = torch.clamp(
        max_norm / (gradient_norm + 1e-12),
        max=1.0,
    )

    clipped_gradient = gradient * scale

    return clipped_gradient, gradient_norm


def sample_device_batch(num_devices, sample_rate, generator=None):
    """Independently sample device slots using Bernoulli sampling."""

    if num_devices <= 0:
        raise ValueError("num_devices must be positive")

    if not 0 < sample_rate <= 1:
        raise ValueError("sample_rate must be in (0, 1]")

    random_values = torch.rand(num_devices, generator=generator)

    selected = torch.nonzero(
        random_values < sample_rate,
        as_tuple=True,
    )[0]

    return selected.tolist()


def aggregate_clipped_gradients(
    clipped_gradients,
    num_devices,
    sample_rate,
):
    """Aggregate clipped device gradients using expected batch size."""

    if num_devices <= 0:
        raise ValueError("num_devices must be positive")

    if not 0 < sample_rate <= 1:
        raise ValueError("sample_rate must be in (0, 1]")

    if len(clipped_gradients) == 0:
        raise ValueError("Gradient dimension is required for an empty batch")

    expected_batch_size = num_devices * sample_rate

    reference = clipped_gradients[0]

    if reference.ndim != 1:
        raise ValueError("Gradients must be one-dimensional")

    total = torch.zeros_like(reference)

    for gradient in clipped_gradients:
        if gradient.shape != reference.shape:
            raise ValueError("Gradient dimensions do not match")

        total += gradient

    return total / expected_batch_size


def aggregate_clipped_gradients_safe(
    clipped_gradients,
    num_devices,
    sample_rate,
    reference_gradient,
):
    """Aggregate gradients and correctly handle an empty batch."""

    if len(clipped_gradients) == 0:
        if reference_gradient.ndim != 1:
            raise ValueError("Reference gradient must be one-dimensional")
        return torch.zeros_like(reference_gradient) / (num_devices * sample_rate)

    return aggregate_clipped_gradients(
        clipped_gradients,
        num_devices,
        sample_rate,
    )


def add_gaussian_noise(
    aggregated_gradient,
    noise_multiplier,
    max_norm,
):
    """Add Gaussian noise to an aggregated gradient (prototype only)."""

    if aggregated_gradient.ndim != 1:
        raise ValueError("Gradient must be one-dimensional")

    if noise_multiplier <= 0:
        raise ValueError("noise_multiplier must be positive")

    if max_norm <= 0:
        raise ValueError("max_norm must be positive")

    noise_std = noise_multiplier * max_norm

    noise = torch.randn_like(aggregated_gradient) * noise_std

    return aggregated_gradient + noise
