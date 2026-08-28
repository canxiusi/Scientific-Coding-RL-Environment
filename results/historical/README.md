# Historical agent runs

Four original Frontier-Bench tasks have a matched historical Opus session with a recorded test summary. Each row below represents one selected run. Counts describe the test command recorded inside that session. Physics covers test_components. Chemistry uses an archived run 2. Repeated printouts of the same report count once. Runs were matched by original task ID. Prompts, tests and runtime can differ from the adapted 0.2.0 environments.

| Original task | Model | Passed | Skipped | Expected failures |
| --- | --- | ---: | ---: | ---: |
| sci-chemistry-0002 | claude-opus-5 | 545 | 22 | 2 |
| sci-biology-0002 | claude-opus-5 | 1773 | 995 | 37 |
| hw-cad-0005 | claude-opus-5 | 2252 | 3 | 0 |
| sci-physics-0004 | claude-opus-5 | 1454 | 40 | 0 |

The source model field and a tool-returned test summary were checked for every row. [The machine-readable records](model-runs.json) identify each source by SHA-256 and one-based JSONL line. Source sessions remain private. The table describes observed tests from the original attempts, including any tests selected or added by the agent. It does not measure independent correctness, a task success rate or performance on unseen tasks.

Mathematics, earth science and robotics have no verified solving-model result in this report. Fresh 0.2.0 rollout rewards are unmeasured for all seven. No comparable Qwen run was located. The [Docker and Harbor controls](../validated/README.md) separately establish how the 0.2.0 verifier scores unchanged, partial and reference code. Judge-model reviews of reference solutions do not count as agent runs.

## Archived code graded with the 0.2.0 checks

| Domain | Passed / total | Functional |
| --- | ---: | ---: |
| chemistry | 19/21 | 0.905 |
| biology | 22/22 | 1.000 |
| cad | 9/9 | 1.000 |
| physics | 2/27 | 0.074 |

For each original task ID we retrieved its archived model-output diff, selected changes to the production subtree and applied them to a fresh copy of the pinned source. Chemistry uses the archived run-2 diff. The machine-readable report records the original and selected patch digests, dependency versions and every case result. The task ID associates a patch with a historical task. The source collection does not provide a signed session-to-patch mapping.

Replays used CPython 3.12 on Apple Silicon with isolated processes and networking disabled. The release test file ran against the submitted source. Scanpy's subprocess paths were redirected to the local copy. Chemistry used baseline Cython extensions. In each environment, unchanged and reference submissions matched every case in the recorded Linux Docker controls. These are retrospective evaluations of saved code. The agent originally saw a historical prompt and runtime. A fresh attempt under the current prompt may produce different code.

To compare a retained submission with the standard Docker verifier, install the task, apply its production diff to a fresh workspace, then use python3 harness/evaluate.py --task DOMAIN --workspace PATH --output NEW_DIRECTORY. Public results contain aggregate measurements and case flags. Raw customer sessions and model-output diffs stay local.
