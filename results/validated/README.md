# Control results for 0.2.0

[Docker](docker-controls.json) lists seven tasks, their source revisions and the rewards for three submitted trees per task. The original tree is the historical starting point. The partial and reference trees use validation/partial.patch and solution/fix.patch respectively. Each variant has a reward.json, per-case details.json and episode.json. There are 204 equally weighted checks across the seven tasks for each variant. Each task computes its own fraction of passed checks.

[Harbor](harbor-controls.json) records the final successful oracle and nop trials for each domain with Harbor 0.24.0. Oracle applies the reference patch in the agent container. Nop leaves the tree unchanged. Harbor transfers the production artifact to a separate verifier. Both rewards must match their corresponding Docker controls. An interrupted Docker session required retries. Infrastructure failures are excluded from these scores. Local trial logs with machine-specific paths are omitted.

Run the following command from the release root to recompute all stored fractions, compare check names, confirm the ordering of rewards, and check consistency between Docker and Harbor.

    python3 harness/check_release.py

See the [run guide](../../harness/README.md) for fresh trials. These controls test the task contracts. They provide no model performance estimates.
