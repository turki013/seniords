"""Compare group-blind and group-aware training on identical held-out observations.

The paired design controls test-set difficulty and training-set size, but changes training
composition. A loss gap is diagnostic evidence, not a causal estimate of leakage; sampling
variation and estimator randomness can contribute, and a reversed gap merits investigation.
"""
from __future__ import annotations

from typing import Callable, Dict

import numpy as np
from sklearn.base import clone
from sklearn.model_selection import GroupShuffleSplit


def _mean_loss(estimator, X, y, tr, te, loss_fn: Callable) -> float:
    m = clone(estimator)
    Xd = X.iloc if hasattr(X, "iloc") else None
    Xtr, Xte = (X.iloc[tr], X.iloc[te]) if Xd is not None else (np.asarray(X)[tr], np.asarray(X)[te])
    y = np.asarray(y)
    m.fit(Xtr, y[tr])
    return float(np.mean(loss_fn(y[te], m.predict(Xte))))


def split_leakage_gap(estimator, X, y, groups, loss_fn: Callable, test_size: float = 0.2,
                      n_repeats: int = 5, seed: int = 0) -> Dict[str, object]:
    """Compare two equal-size training sets on exactly the same test rows per repeat.

    Select held-out groups with GroupShuffleSplit (test_size is a fraction/count of groups).
    Randomly hold out ceil(half) of each selected group's rows (all rows for a singleton).
    The group-aware arm trains only on unselected groups; the group-blind arm samples
    equally many rows without replacement from all non-test rows, including siblings of
    test observations. Both arms score the same rows in the same order.

    The random arm is intentionally diagnostic, not a valid group-disjoint estimate.
    Actual test row counts and random-arm group overlaps are returned to make that
    distinction explicit. Set estimator random_state for reproducible stochastic fits.
    """
    groups = np.asarray(groups)
    if groups.ndim != 1 or len(groups) != len(y) or len(X) != len(y):
        raise ValueError("X, y and one-dimensional groups must have matching lengths")
    if n_repeats < 1:
        raise ValueError("n_repeats must be positive")

    rows = np.arange(len(y))
    rand, grp = [], []
    test_counts, train_counts, overlap_counts = [], [], []
    for r in range(n_repeats):
        s = seed + r
        rng = np.random.default_rng(s)
        group_train, heldout = next(GroupShuffleSplit(
            1, test_size=test_size, random_state=s).split(rows, groups=groups))

        # Shuffle within each held-out group, then reserve half of that group's
        # observations. Siblings stay eligible for the group-blind arm only.
        shuffled = rng.permutation(heldout)
        _, codes, counts = np.unique(groups[shuffled], return_inverse=True, return_counts=True)
        by_group = shuffled[np.argsort(codes, kind="stable")]
        members = np.split(by_group, np.cumsum(counts)[:-1])
        test = np.sort(np.concatenate([m[:(len(m) + 1) // 2] for m in members]))

        available = np.setdiff1d(rows, test, assume_unique=True)
        random_train = np.sort(rng.choice(available, len(group_train), replace=False))
        rand.append(_mean_loss(estimator, X, y, random_train, test, loss_fn))
        grp.append(_mean_loss(estimator, X, y, group_train, test, loss_fn))
        test_counts.append(len(test))
        train_counts.append(len(group_train))
        overlap_counts.append(len(np.intersect1d(groups[random_train], groups[test])))

    r_mean, g_mean = float(np.mean(rand)), float(np.mean(grp))
    return {"random_mean_loss": r_mean, "group_mean_loss": g_mean, "gap": g_mean - r_mean,
            "gap_pct": (100.0 * (g_mean - r_mean) / r_mean if r_mean > 0
                        else (float("inf") if g_mean > r_mean else 0.0)),
            "random_losses": rand, "group_losses": grp, "n_repeats": n_repeats, "test_size": test_size,
            "comparison_method": "matched_test_rows_equal_training_size",
            "test_row_counts": test_counts, "train_row_counts": train_counts,
            "random_overlap_group_counts": overlap_counts}


def assert_no_reversed_gap(result: Dict[str, object], tolerance: float = 0.05) -> None:
    """Fail when the grouped split is more than `tolerance` (relative) EASIER than the random split."""
    r, g = result["random_mean_loss"], result["group_mean_loss"]
    if g < r * (1 - tolerance):
        raise AssertionError(
            f"grouped split loss {g:.4f} is lower than random split loss {r:.4f} by more than "
            f"{tolerance:.0%}: the direction is reversed. Investigate sampling variation, training "
            f"composition and estimator randomness before attributing the gap to leakage.")
