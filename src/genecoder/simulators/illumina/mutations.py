"""Mutation helpers for the Illumina simulator."""
from __future__ import annotations

from typing import Dict, Sequence
import random

from ..mutation_primitives import NUCLEOTIDES, random_substitution
from ..error_metrics import MutationObservation


__all__ = ["mutate_read"]


def mutate_read(
    read: str,
    quality: Sequence[float] | None,
    rng: random.Random,
    *,
    substitution_rate: float,
    insertion_rate: float,
    deletion_rate: float,
    context_errors: Dict[str, float],
    observation: MutationObservation | None = None,
) -> str:
    """Return a mutated ``read`` using the configured error rates."""

    mutated: list[str] = []
    subs = 0
    ins = 0
    dels = 0
    for idx, nt in enumerate(read):
        if nt.upper() not in NUCLEOTIDES:
            mutated.append(nt)
            continue
        if rng.random() < deletion_rate:
            dels += 1
            continue

        sub_rate = (
            quality[idx] if quality is not None and idx < len(quality) else substitution_rate
        )
        if context_errors and idx > 0:
            ctx = read[idx - 1 : idx + 1].upper()
            sub_rate *= context_errors.get(ctx, 1.0)

        if rng.random() < sub_rate:
            nt = random_substitution(nt, rng)
            subs += 1

        mutated.append(nt)
        if rng.random() < insertion_rate:
            mutated.append(rng.choice(NUCLEOTIDES))
            ins += 1

    if observation is not None:
        observation.extend(subs, ins, dels, len(read))
    return "".join(mutated)
