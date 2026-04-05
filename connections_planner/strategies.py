from __future__ import annotations

from typing import Callable

from .planner import ConnectionsPlanner, WordSet


def fixed_policy_abcd_abef_acfh(planner: ConnectionsPlanner) -> Callable[[WordSet], bool]:
    """
    Return a policy function for the fixed first three guesses:
      ABCD, ABEF, ACFH
    followed by a random valid fourth guess.
    Since validate_policy expects deterministic win/loss, this helper is not
    directly used there. Instead, use expected_win_rate_fixed3_random4 below.
    """

    raise NotImplementedError("Use expected_win_rate_fixed3_random4 for this policy.")


def expected_win_rate_fixed3_random4(planner: ConnectionsPlanner) -> float:
    """
    Expected win rate for the static strategy:
      1. ABCD
      2. ABEF
      3. ACFH
    then choose uniformly at random among the remaining consistent possibilities.
    """

    g1 = frozenset("ABCD")
    g2 = frozenset("ABEF")
    g3 = frozenset("ACFH")

    total_expected_wins = 0.0

    for truth in planner.truths:
        r1 = planner.outcome(g1, truth)
        if r1 == "solve":
            total_expected_wins += 1.0
            continue

        r2 = planner.outcome(g2, truth)
        if r2 == "solve":
            total_expected_wins += 1.0
            continue

        r3 = planner.outcome(g3, truth)
        if r3 == "solve":
            total_expected_wins += 1.0
            continue

        consistent = []
        for candidate in planner.truths:
            if planner.outcome(g1, candidate) != r1:
                continue
            if planner.outcome(g2, candidate) != r2:
                continue
            if planner.outcome(g3, candidate) != r3:
                continue
            consistent.append(candidate)

        total_expected_wins += 1.0 / len(consistent)

    return total_expected_wins / len(planner.truths)