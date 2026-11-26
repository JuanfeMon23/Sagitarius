"""Pure progress calculations (no I/O)."""

from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Decimal

TWO_PLACES = Decimal("0.01")


def estimate_one_rep_max(weight_kg: Decimal, reps: int) -> Decimal:
    """Epley: weight * (1 + reps / 30), rounded to 2 decimals."""
    return (weight_kg * (1 + Decimal(reps) / 30)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def compute_volume(sets: Iterable[tuple[int, Decimal]]) -> Decimal:
    """Sum of reps * weight over (reps, weight_kg) pairs."""
    return sum((reps * weight_kg for reps, weight_kg in sets), Decimal("0"))


def compute_adherence(*, sets_done: int, sets_target: int) -> float:
    """Sets done over target sets (0.0 when the plan has no target sets), 4 decimals."""
    if sets_target <= 0:
        return 0.0
    return round(sets_done / sets_target, 4)
