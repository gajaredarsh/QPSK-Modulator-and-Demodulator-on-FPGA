import matplotlib.pyplot as plt

# Initial states from qpsk_params.vh
SEEDS = (0x5CDF, 0x660A, 0x9884, 0xD5B9, 0x4276, 0x3359)
NUM_SAMPLES = 65_535  # One full cycle


def next_byte(state):
    """Advance a 16-bit LFSR eight times and collect one output byte."""
    byte = 0

    for _ in range(8):
        # XOR bits 0, 2, 3, and 5 to get the feedback bit.
        feedback = (state ^ (state >> 2) ^ (state >> 3) ^ (state >> 5)) & 1
        state = (state >> 1) | (feedback << 15)

        # The Verilog reads bit 0 after shifting the state.
        byte = (byte << 1) | (state & 1)

    return state, byte


def generate_noise(num_samples):
    states = list(SEEDS)
    samples = []

    for _ in range(num_samples):
        total = 0
        for i, state in enumerate(states):
            states[i], byte = next_byte(state)
            total += byte

        # Center the sum of six bytes around zero.
        samples.append(total - 765)

    return samples


if __name__ == "__main__":
    samples = generate_noise(NUM_SAMPLES)

    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    ax.hist(samples, bins=range(-770, 771, 20),
            color="#287694", edgecolor="white", linewidth=0.6)
    ax.set(
        title="Raw noise from six LFSRs",
        xlabel="Raw noise amplitude (FPGA counts)",
        ylabel="Samples per bin",
    )
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.2)

    fig.savefig("lfsr_noise_histogram.png", dpi=200)
    plt.show()
