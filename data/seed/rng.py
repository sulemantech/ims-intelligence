import random

from faker import Faker


def make_rng(seed: int) -> tuple[random.Random, Faker]:
    """A single deterministic (rng, faker) pair threaded through every generator.

    Never use the global `random` module or an unseeded Faker() here — the whole
    point is that `--seed 42` always produces byte-identical data, so
    ground_truth.yaml stays valid across re-runs.
    """
    rng = random.Random(seed)
    fake = Faker()
    Faker.seed(seed)
    return rng, fake
