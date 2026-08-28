# Functional rewards

The reward for a valid run is the number of passed checks divided by the task's fixed check count. Each Python test parameterization counts once. CBMC uses truth-table groups, symbolic equivalence groups and a zero-width case. The [scope table](../docs/SCOPE.md) describes the behavior and limits. The full list of case names and pass flags is stored per task and variant in [validated results](../results/validated/README.md).

The verifier grades the submitted production subtree. Changes to documentation, reports or submitted tests do not add points. A missing submission, an unsuccessful candidate build, a failed import or an incomplete test report can return zero with a candidate_error. A host or infrastructure failure makes the episode unusable. Inspect failures before including them in a training batch.

Compare rewards within a task. The control called partial is an example of a real incomplete repair. It receives the fraction of checks it satisfies, with no fixed partial-credit bonus.
