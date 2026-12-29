"""Random search of the parameters. It runs until you stop it (Ctrl+C).

Every iteration:
  1. generates a new seed,
  2. draws the parameters from this seed: tau (Lin threshold of nouns and verbs), sigma (similar adjectives),
     mu (part and whole) and the weights of the theme, the intro and the plot (they sum to 1),
  3. computes MRR on the train queries and then on the validation queries,
  4. writes one line with the seed, the parameters and both MRR to tuning/results/random_search.jsonl.
The first line, with the seed "default", is the current configuration from config.py.
The same seed always gives the same parameters, so a configuration can be repeated with draw(seed).

Run:  python -m tuning.random_search
"""
import json
import random
import time

from tuning.scoring import FOLDER, PARTS, TRAIN_FILE, VALIDATION_FILE, Data, default_params, mrr

RESULTS_FILE = FOLDER / "results" / "random_search.jsonl"
TAU_RANGE = (0.6, 1.0)


def draw(seed: int) -> dict:
    numbers = random.Random(seed)
    weights = [numbers.random() for _ in PARTS]
    return {"tau": numbers.uniform(*TAU_RANGE), "sigma": numbers.random(), "mu": numbers.random(),
            **{part: weight / sum(weights) for part, weight in zip(PARTS, weights)}}


def run(seed, params: dict, data: Data) -> None:
    start = time.time()
    result = {"seed": seed, **params, "mrr_train": mrr(TRAIN_FILE, params, data), "mrr_validation": mrr(VALIDATION_FILE, params, data),
              "seconds": round(time.time() - start, 1)}
    with open(RESULTS_FILE, "a") as file:
        file.write(json.dumps(result) + "\n")
    print(f"seed {seed}: train {result['mrr_train']:.3f}  validation {result['mrr_validation']:.3f}  "
          + "  ".join(f"{name} {params[name]:.2f}" for name in params), flush=True)


def main() -> None:
    RESULTS_FILE.parent.mkdir(exist_ok=True)
    data = Data()
    if not RESULTS_FILE.exists():
        run("default", default_params(), data)
    while True:
        seed = random.SystemRandom().randrange(10 ** 9)
        run(seed, draw(seed), data)


if __name__ == "__main__":
    main()
