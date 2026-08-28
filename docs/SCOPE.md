# Repository tasks in 0.2.0

Each workspace is the complete git archive of the revision recorded in provenance.json. SHA-256 covers relative paths, contents, executable flags and symlink targets. External submodules are separate repositories and remain unexpanded. The task instructions set the scored contract for this release.

| Repository | Scored behavior | Limits |
| --- | --- | --- |
| CBMC | 32 truth tables, 48 symbolic equivalences across direct SAT, lowered SAT and SMT2/Z3, one empty-width group | Original CMake configuration and existing translation units. The empty vector stays internal. |
| pymatgen | Reciprocal geometry and parallelism, X-ray and neutron supercell invariants, phase batching | Counts phase operations on a controlled input. No general runtime or peak RSS claim. |
| Scanpy | Sparse and dense masked statistics, missing groups, weighted modularity, Wilcoxon thread setting and restoration, degenerate HVG batches | Synthetic inputs. Native failures in degenerate fits are isolated. No donor downloads. |
| FloPy | DIS/DISV and legacy grids, screen intersections, anisotropic conductivity, error handling, pumping conservation | Model objects with deterministic heads. No external MODFLOW run. |
| build123d | Real OpenCascade solids, rigid and revolute joints, rotation, alignment, ownership, mating, volume | Covers the original joint issue. Later interactive extensions are outside this task. |
| python-control | Sampled transfer function coefficients, near-zero roots, signs, conjugate pairs, signal names and feedback | SciPy backend. No Slycot matrix or physical controller deployment. |
| Tidy3D | Time-domain FFT, analytic amplitude crossings, peak, legacy API, monitor and RF behavior, mode interpolation, weak-edge warning | Chooses a backward-compatible sigma API. No cloud simulations. |

The submitted production tree is the artifact specified in task.toml. The agent can inspect and test the entire repository. The verifier uses its own checks. Suggested regression additions and written explanations receive no separate reward. The validation results concern these release contracts. The complete upstream test suites have not been run.
