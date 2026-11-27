from __future__ import annotations

import random

from .error_metrics import MutationObservation
from .mutation_primitives import NUCLEOTIDES, random_substitution


def introduce_errors(
    sequence: str,
    *,
    substitution_prob: float = 0.0,
    insertion_prob: float = 0.0,
    deletion_prob: float = 0.0,
    rng: random.Random,
    observation: MutationObservation | None = None,
) -> str:
    if not all(0 <= p <= 1 for p in (substitution_prob, insertion_prob, deletion_prob)):
        raise ValueError("Mutation probabilities must be in [0, 1]")
    subs = ins = dels = opportunities = 0
    mutated: list[str] = []
    for nt in sequence:
        if nt.upper() not in NUCLEOTIDES:
            mutated.append(nt)
            continue
        opportunities += 1
        if rng.random() < deletion_prob:
            dels += 1
            continue
        if rng.random() < substitution_prob:
            nt = random_substitution(nt.upper(), rng)
            subs += 1
        mutated.append(nt)
        if rng.random() < insertion_prob:
            mutated.append(rng.choice(NUCLEOTIDES))
            ins += 1
    if observation is not None:
        observation.extend(subs, ins, dels, opportunities)
    return "".join(mutated)
