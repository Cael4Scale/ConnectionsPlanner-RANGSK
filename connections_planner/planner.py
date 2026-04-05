from __future__ import annotations

import itertools
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, FrozenSet, Iterable, Optional, Sequence, Tuple


WordSet = FrozenSet[str]
State = Tuple[WordSet, ...]


@dataclass(frozen=True)
class PolicyNode:
    success_probability: float
    guess: Optional[WordSet]
    one_away: Optional["PolicyNode"] = None
    not_one_away: Optional["PolicyNode"] = None


class ConnectionsPlanner:
    """
    Brute-force optimizer for the 8-word / 2-category Connections endgame.

    Assumptions:
    - There are exactly 8 distinct words.
    - The hidden truth is a split into two groups of 4.
    - A guess is any 4-word subset.
    - Feedback on a miss is:
        * "one_away" if the guess is 3-1 relative to a true group
        * "not_one_away" if the guess is 2-2
    - Guessing either true group counts as a solve.

    The planner can:
    - compute the optimal success probability within N total guesses
    - produce an optimal policy tree
    - validate a concrete policy
    - handle arbitrary constraints by filtering the hidden truth set
    """

    def __init__(
        self,
        words: Sequence[str],
        total_guesses: int = 4,
        truth_filter: Optional[Callable[[WordSet], bool]] = None,
    ) -> None:
        if len(words) != 8:
            raise ValueError("Exactly 8 words are required.")
        if len(set(words)) != 8:
            raise ValueError("Words must be distinct.")
        if total_guesses <= 0:
            raise ValueError("total_guesses must be positive.")

        self.words = tuple(words)
        self.word_set = frozenset(self.words)
        self.total_guesses = total_guesses

        self.all_guesses: Tuple[WordSet, ...] = tuple(
            frozenset(combination) for combination in itertools.combinations(self.words, 4)
        )

        first = self.words[0]
        truths = [guess for guess in self.all_guesses if first in guess]

        if truth_filter is not None:
            truths = [truth for truth in truths if truth_filter(truth)]

        self.truths: Tuple[WordSet, ...] = tuple(sorted(truths, key=self._sort_key))
        self.initial_state: State = self._canon_state(self.truths)

        if not self.truths:
            raise ValueError("No valid hidden states remain after applying constraints.")

    def _sort_key(self, word_set: WordSet) -> Tuple[str, ...]:
        return tuple(sorted(word_set))

    def _canon_state(self, candidates: Iterable[WordSet]) -> State:
        return tuple(sorted((frozenset(candidate) for candidate in candidates), key=self._sort_key))

    def outcome(self, guess: WordSet, truth: WordSet) -> str:
        if guess == truth or guess == (self.word_set - truth):
            return "solve"

        overlap = len(guess & truth)
        if overlap in (1, 3):
            return "one_away"
        if overlap == 2:
            return "not_one_away"

        raise RuntimeError(f"Unexpected overlap {overlap}")

    @lru_cache(maxsize=None)
    def best_probability(self, state: State, guesses_left: int) -> Tuple[float, Optional[WordSet]]:
        candidates = set(state)
        num_candidates = len(candidates)

        if num_candidates == 0:
            return 1.0, None

        if guesses_left <= 0:
            return 0.0, None

        if num_candidates == 1:
            only = next(iter(candidates))
            return 1.0, only

        best_p = -1.0
        best_guess = None

        for guess in self.all_guesses:
            solved = 0
            one_candidates = []
            not_candidates = []

            for truth in candidates:
                result = self.outcome(guess, truth)
                if result == "solve":
                    solved += 1
                elif result == "one_away":
                    one_candidates.append(truth)
                elif result == "not_one_away":
                    not_candidates.append(truth)
                else:
                    raise RuntimeError(f"Unexpected outcome {result}")

            p_one, _ = self.best_probability(self._canon_state(one_candidates), guesses_left - 1)
            p_not, _ = self.best_probability(self._canon_state(not_candidates), guesses_left - 1)

            total_success = solved
            total_success += len(one_candidates) * p_one
            total_success += len(not_candidates) * p_not

            probability = total_success / num_candidates

            if probability > best_p:
                best_p = probability
                best_guess = guess

        return best_p, best_guess

    @lru_cache(maxsize=None)
    def build_policy(self, state: State, guesses_left: int) -> PolicyNode:
        probability, guess = self.best_probability(state, guesses_left)

        if guess is None or guesses_left <= 0:
            return PolicyNode(success_probability=probability, guess=guess)

        candidates = set(state)
        if len(candidates) <= 1:
            return PolicyNode(success_probability=probability, guess=guess)

        one_candidates = []
        not_candidates = []

        for truth in candidates:
            result = self.outcome(guess, truth)
            if result == "solve":
                continue
            if result == "one_away":
                one_candidates.append(truth)
            elif result == "not_one_away":
                not_candidates.append(truth)

        return PolicyNode(
            success_probability=probability,
            guess=guess,
            one_away=self.build_policy(self._canon_state(one_candidates), guesses_left - 1),
            not_one_away=self.build_policy(self._canon_state(not_candidates), guesses_left - 1),
        )

    def print_policy(self, node: Optional[PolicyNode] = None, depth: int = 0) -> None:
        if node is None:
            node = self.build_policy(self.initial_state, self.total_guesses)

        indent = "  " * depth

        if node.guess is None:
            print(f"{indent}[no guess] success_probability={node.success_probability:.6f}")
            return

        guess_str = "".join(sorted(node.guess))
        print(
            f"{indent}Guess {depth + 1}: {guess_str}   "
            f"(success_probability={node.success_probability:.6f})"
        )

        if node.one_away is not None:
            print(f"{indent}If ONE:")
            self.print_policy(node.one_away, depth + 1)

        if node.not_one_away is not None:
            print(f"{indent}If NOT:")
            self.print_policy(node.not_one_away, depth + 1)

    def validate_policy(self, policy_func: Callable[[WordSet], bool]) -> Tuple[int, int, float]:
        wins = sum(1 for truth in self.truths if policy_func(truth))
        total = len(self.truths)
        return wins, total, wins / total

    def interactive(self) -> None:
        state = self.initial_state
        guesses_left = self.total_guesses

        print(f"Words: {' '.join(self.words)}")
        print(f"Valid hidden states: {len(self.truths)}")
        probability, _ = self.best_probability(state, guesses_left)
        print(f"Optimal success probability: {probability:.6f}")
        print()

        while guesses_left > 0:
            probability, guess = self.best_probability(state, guesses_left)
            if guess is None:
                print("No useful guess remains.")
                return

            guess_str = "".join(sorted(guess))
            print(f"Guesses left: {guesses_left}")
            print(f"Recommended guess: {guess_str}")
            print(f"Success probability from here: {probability:.6f}")

            response = input("Enter result [solve / one / not / quit]: ").strip().lower()
            if response in {"quit", "q", "exit"}:
                return
            if response == "solve":
                print("Solved.")
                return
            if response not in {"one", "not"}:
                print("Please enter solve, one, not, or quit.\n")
                continue

            next_candidates = []
            for truth in state:
                result = self.outcome(guess, truth)
                if response == "one" and result == "one_away":
                    next_candidates.append(truth)
                elif response == "not" and result == "not_one_away":
                    next_candidates.append(truth)

            state = self._canon_state(next_candidates)
            guesses_left -= 1
            print()

        print("Out of guesses.")

    def list_truths(self) -> None:
        print(f"{len(self.truths)} possible hidden groups:")
        for truth in self.truths:
            print("  " + "".join(sorted(truth)))