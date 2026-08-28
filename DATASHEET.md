# Scientific coding environments · 0.2.0

The release contains seven software repair tasks, one per domain. They come from historical issues in seven open-source projects. For each task, provenance.json identifies its original task ID, Git repository, base revision and reference fix sources. The English instructions translate the observable requirements into a reproducible contract. Reference patches include upstream changes and local corrections. See [scope](docs/SCOPE.md) for coverage.

The source snapshots contain 35,909 files and links. Git history and external submodules are outside the export. The HF dataset archives contain the full verified workspaces. The GitHub code distribution pins the dataset manifest and installs those archives on demand. The release includes selected upstream build inputs, test code and patches with the associated [license files](licenses). No private customer documents, teacher sessions, model weights or access tokens are required.

The release is intended for testing RLVR integration and studying repository repair. Checks and reference solutions are public. No held-out split or decontamination study is provided. Different environments have different numbers of equally weighted checks. A high reward only establishes the behavior covered by that contract.

The Docker controls run in separate containers with networking disabled during scoring. Harbor runs with the local provider's standard networking. Scoring checks need no language model or hosted simulator. The agent and verifier have separate filesystems, and the test process runs as an unprivileged user. Public tests run in the same interpreter as the submitted Python modules. A deliberately adversarial submission could interfere with that interpreter. Use isolated workers and independent evaluation for untrusted submissions.

The reported runs used Docker Linux arm64 and Python 3.12 on Apple Silicon. Python dependency snapshots are recorded in each Python task's validation directory. The base image tag and some pip constraints float. A fresh build can resolve different versions.
