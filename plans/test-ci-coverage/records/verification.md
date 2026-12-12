# Candidate verification

The baseline is `471b669053ab80bd40685cb7494aca071f3e0ab9`. The measured candidate is `de0b34fcae3b88d218ef8f386055cdcd2cfaa99a`. The candidate adds guidance and evidence. The production parser, tests, Dockerfile, Docker test script and workflow are unchanged between these revisions. The [baseline](baseline.md) lists all 35 stable unittest IDs. The [assertion map](assertions.md) retains each assertion and describes the two successful negative controls. No code coverage metric was collected. The baseline instrumentation counted 80 successful subtests and no skips.

The workflow still runs on pushes and pull requests to `master` with the same `check` and `controls` jobs, checkout pin, permissions, conditions, commands and offline Docker boundary. There is no matrix, artifact, deployment, tag, dispatch, scheduled or release trigger in the workflow. The recorded master ruleset requires both checks and a current branch. No branch rule or workflow change is part of this candidate. Hosted evidence for the final exact candidate remains an operator prerequisite.

The [independent review](review.md) found that the initial evidence did not measure child startup. The repair measured it, retained both external invocations and corrected the cost ranking. The reviewer closed the finding on the fixed snapshot. No implementation change was warranted. Fixture preparation, discovery and parsing counts and their measured costs are in the baseline and [reuse decision](reuse.md).

## Paired local gate

Three warm pairs ran stock `bash scripts/test_docker.sh` in clean detached baseline and candidate clones on the same local runner. Run order alternated in the second pair. Each run passed all 35 IDs and the same five context checks. Each pair's complete verbose test and context case lists matched. The candidate's instrumented native discovery counted 80 passing subtests and zero skips, matching the baseline. The instrumented run left the candidate clone clean. Both clones also passed `python3 scripts/check_context.py`, `python3 scripts/plan_preflight.py --all` and `python3 scripts/secret_guard.py --tracked`.

| Pair | Baseline seconds | Candidate seconds | Difference seconds |
| --- | ---: | ---: | ---: |
| 1 | 20.06 | 20.26 | +0.20 |
| 2 | 19.92 | 20.25 | +0.33 |
| 3 | 20.08 | 19.84 | -0.24 |

Baseline median was 20.06 s with a 0.16 s range. Candidate median was 20.25 s with a 0.42 s range. Median paired difference was +0.20 s. The small sample and variable differences do not establish a speedup or regression. These are local warm measurements and do not predict hosted timing. Warm-up runs were outside the pairs. The candidate's first build had a cold layer rebuild. Raw logs and case lists remain in execution scratch.

## Hosted implementation candidate

[PR #10](https://github.com/dullroar/gpx_parser/pull/10) had base `471b669053ab80bd40685cb7494aca071f3e0ab9`, implementation head `de0b34fcae3b88d218ef8f386055cdcd2cfaa99a` and synthetic candidate `bf5339287d1615f2d3643ae9f47340dbec93c007`. The candidate had the recorded base and head parents and its tree matched the head tree.

- `.github/workflows/context.yml` attempt 1 completed with `check` (success), `controls` (success). [Actions run](https://github.com/dullroar/gpx_parser/actions/runs/49029703196)

The archive update requires an independent exact-head run before merge. The PR keeps that final hosted result and merge record.

The checkout logs for both jobs show `bf5339287d1615f2d3643ae9f47340dbec93c007`. The PR-only range secret guard succeeded in both jobs. A local scan of the same baseline-to-head range also passed.
