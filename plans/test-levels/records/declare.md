---
gist: "Read me when: you need the proof that the test levels of this repository are declared, checked and fresh."
---

# Declare record

head-checked: 5946811ab44b0de6f88572d50132cf4afca1838f
runner-commit: b727890b4fd45d8e86e7cf645539570f68dc0436
validator: ok
full-level: passed
ids-equal-to-audit: yes
verdict: fresh
regression: python3 -m unittest discover -s tests (5.4 seconds, 35 tests, no Docker)

## Notes

- The validator printed `levels: ok test-levels.toml`.
- The full check ran four commands in 35.5 seconds and ended with `CHECK PASSED: full`. The Docker suite took 33.9 seconds of it.
- The IDs of the check equal the IDs of the audit: 35 and 35.
- The report was clean (`report-split: no`), so `scripts/test_docker.sh` is unchanged.
- `tests/test_levels_parity.py` is a plain script, not a unittest case. It adds no test ID, and `unittest discover` in the image does not run it. The image does not hold `test-levels.toml`.
- Known differences between the workflow and the full level: the repeated `secret_guard.py --tracked` is listed once, and `secret_guard.py --range` is in `ci_only`.
- Skipped: hosted CI on the exact head. Reason: no push is allowed here. Remaining risk: a hosted job can differ from the host. Next check: read the required jobs of the pull request on the final head.
