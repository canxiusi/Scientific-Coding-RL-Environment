# Running an episode

Python 3.12+, Git and tar prepare the sources. Executing the verifier additionally requires a Linux Docker engine. The Harbor controls were run with Harbor 0.24.0. Start with a single task. A full run downloads substantial scientific packages and compiles over a thousand C++ objects. Build serially on space-constrained machines.

## Install task packages

    python3 harness/install_tasks.py --dataset-dir ../Hugging-Face-Datasets/task-index --domain physics

Use Python 3.12+ and the dataset snapshot matching dataset-requirement.json. Omit --domain to install all seven. Each archive contains the complete pinned workspace. A repeated install verifies existing source and task files and preserves local edits. Use a fresh working copy for agent attempts. The code manifest and historical control records can be checked before installing any task. After installation, check_release.py also checks the installed task configuration.

## Score source changes

    python3 harness/evaluate.py --task physics --output results/local/controls-01
    python3 harness/evaluate.py --task physics --workspace /path/to/edited-tidy3d --output results/local/attempt-01

The first command reconstructs the original, partial and reference submissions from the production tree and files touched by their patches. Omit --task to test every prepared repository. The second accepts a full repository root after editing. Use a fresh output directory. The command builds a verifier, attaches the submitted workspace read-only, and runs without network. Scores and per-case results are stored in reward.json and details.json. A failed build or a nonzero host command must be treated as an environment error even if no episode.json could be written.

A Python verifier copies the submitted package to a clean working directory, excludes submitted binaries and uses a trusted pytest entry point. The chemistry image compiles the baseline Cython extensions. Only the Python package is submitted. The SAT verifier compiles changes to C++ sources and headers against a prebuilt CBMC tree and an independent contract. Unit tests in the submitted workspace cannot replace the verifier tests.

## Optional Harbor integration

    python3 harness/validate_harbor.py physics
    python3 harness/validate_harbor.py mathematics
    harbor run -p tasks/physics/gaussian-spectral-band -a oracle -o results/local/harbor

The validation command runs oracle and nop in sequence. It checks trial exceptions and compares each reward with the offline record. No domain means all seven. For a model rollout, replace oracle with the desired Harbor agent and supply its model configuration. Supply credentials via the agent provider outside the task.

For a manual math run, first build the shared baseline from the repository root.

    docker build -t scirl-cbmc:base -f tasks/mathematics/finite-bit-cardinality/environment/Base.Dockerfile tasks/mathematics/finite-bit-cardinality/environment

Both math containers use that local image. With a verified baseline already built, pass --reuse-cbmc to validate_harbor.py. Rebuild after changing the baseline. The Harbor agent sees /app and can use the upstream tests. The task artifact transfers the production subtree into a separate verifier. The Harbor Docker provider uses public networking. Its grading code requires no remote service.

## Check a downloaded release offline

    python3 harness/check_release.py

Run this before editing the release. It checks the file digests, shared grader copies, provenance, recorded case counts and scores for the Docker and Harbor controls. It reads the shipped evidence without starting a container. Source trees have separate fingerprints checked by workspaces.py. The manifest detects accidental changes and has no external signature.

The code ZIP contains the harness, documentation and results. Task definitions, build inputs, workspaces and patches are distributed in the companion dataset. The seven upstream exports add about 1.38 GB of file content. Docker layers, build caches, temporary copies and C++ compilation need additional disk space. On a laptop, check available space before a run and prepare one domain at a time. The offline reward command uses a network-disabled container. The Harbor provider configuration allows networking, so use a dedicated worker for model-generated code.
