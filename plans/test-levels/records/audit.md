# Audit record

base-commit: bbf613714fa224a732c8d1afb523f39d7d7ad15d
python-version: 3.12.3
suite-command: bash scripts/test_docker.sh
id-format: unittest-verbose
runs: 3
ci-command: context.yml: python3 scripts/check_context.py
ci-command: context.yml: python3 scripts/plan_preflight.py --all
ci-command: context.yml: python3 scripts/secret_guard.py --tracked
ci-command: context.yml: python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"
ci-command: context.yml: python3 scripts/secret_guard.py --tracked
ci-command: context.yml: python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"
ci-command: context.yml: python3 scripts/check_context.py
ci-command: context.yml: bash scripts/test_docker.sh
run-1-seconds: 27.5
run-1-exit: 0
run-1-ids: 35
run-1-id-hash: f461e8ae78a0233e
run-2-seconds: 19.8
run-2-exit: 0
run-2-ids: 35
run-2-id-hash: f461e8ae78a0233e
run-3-seconds: 19.8
run-3-exit: 0
run-3-ids: 35
run-3-id-hash: f461e8ae78a0233e
report-split: no
median-seconds: 19.8
ids-equal: yes
result: pass

## Notes

- Tests that hosted CI does not run: none. The hosted job runs `bash scripts/test_docker.sh`, which runs all 35 tests.
- Commands that could not run on the host: `docker ...` called directly was refused by the agent allowlist. The suite ran through `bash scripts/test_docker.sh`, so no command was missing.
- Host-side command without Docker: `python3 -m unittest discover -s tests`. It ran 35 tests, all passed, in 4.9 seconds (one run, not part of the audit). It skips the Docker image build and the `check_context.py` call in the image `CMD`.
