from __future__ import annotations

from typing import Optional

from .constraints import and_filters, apart, together
from .planner import ConnectionsPlanner, WordSet
from .strategies import expected_win_rate_fixed3_random4


def format_guess(guess: Optional[WordSet]) -> str:
    if guess is None:
        raise RuntimeError("Expected a guess, but no guess was available.")

    return "".join(sorted(guess))


def main() -> None:
    words = list("ABCDEFGH")

    print("=== Unconstrained ===")
    planner = ConnectionsPlanner(words, total_guesses=4)
    probability, first_guess = planner.best_probability(planner.initial_state, planner.total_guesses)
    print(f"Possible hidden states: {len(planner.truths)}")
    print(
        f"Optimal success probability: {probability:.6f} "
        f"({round(probability * len(planner.truths))}/{len(planner.truths)})"
    )
    print(f"Recommended first guess: {format_guess(first_guess)}")
    print()
    planner.print_policy()
    print()

    static_rate = expected_win_rate_fixed3_random4(planner)
    print(f"Static ABCD, ABEF, ACFH + random valid 4th guess: {static_rate:.6f}")
    print()

    print("=== Constraint: A and E are apart ===")
    planner_ae_apart = ConnectionsPlanner(
        words,
        total_guesses=4,
        truth_filter=apart("A", "E"),
    )
    probability, first_guess = planner_ae_apart.best_probability(
        planner_ae_apart.initial_state,
        planner_ae_apart.total_guesses,
    )
    print(f"Possible hidden states: {len(planner_ae_apart.truths)}")
    print(f"Optimal success probability: {probability:.6f}")
    print(f"Recommended first guess: {format_guess(first_guess)}")
    print()
    planner_ae_apart.print_policy()
    print()

    print("=== Constraint: A and B are together ===")
    planner_ab_together = ConnectionsPlanner(
        words,
        total_guesses=4,
        truth_filter=together("A", "B"),
    )
    probability, first_guess = planner_ab_together.best_probability(
        planner_ab_together.initial_state,
        planner_ab_together.total_guesses,
    )
    print(f"Possible hidden states: {len(planner_ab_together.truths)}")
    print(f"Optimal success probability: {probability:.6f}")
    print(f"Recommended first guess: {format_guess(first_guess)}")
    print()
    planner_ab_together.print_policy()
    print()

    print("=== Constraints: A and B together, A and E apart ===")
    planner_both = ConnectionsPlanner(
        words,
        total_guesses=4,
        truth_filter=and_filters(
            together("A", "B"),
            apart("A", "E"),
        ),
    )
    probability, first_guess = planner_both.best_probability(
        planner_both.initial_state,
        planner_both.total_guesses,
    )
    print(f"Possible hidden states: {len(planner_both.truths)}")
    print(f"Optimal success probability: {probability:.6f}")
    print(f"Recommended first guess: {format_guess(first_guess)}")
    planner_both.print_policy()

if __name__ == "__main__":
    main()