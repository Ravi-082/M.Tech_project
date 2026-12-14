"""Preliminary device-level DP privacy accounting."""

from dp_accounting import rdp, dp_event


NUM_DEVICES = 50
SAMPLE_RATE = 0.1
TRAINING_STEPS = 1000
DELTA = 1e-5
NOISE_MULTIPLIERS = [1.0, 2.0, 4.0, 8.0]
ORDERS = list(range(2, 257))


def calculate_epsilon(noise_multiplier):
    accountant = rdp.RdpAccountant(orders=ORDERS)

    event = dp_event.PoissonSampledDpEvent(
        SAMPLE_RATE,
        dp_event.GaussianDpEvent(noise_multiplier),
    )

    accountant.compose(event, TRAINING_STEPS)

    return accountant.get_epsilon_and_optimal_order(DELTA)


def main():
    print("PRELIMINARY DEVICE-LEVEL PRIVACY ACCOUNTING")
    print("Devices:", NUM_DEVICES)
    print("Sampling probability:", SAMPLE_RATE)
    print("Training steps:", TRAINING_STEPS)
    print("Delta:", DELTA)
    print("Noise multiplier | Epsilon | Optimal order")

    for sigma in NOISE_MULTIPLIERS:
        epsilon, order = calculate_epsilon(sigma)
        print(f"{sigma:16.1f} | {epsilon:.6f} | {order}")


if __name__ == "__main__":
    main()
