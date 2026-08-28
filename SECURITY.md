# Running generated submissions

Use disposable workers without personal files, production credentials or access to other services. Run one submission per fresh environment. The standalone scoring command disables networking. Harbor Docker uses public networking. Configure worker isolation before using a model or other untrusted source.

The verifier receives the submitted production tree and executes code from it. Evaluation code and solutions are public. A submission can be tailored to visible test cases or interfere with its own test process. Review unexpected scores and validate research conclusions against independent cases. Discard infrastructure failures from training. Keep raw logs local and review them before sharing.

Report operational problems privately to the deployment operator with the task ID, release, relevant command and a minimal example. Remove account identifiers, environment data and private source from the report.
