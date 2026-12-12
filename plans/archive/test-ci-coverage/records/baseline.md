# Baseline: GPX test and CI coverage

## Identity and environment

Baseline commit: `471b669053ab80bd40685cb7494aca071f3e0ab9` on `master`. The plan worktree uses that tree. Native runner: Linux 6.6.87.2 WSL2 x86_64, Python 3.12.3. The Dockerfile uses `python:3.12-slim-bookworm`, installs Git and creates user `tester`; its network-disabled, read-only run uses a writable `/tmp`. The controls pin is `deterministic-controls` commit `3a2e9f3d95136958c54f73c831e84b971fc9a054`; `requirements.txt` has no external dependencies. Actions uses `ubuntu-latest` and checkout commit `11d5960a326750d5838078e36cf38b85af677262`. Runtime logs and measurements are outside Git in the execution scratch directory.

## Native inventory and timing

From the worktree, alternate these commands three times with `PYTHONDONTWRITEBYTECODE=1` and `/usr/bin/time`, same synthetic inputs each time:

```sh
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s tests -p test_cli.py -v
```

Full wall seconds: 5.03, 5.05, 5.11 with bytecode writes disabled. Earlier full-suite wall seconds with default bytecode settings were 5.21, 5.24, 5.17. All six runs passed 35 tests. CLI wall seconds: 0.06, 0.06, 0.06; two passed each time. These are warm native runs; no dependency installation is required for these tests. The difference includes protected preflight and secret-guard tests and their subprocesses. It is not an optimization target for this step. There are no reported skips or subtests in these runs. The complete stable IDs from verbose discovery follow:

```text
test_cli.CliTest.test_directory
test_cli.CliTest.test_explicit_file
test_plan_preflight.GraphTests.test_ancestor_of_only_one_member_cannot_witness_a_conflict
test_plan_preflight.GraphTests.test_block_inline_and_quoted_values_parse_the_same
test_plan_preflight.GraphTests.test_dependency_cycle_gets_a_diagnostic
test_plan_preflight.GraphTests.test_done_or_unknown_dependencies_do_not_connect_live_steps
test_plan_preflight.GraphTests.test_segment_overlap
test_plan_preflight.GraphTests.test_transitively_ordered_pairs_are_ignored
test_plan_preflight.PreflightCliTests.test_all_checks_only_active_folders_with_steps
test_plan_preflight.PreflightCliTests.test_bad_input_exits_two
test_plan_preflight.PreflightCliTests.test_clean_and_done_fixtures_pass
test_plan_preflight.PreflightCliTests.test_lane_fails_with_gate_of_independent_step
test_plan_preflight.PreflightCliTests.test_note_is_counted_but_visible_only_on_request
test_plan_preflight.PreflightCliTests.test_overlap_fails_with_gate_of_one_member
test_secret_guard.TestExceptions.test_allow_entry_needs_reason
test_secret_guard.TestExceptions.test_fingerprint_allow
test_secret_guard.TestExceptions.test_inline_allow_needs_reason
test_secret_guard.TestFiles.test_binary_file
test_secret_guard.TestFiles.test_forbidden_names
test_secret_guard.TestFiles.test_large_file
test_secret_guard.TestFiles.test_npmrc_with_token
test_secret_guard.TestFiles.test_unreadable_file
test_secret_guard.TestModes.test_bad_range_and_not_a_repo
test_secret_guard.TestModes.test_history
test_secret_guard.TestModes.test_new_ref
test_secret_guard.TestModes.test_range_added_and_removed
test_secret_guard.TestModes.test_range_forbidden_file_and_spaces
test_secret_guard.TestModes.test_staged
test_secret_guard.TestModes.test_tracked
test_secret_guard.TestRedaction.test_secret_never_printed
test_secret_guard.TestRules.test_each_rule
test_secret_guard.TestRules.test_generic_formats
test_secret_guard.TestRules.test_generic_needs_length_and_entropy
test_secret_guard.TestRules.test_placeholders
test_secret_guard.TestRules.test_private_key_kinds
```

## Synthetic CLI trace and candidates

Each `CliTest.setUp` creates a temporary directory and writes both tracked synthetic GPX strings. Each case starts one external Python CLI process and checks exit code, CSV header and its rows. The explicit-file case parses the route once. The directory case writes a non-GPX file, discovers the directory, filters extensions case-insensitively and parses one route and one track. Across the suite: four GPX fixture writes, two child processes, one directory listing and three XML parses. No personal track file is used. The directory assertion uses `assertCountEqual`, so it does not assert row order. Both cases compare all CSV columns; repeated header and exit assertions operate at separate process and input boundaries and must remain. The two route row assertions share expected data but validate separate CLI paths. No duplicate should be removed merely because expected values match.

A scratch startup probe ran `sys.executable -c 'pass'` 50 times per group in a temporary working directory. It used `subprocess.run` with captured text output and the same bytecode-disabled environment as the native CLI timing. Three groups took 0.503656, 0.487935 and 0.490205 s. Mean startup was 10.073, 9.759 and 9.804 ms per child. This includes process creation and Python startup, but not the CLI imports, parsing or CSV output. Two such starts are roughly 20 ms in this environment. This is the largest measured repeated component of the CLI cases. Both processes are required to preserve the separate explicit-file and directory boundaries.

A scratch-only `timeit` probe repeated each operation 1,000 times, three times, using the same synthetic fixture: paired GPX writes 0.094–0.105 s, directory enumeration and extension filtering 0.0043–0.0048 s, route XML parse and calculation 0.0194–0.0203 s. These are isolated warm microbenchmarks, not child-process or full-gate timing. Among the measured fixture operations, writes rank above parses and discovery. Startup costs much more per child. The entire CLI suite takes 0.06 s. Reducing fixture writes or XML parses offers negligible measured gate savings and risks mixing isolated process or input contracts. The recommended candidate is no change to these tests; preserve file and directory invocations, filtering, header, rows and status. CLI behavior for errors and row order must not be weakened; the current two tests do not independently cover every such behavior. No YAML metadata cache is used by these CLI tests. Parser validation with distinct inputs must stay distinct.

## Workflow and controls

`.github/workflows/context.yml` runs on pushes and pull requests to `master`, with read-only contents permission. Required jobs are `check` and `controls`; ruleset 27270361 requires strict up-to-date checks, no PR approvals, and restricts deletion and non-fast-forward changes. The repository allows merge, squash and rebase merges. `controls` runs checkout, `python3 scripts/check_context.py`, `python3 scripts/plan_preflight.py --all`, tracked secret guard, and PR-only range secret guard. `check` runs checkout, both secret guards (range on PR only), context checks and `bash scripts/test_docker.sh`. Docker builds the checkout, then runs full unittest discovery and context checks offline. Context checks, tracked secret scans and associated metadata reads overlap across jobs and Docker processes; they have separate job and isolation boundaries. Preserve both required jobs and all commands. No artifact or deployment stage exists in this workflow.

The hosted master push run [49006088229](https://github.com/dullroar/gpx_parser/actions/runs/49006088229) passed both jobs at the baseline commit. Job queue was about 2 s for each. `check`: checkout 1 s, tracked secret guard 1 s, context 7 s, Docker build and test 54 s; job duration 68 s. `controls`: checkout 1 s, context 7 s, preflight under 1 s, tracked secret guard 2 s; job duration 12 s. PR-only range steps were skipped as expected on push. Stage times are integer-second API timestamps; setup and post steps account for differences. There is no separate hosted dependency-setup, artifact or deploy step; dependency setup is part of Docker build and controls bootstrap. This one hosted run is historical evidence, not three repeat measurements or current candidate checks.

## Docker baseline

Run `bash scripts/test_docker.sh` from the worktree. Cold build and test wall time was 29.40 s, including 8.9 s for the uncached controls bootstrap build step. First warm run was 19.76 s. Each completed run reports 35 passing tests and five passing context checks. The second warm run was 19.98 s; all three passed. The build may use network; the test container uses `--network none`.
