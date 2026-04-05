from __future__ import annotations

import unittest

from connections_planner import (
    ConnectionsPlanner,
    and_filters,
    apart,
    expected_win_rate_fixed3_random4,
    together,
)


class ConnectionsPlannerTests(unittest.TestCase):
    def test_unconstrained_state_count(self) -> None:
        planner = ConnectionsPlanner(list("ABCDEFGH"))

        self.assertEqual(len(planner.truths), 35)
        self.assertEqual(planner.initial_state, planner.truths)

    def test_outcome_categories(self) -> None:
        planner = ConnectionsPlanner(list("ABCDEFGH"))
        truth = frozenset("ABCD")

        self.assertEqual(planner.outcome(frozenset("ABCD"), truth), "solve")
        self.assertEqual(planner.outcome(frozenset("ABCE"), truth), "one_away")
        self.assertEqual(planner.outcome(frozenset("ABEF"), truth), "not_one_away")

    def test_constraint_helpers_filter_truths(self) -> None:
        planner = ConnectionsPlanner(
            list("ABCDEFGH"),
            truth_filter=and_filters(together("A", "B"), apart("A", "E")),
        )

        self.assertGreater(len(planner.truths), 0)
        self.assertLess(len(planner.truths), 35)
        self.assertTrue(all(("A" in truth) == ("B" in truth) for truth in planner.truths))
        self.assertTrue(all(("A" in truth) != ("E" in truth) for truth in planner.truths))

    def test_best_probability_returns_valid_result(self) -> None:
        planner = ConnectionsPlanner(list("ABCDEFGH"), total_guesses=4)

        probability, guess = planner.best_probability(planner.initial_state, planner.total_guesses)

        self.assertGreaterEqual(probability, 0.0)
        self.assertLessEqual(probability, 1.0)
        self.assertIsNotNone(guess)
        self.assertEqual(len(guess), 4)

    def test_fixed_strategy_expected_rate_is_bounded(self) -> None:
        planner = ConnectionsPlanner(list("ABCDEFGH"), total_guesses=4)

        rate = expected_win_rate_fixed3_random4(planner)

        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 1.0)


if __name__ == "__main__":
    unittest.main()