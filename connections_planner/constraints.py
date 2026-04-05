from __future__ import annotations

from typing import Callable

from .planner import WordSet


def together(*letters: str) -> Callable[[WordSet], bool]:
    """Return a filter requiring all listed letters to be in the same hidden group."""

    letter_set = set(letters)

    def matches(truth: WordSet) -> bool:
        in_truth = [letter in truth for letter in letter_set]
        return all(in_truth) or not any(in_truth)

    return matches


def apart(a: str, b: str) -> Callable[[WordSet], bool]:
    """Return a filter requiring a and b to be in different hidden groups."""

    def matches(truth: WordSet) -> bool:
        return (a in truth) != (b in truth)

    return matches


def and_filters(*filters: Callable[[WordSet], bool]) -> Callable[[WordSet], bool]:
    def matches(truth: WordSet) -> bool:
        return all(predicate(truth) for predicate in filters)

    return matches