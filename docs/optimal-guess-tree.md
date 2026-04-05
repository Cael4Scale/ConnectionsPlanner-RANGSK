# Optimal Guess Tree

This document explains the core idea behind how the planner computes an optimal guess tree for the 8-word, 2-category Connections endgame.

## Problem Model

The planner assumes:

- There are exactly 8 distinct words.
- The hidden truth is a split into two groups of 4.
- A guess is any 4-word subset.
- A guess solves the puzzle if it matches either true group.
- A wrong guess produces one of two signals:
  - `one_away`: the guess overlaps the true group in 3 words or 1 word
  - `not_one_away`: the guess overlaps the true group in 2 words

Because each hidden solution is really an unlabeled split into two groups, the planner stores only one representative from each complementary pair. That reduces the search space from 70 raw 4-word subsets to 35 distinct hidden states.

## State Representation

The central object is a state:

```python
State = Tuple[WordSet, ...]
```

A state is the set of all hidden truths still consistent with everything learned so far.

At the start, the state contains every allowed hidden truth. After each guess, the observed feedback filters that state down to a smaller state.

That means the planner is not searching over board positions in the usual game-tree sense. It is searching over information states: each node represents what the player knows, not what the hidden answer is.

## Candidate Guesses

The planner precomputes all 35 possible 4-word guesses from the 8 input words. For every decision point, it considers every possible guess, even if that guess is not currently a surviving hidden truth.

That matters because a guess can be useful as an information probe even when it is not itself the most likely answer.

## Outcome Partitioning

For a fixed guess and a fixed state, each candidate truth falls into exactly one of three buckets:

- `solve`
- `one_away`
- `not_one_away`

So one guess partitions the current state into three branches.

In code, this is the purpose of `outcome()` and the inner loop in `best_probability()`: the planner simulates what feedback each hidden truth would generate, then groups truths by that feedback.

## Dynamic Programming Recurrence

The core method is `best_probability(state, guesses_left)`.

It answers one question:

"If the remaining consistent truths are `state` and there are `guesses_left` turns left, what is the highest achievable success probability, and what first guess attains it?"

The recurrence is:

1. Base cases:
   - If the state is empty, success is already certain for the purposes of the recurrence, so the value is `1.0`.
   - If no guesses remain, the value is `0.0`.
   - If exactly one hidden truth remains, the planner can guess it and succeed with probability `1.0`.
2. Recursive case:
   - Try every possible guess.
   - Count how many truths would be solved immediately.
   - Build the `one_away` and `not_one_away` successor states.
   - Recursively compute the best success rate from each successor state with one fewer guess.
   - Combine those results into the expected success rate for that guess.

For a guess `g` in a state with `n` candidate truths, the planner computes:

$$
P(g) = \frac{\text{solved} + |S_{one}| \cdot P(S_{one}) + |S_{not}| \cdot P(S_{not})}{n}
$$

where:

- `solved` is the number of truths solved immediately by `g`
- `S_one` is the successor state after `one_away`
- `S_not` is the successor state after `not_one_away`

The planner selects the guess with the highest value of $P(g)$.

This is a full expectimax-style search over the hidden truths, with the hidden truth treated as uniformly distributed over the currently consistent candidates.

## Why Memoization Matters

Different sequences of guesses and feedback can lead to the same remaining candidate set. Without memoization, the planner would recompute the same subtree many times.

The `@lru_cache` on `best_probability()` turns the search into dynamic programming:

- the key is `(state, guesses_left)`
- the value is the best achievable probability and the best first guess

This is the reason the brute-force search is practical for the 8-word endgame.

The `_canon_state()` helper is important here. It sorts and freezes the candidate truths so logically identical states map to the same cache key.

## Building the Tree

Once `best_probability()` knows the optimal action at every reachable state, `build_policy()` reconstructs the explicit decision tree.

Each `PolicyNode` stores:

- the optimal success probability from that node
- the guess to make at that node
- the child node for `one_away`
- the child node for `not_one_away`

This separation is useful:

- `best_probability()` solves the optimization problem
- `build_policy()` turns the cached answers into a readable policy tree

## What Makes the Tree Optimal

The tree is optimal under the assumptions of the model because at every reachable information state the planner checks every legal guess and keeps the one with the highest expected success probability.

There is no heuristic pruning and no greedy shortcut. The only simplifications are the modeling assumptions themselves:

- exactly 8 words
- exactly two groups of 4
- only the `solve`, `one_away`, and `not_one_away` outcomes
- uniform prior over the currently allowed hidden truths

Given those rules, the planner computes the globally optimal policy for the specified number of guesses.

## Constraints and Smaller Trees

The optional `truth_filter` reduces the initial set of allowed hidden truths before the search begins. That changes both:

- the probability distribution the planner optimizes against
- the shape of the optimal tree

For example, if you already know two letters must stay together, many hidden states disappear immediately, and the planner can often recommend a different first guess than it would in the unconstrained case.

## Summary

The core idea is simple:

- represent knowledge as a set of still-possible hidden truths
- simulate every possible guess against every possible truth
- partition the state by feedback
- recursively compute the best continuation from each branch
- memoize repeated states
- rebuild the resulting optimal policy as a tree

So the planner is best understood as a dynamic-programming search over information states, not just as a brute-force enumeration of guesses.