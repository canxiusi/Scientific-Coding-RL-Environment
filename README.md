# Scientific Coding RL Environment

[简体中文](README.zh.md) · [Run the tasks](harness/README.md) · [Catalog](catalog.json) · [Results](results/validated/docker-controls.json) · [Data card](DATASHEET.md)

Seven repository repair environments for reinforcement learning with verifiable rewards. Each agent starts in the full source tree of a pinned upstream revision. A separate verifier exercises the submitted library or compiles the submitted CBMC code and runs SAT and SMT checks.

## Verify a source release

    python3 harness/check_release.py

This offline check validates the file manifest and [recorded results](results/validated/README.md) for 21 Docker controls and 14 Harbor trials. The following commands rebuild and run the actual tasks.

## RL interaction and reward

![RLVR workflow with a repository workspace, actions and observations, independent verification and terminal reward. Dashed arrows indicate future training integration.](docs/assets/rl-environment.en.svg)

An external rollout runner supplies the agent and its tool interface. Each attempt starts from the pinned repository state. The agent reads files, edits code and runs commands or local tests. Tool outputs become observations for the next action. At completion, the designated production subtree goes to an independent verifier. The terminal reward is the fraction of checks passed, returned as `reward.json.functional`.

The dashed loop describes future trainer integration. GRPO, SFT, trajectory collection and policy updates are not implemented. Infrastructure failures must be recorded separately from unsuccessful candidate code. See [training integration](docs/TRAINING.md).

## Install executable tasks

The code release contains the harness, catalog and public results. The matching HF dataset contains seven complete task archives, including the pinned source tree, solution and verifier. From the code root, install one task or omit the domain for all seven.

    python3 harness/install_tasks.py --domain physics --dataset-dir ../Hugging-Face-Datasets/task-index

The local draft is pinned by [dataset-requirement.json](dataset-requirement.json). Its digest authenticates the expected manifest relative to this code release. The installer checks archive hashes, task files and workspace fingerprints. Existing locally edited workspaces are preserved. See the [execution guide](harness/README.md).

## Historical model results

Four original tasks have Opus sessions with recorded upstream test outcomes. We also replayed archived code changes for those task IDs against the 0.2.0 checks.

| Domain | Checks passed by archived patch | Functional |
| --- | ---: | ---: |
| chemistry | 19/21 | 0.905 |
| biology | 22/22 | 1.000 |
| cad | 9/9 | 1.000 |
| physics | 2/27 | 0.074 |

See [historical evidence and replay method](results/historical/README.md) for the original test scopes, archive provenance and limits. Mathematics, earth science and robotics have environment controls only. Fresh 0.2.0 rollouts and matched Qwen trials remain unmeasured.

## Release 0.2.0 controls

| Domain | Task | Files | Checks | Initial | Partial | Reference |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| mathematics | cbmc | 26,908 | 81 | 0.494 | 0.691 | 1.000 |
| chemistry | pymatgen | 2,598 | 21 | 0.524 | 0.905 | 1.000 |
| biology | scanpy | 639 | 22 | 0.364 | 0.727 | 1.000 |
| earth-science | flopy | 4,023 | 6 | 0.000 | 0.500 | 1.000 |
| cad | build123d | 708 | 9 | 0.111 | 0.333 | 1.000 |
| robotics | python-control | 338 | 38 | 0.105 | 0.947 | 1.000 |
| physics | tidy3d | 695 | 27 | 0.000 | 0.926 | 1.000 |

These scores come from known patches in offline Docker containers. Within a task, every executable check has equal weight. The partial controls deliberately leave part of the defect unresolved. The public controls measure environment behavior. This release includes no CI workflows.

[Scope](docs/SCOPE.md) describes the adapted specifications and limits. [Training integration](docs/TRAINING.md) documents the future collector interface. [NOTICE](NOTICE) covers upstream code, patches and acknowledgements. This product includes software developed by Daniel Kroening, Edmund Clarke, Computer Science Department, University of Oxford, Computer Science Department, Carnegie Mellon University.

## Release materials

[Task catalog](catalog.json) · [Reward rules](rubrics/README.md) · [Manual review](REVIEWING.md) · [Worker isolation](SECURITY.md) · [Licenses and pending Tidy3D review](LICENSES.md)
