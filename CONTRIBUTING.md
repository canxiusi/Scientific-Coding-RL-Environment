# Adding a repository task

Pin the upstream Git commit and retain the original notices. Record provenance and the source fingerprint, then provide a complete workspace recipe, instruction, reference patch, partial patch and behavioral checks. Test the repository's actual production APIs. Keep the solution and verifier outside the agent build context.

Run the three Docker controls and the Harbor oracle and nop controls in [the guide](harness/README.md). Review unexpected differences, dependency failures and skipped checks before recording results. Keep the published results small and free of machine-specific paths. Release validation is manual.
