# Dependabot pilot and staged adoption

Status: operational pilot accepted by the repository owner on December 31, 2026 UTC.
Strict scheduled-trigger and cap-enforcement proof remain incomplete and are tracked separately.
Finish this document's review and checks before the owner merges it. Neither this document nor a
green check authorizes broader rollout, dependency merges, repository setting changes, deployments
or automatic merging.

Last evidence refresh: December 31, 2026 UTC.

## Purpose

Use a small, manually reviewed pilot to establish whether Dependabot finds the intended dependencies,
runs reliably, produces a manageable queue, and supports informed compatibility review. Record the
evidence here before choosing the next repository or ecosystem. Configuration presence, successful
updater jobs and accepted dependency changes are three different kinds of evidence.

Flywheel hosts the cross-repository procedure. The completed operational pilot ran in
**f2clipboard**, not Flywheel.
Flywheel's [existing configuration](../.github/dependabot.yml) is separate and is unchanged by this
documentation PR. The [repository inventory](repo-feature-summary.md) is a starting point for later
coverage audits, not proof that every dependency or security setting is covered.

## Active scope

The owner merged [f2clipboard PR #168][pilot-pr] on November 10, 2026 at 22:54:50 PST
(November 11 at 06:54:50 UTC), creating [commit fb5e068][pilot-commit]. The
[configuration at that commit][pilot-config] enables:

| Ecosystem | Directory | Update interval | Open version-update PR limit |
| --- | --- | --- | --- |
| Python (`pip`) | `/` | Weekly | 2 |
| GitHub Actions (`github-actions`) | `/` | Weekly | 2 |

- Manually inspect each update's diff, dependency source, release notes, runtime compatibility,
  checks and review findings. The owner decides whether to merge, defer or close it.
- Security-update PRs have a separate GitHub limit. This pilot did not change security-update
  settings. Do not count them as ordinary version updates or assume they explain excess PRs.
- No grouping, explicit day/time/timezone, package allowlist or major-version exclusion was added.
  Weekly creation does not mean every update is low risk. Majors and toolchain changes still need
  individual review.
- Repository auto-merge was disabled at the evidence refresh. The implementation did not change
  branch protection, credentials, repository permissions or deployment settings.
- The configuration, regression test and contributor guidance merged in #168 establish the
  approved scope. No other repository or ecosystem is approved for expansion by this document.

## Initial findings

### Startup succeeded; scheduled cycles remain unobserved

Two overlapping updater runs per ecosystem completed successfully against `fb5e068` immediately
after the configuration merged. These are startup observations, not two weekly cycles.

| Ecosystem | Run | Started, November 11 UTC | Conclusion | Weekly credit |
| --- | --- | --- | --- | --- |
| GitHub Actions | [42975743807][actions-start-1] | 06:54:58 | Success | None: startup |
| GitHub Actions | [42975750581][actions-start-2] | 06:55:02 | Success | None: startup |
| Python | [42975743675][pip-start-1] | 06:54:58 | Success | None: startup |
| Python | [42975748769][pip-start-2] | 06:55:01 | Success | None: startup |

Verified successful scheduled weekly cycles: **Python 0/2; GitHub Actions 0/2**.
GitHub reports these updater runs as dynamic events. A run's success or event name alone does not
prove that it represents a new scheduled weekly cycle. Record the schedule/cycle evidence as well.

### Open finding: startup Actions PR volume exceeded the configured limit

The initial complete open-PR enumeration, before the owner merges below, returned six Dependabot
PRs. The last column records the later disposition at the current evidence refresh:

| Ecosystem | PR | Update | Review disposition in this record |
| --- | --- | --- | --- |
| GitHub Actions | [#169][pr169] | `actions/checkout` 3 to 7 | Owner merged; see log below |
| GitHub Actions | [#170][pr170] | `actions/setup-python` 4 to 7 | Owner merged; see log below |
| GitHub Actions | [#171][pr171] | `anthropics/claude-code-action` 1.0.180 to 1.0.269 | Owner merged; see log below |
| GitHub Actions | [#172][pr172] | `codecov/codecov-action` 5 to 7 | Owner merged; see log below |
| Python | [#173][pr173] | `flake8` 7.3.0 to 7.4.1 | Owner merged; see log below |
| Python | [#174][pr174] | `isort` 8.0.1 to 9.0.2 | Owner merged; see log below |

Four Actions version-update PRs initially exceeded the intended limit of two. All four startup
job definitions report `command: version`, `security-updates-only: false` and
`existing-pull-requests: []`.
The observed jobs do not support a security-update explanation for the excess.

Concurrent initialization is a plausible contributor, **not an established root cause**. The updater
logs' "created" summaries also list more dependencies than the actual open PR enumeration. Use
verified PR records for queue counts; a log summary is not proof of distinct PR creation. Reconcile
job timing, request results and subsequent scheduled behavior before declaring the cap effective.
No speculative configuration fix, PR closure or rerun is part of documenting this finding.

The initial queue is a dated snapshot. Owner merges reduced the outstanding queue, but do not
explain the startup excess or demonstrate normal scheduled cap behavior. All six initial updates
are now owner-merged; the recorded validation and its limits appear below.

### Owner merge and review log: November 11 UTC

GitHub records `futuroptimist` as the merging owner for these updates:

| PR | Merged, November 11 UTC | Merge commit | PR head at merge |
| --- | --- | --- | --- |
| [#169 checkout][pr169] | 07:14:21 | [56c9184][merge169] | `4aca211e067c4be2cecc27d84866daf2eeb3d0bd` |
| [#172 Codecov][pr172] | 07:14:34 | [06b8354][merge172] | `d8ac82c4a41a64aa2189059f9a1a8992d63e4ba5` |
| [#171 Claude action][pr171] | 07:20:31 | [60d29b9][merge171] | `5e0cf79b342d34bbae5424b2c99bfb30172a8659` |
| [#173 Flake8][pr173] | 07:25:44 | [e3314a5][merge173] | `d467f11a98ada089fea227024c44ca6a17514a27` |
| [#174 isort][pr174] | 07:34:31 | [407c18b][merge174] | `bb2dfd76762472c2291865c1e3d764398ba9853f` |
| [#170 setup-python][pr170] | 07:35:00 | [203296a][merge170] | `a5e9039e9326ad1d07b2a992e519ca5140d9b322` |

The #171 assessment included assistant-performed local validation of the exact
[upstream candidate 61a9c27][claude-candidate]: **302 focused offline tests passed**, using
Bun 1.4.4 and its frozen lockfile, and TypeScript checking passed. Separately, the candidate's
[upstream CI run][claude-ci] completed successfully. The 302-test count comes from the local
assessment, not that upstream CI run. A [Codex review summary][claude-review] reported no issues.

The exact f2clipboard live Claude sandbox/signed-write smoke test was **not run**. Offline tests
and upstream CI do not establish that repository-specific live behavior. No blocker was found in
the completed assessment, but retain this coverage limit rather than treating the merge as proof
of every behavior or of the pilot's success.

### Repair findings and recorded validation

The first round required three repairs to address review feedback:

- **#170:** preserve the public composite action's existing `setup-python@v4`. Upgrading it to v7
  would change downstream runner compatibility. The reviewed repair upgrades only five hosted
  workflows to v7; it does not silently raise the public action's runner requirement.
- **#173 and #174:** align duplicate Flake8/isort pins in the development dependencies, pre-commit
  hooks and direct CI workflows. Otherwise green checks could still exercise the old versions.
- **Shared-line conflict:** the Flake8 and isort repairs touched the same install line. After the
  owner merged #173, #174 was synchronized with main and retested/re-reviewed on its new head,
  retaining Flake8 7.4.1 and isort 9.0.2. #170 was also synchronized with the new main.

Local validation passed pre-commit, the applicable full lint checks and all **147 Python tests**
on the repaired trees. Coverage runs for the Flake8/isort repairs reported **75% package coverage**.
Remote trees matched the validated local trees. The final reviewed heads and public evidence are:

| PR | Reviewed head | Final PR CI | Fresh reviews | Disposition at refresh |
| --- | --- | --- | --- | --- |
| [#173][pr173] | `d467f11a98ada089fea227024c44ca6a17514a27` | [test][173-test], [lint-and-test][173-build], [lint][173-lint] passed | [Codex][173-codex], [Greptile][173-greptile] clean | Owner merged |
| [#174][pr174] | `bb2dfd76762472c2291865c1e3d764398ba9853f` | [test][174-test], [lint-and-test][174-build], [lint][174-lint] passed | [Codex][174-codex], [Greptile][174-greptile] clean | Owner merged |
| [#170][pr170] | `a5e9039e9326ad1d07b2a992e519ca5140d9b322` | [test][170-test], [lint-and-test][170-build], [lint][170-lint] passed | [Codex][170-codex], [Greptile][170-greptile] clean | Owner merged |

All three repaired PRs had zero unresolved review threads at their final pre-merge checks. The
#170 and #174 heads included main `e3314a5`; a local merge-tree check found they combined cleanly,
and the owner merged those exact reviewed heads. A complete open-PR listing after the final merge
returned no open PRs. Owner merges explain that reduction; it does not resolve the startup cap finding.

**Remaining review-evidence gap:** the retained #173/#174 records substantiate duplicate-pin repair,
local tests and final-head CI/reviews, but do not establish a separate upstream source,
release-note and runtime-compatibility inspection. Keep the full representative Python-review
checkbox pending. Bot summaries and owner merge are not substitutes for the missing assessment.

Review effort included compatibility scoping, duplicate-pin repairs, conflict resolution and repeated
checks/reviews. Elapsed review time has not been measured, so a workload conclusion remains pending.

These merges add no scheduled weekly cycles. Counters remain **Python 0/2; GitHub Actions 0/2**,
and the full representative-review checklist and proposed conclusion gate remain open.

## Observation and review procedure

1. Read the current default-branch configuration and record its commit. Enumerate all open PR pages
   and verify the Dependabot author identity. Track version updates and security updates separately.
2. For each updater run, record ecosystem, distinct weekly cycle/date, run link and ID, source
   commit, attempt, outcome and observation time. Separate startup/manual runs and retries from
   scheduled cycles. Do not count two attempts or simultaneous jobs as two weeks.
3. Count actual open PRs by ecosystem. Compare new PRs, closures, superseded updates and outstanding
   backlog with the configured limit. Preserve anomalies and unknowns rather than smoothing them out.
4. Review representative updates from both ecosystems using the checklist below. Record review time,
   failures, rework and the owner's disposition so the final recommendation reflects real workload.
5. Append material findings to the pilot record and update the pending items. Reuse evidence only while the
   exact head and relevant base remain unchanged. Report significant failures promptly.
6. Once **both ecosystems have two successful distinct scheduled weekly cycles**, provide the owner
   a concise findings update even if other exit criteria remain unmet. A requested progress report
   must not wait for every rollout blocker to disappear.

### Per-update review checklist

- Record PR URL, verified author, immutable head SHA, current base SHA, old/new versions and time.
- Inspect the complete manifest/lock/workflow diff and actual upstream source and release notes.
  Check supported runtimes, peer dependencies, APIs, transitive additions, integrity/source changes,
  install hooks and native binaries. For Actions, check runner/runtime requirements and permissions.
- Inspect every applicable check/status and review-thread page on the final head, or a verified
  integration commit of that head plus the current base. Explain skipped jobs. Handle review findings
  within approved scope; a review-service check is not owner approval.
- Record the owner's merge, defer, repair or close decision. Do not infer safety from semver labels,
  compatibility scores or green CI alone. Do not weaken checks or expand credentials to unblock it.
- Recheck head, base, checks and reviews immediately before the owner acts. A new head, material base
  change or new review finding invalidates the prior readiness assessment.

### Weekly evidence log

Append one entry per ecosystem and distinct scheduled cycle. Keep failed and missing cycles visible.
Use this structure for each entry; do not replace unknown values with assumed success:

- Ecosystem and cycle/date:
- Run URL/ID, attempt and evidence that it was the scheduled weekly cycle:
- Source commit and observation time:
- Outcome, error details and whether it counts toward the two-cycle checkpoint:
- Actual open version/security PR counts, additions/closures and cap finding:
- Representative PR review links, exact heads and owner dispositions:
- Review effort, regression/rework and next action/owner:

### Later ordinary updater observations (December 2–23 UTC)

The current [pilot configuration][pilot-current-config] still specifies weekly Python and
GitHub Actions updates, both with an open version-update PR limit of two. The updater job lists
and retained logs establish the following eight successful ordinary version checks. Each reports
`command: version` and `security-updates-only: false`.

| Date (UTC) | Source commit | Python run | Actions run | Existing PRs reported (Python / Actions) |
| --- | --- | --- | --- | --- |
| December 2 | [cd16334][cycle-before] | [46912173670][pip-dec2] | [46912173736][actions-dec2] | None / #176 |
| December 9 | [cd16334][cycle-before] | [48333590400][pip-dec9] | [48333590434][actions-dec9] | None / #176 |
| December 16 | [ceaaf24][cycle-after] | [49829758688][pip-dec16] | [49829758814][actions-dec16] | None / #176 |
| December 23 | [ceaaf24][cycle-after] | [51365707515][pip-dec23] | [51365707533][actions-dec23] | #183 / #176, #182 |

The job start times recur on successive Wednesdays between 15:13 and 15:15 UTC. That is strong
evidence consistent with a weekly schedule, but the run event is `dynamic` and retained job
definitions do not distinguish a scheduled run from an externally requested one. Do not silently
credit these observations as verified scheduled cycles. The strict counters remain **Python 0/2;
GitHub Actions 0/2** until the trigger evidence is established. The four later successful pairs
are a useful result even without that classification. Startup jobs remain separate.

The actual post-startup Dependabot PR records through December 23 contain ten additional updates:

| PR | Update | Disposition at refresh |
| --- | --- | --- |
| [#175][pr175] | Setup UV 1 to 7 | Merged November 26 |
| [#176][pr176] | Setup Python 4 to 7 | Closed November 28, not merged |
| [#177][pr177] | Black 26.5.1 to 26.10.1 | Merged November 30 |
| [#178][pr178] | Ruff 0.16.2 to 0.17.4 | Merged November 30 |
| [#179][pr179] | Claude Code Action 1.0.269 to 1.0.290 | Merged November 30 |
| [#180][pr180] | Ruff 0.17.4 to 0.17.6 | Merged December 1 |
| [#181][pr181] | Claude Code Action 1.0.290 to 1.0.296 | Merged December 12 |
| [#182][pr182] | Claude Code Action 1.0.296 to 1.0.298 | Open at refresh |
| [#183][pr183] | Ruff 0.17.6 to 0.17.7 | Closed December 23, not merged |
| [#184][pr184] | Ruff 0.17.6 to 0.17.8 | Open at refresh |

The later queue has one open PR per ecosystem at this refresh. The four observed Actions job
definitions reported one or two existing PRs, but all still report #176 even though GitHub
records it closed on November 28. The December 23 Python job reported #183; #183 closed and #184
opened during that update window. Distinguish the updater's internal existing-PR data from the
actual repository's current open queue and do not infer that #176 is open or that the startup
discrepancy is resolved. Normal scheduled cap behavior and cause of the startup discrepancy
remain unproven.

The review record now establishes recurrent ordinary updater execution and subsequent owner
dispositions, not a complete per-update upstream or workload audit. The previously recorded
representative Python review-evidence gap, live Claude sandbox validation limit, and elapsed
review-time gap remain. At that refresh, the observations supported retaining the current manual-review scope,
not broadening it. The operational conclusion decision remained open; the original stricter
proposed criteria are retained below. No schedule, setting, cap, credential, or merge automation is changed
by this record.

### Final ordinary updater observations (December 30–31 UTC)

The fifth later pair ran against [6dd007a][cycle-final]. Both updater jobs completed successfully:
[Python 52778131708][pip-dec30] and [Actions 52778131636][actions-dec30]. Their event remains
`dynamic`; the retained operational evidence identifies these as ordinary version-update jobs,
not proof of scheduled origin. This brings the verified later ordinary observations to ten
successful jobs across five distinct weekly dates, separately from the four startup jobs.

The exact current [configuration][pilot-final-config] is unchanged, Git blob
`afb53268a3871b6491bb4baafb7c7c57b85f92`: root Python and Actions, weekly, cap two each.
The last two open PRs in the December 23 snapshot, [#182][pr182] and [#184][pr184], were merged
on December 24 UTC ([76b5fb8][merge182] and [6dd007a][cycle-final], respectively).
At the final December 31 readback, an open-PR search returned no results. Later observed open queue counts
were at or below two per ecosystem; that does not establish that a third otherwise eligible PR
was refused, that every intervening moment was within the limit, or that the startup anomaly is
resolved. The distinction between actual queue records and updater-reported existing PRs remains.

On December 31 UTC the repository owner explicitly accepted the **operational** pilot on this
record: unchanged narrowly scoped configuration, recurrent successful ordinary updater execution,
and manageable observed queue/dispositions. This is a deliberate revision of the original
proposed operational exit gate, not a finding that all originally proposed checks passed.
The stricter scheduled-origin counters remain Python 0/2 and Actions 0/2. The owner retained a
separate controlled stress-regression investigation for actual third-PR denial and startup
concurrency. Do not run that experiment on the completed pilot or on a release-critical repository
without separately approving its test design and side effects.

The review-evidence and active-review-time gaps remain; no full upstream audit or regression-free
claim follows from owner acceptance. No cap, schedule, security setting, credential, or automation
has changed.

## Original proposed conclusion criteria (retained for audit)

November 24, 2026 PST is a planning checkpoint derived from the November 10 launch, not an agreed
deadline or an automatic success date. The proposed assessment window is **at least two weeks**.
These criteria describe the original stricter proposed gate, not the revised operational decision
recorded above. Do not mark them complete without independent evidence:

- [ ] Each ecosystem has two successful **distinct scheduled weekly cycles** after launch, with
      links and cycle evidence. Startup jobs, manual runs and retries do not add cycles.
- [ ] At least one real update per ecosystem has received the full manual review above, with
      applicable final-head checks passing, review findings handled and owner disposition recorded.
- [ ] The four-versus-two Actions discrepancy is reconciled and subsequent behavior demonstrates
      the intended version-update cap. Security-update counts remain separate.
- [ ] Accepted updates have no unresolved regression or unsupported runtime/toolchain migration.
- [ ] Observed queue size, review effort and rework are manageable, with the evidence summarized.
- [ ] The owner has an evidence-backed recommendation to continue, extend, stop or expand narrowly.

The strict two-cycle checkpoint and operational conclusion are separate. The owner has accepted
the operational pilot; a controlled follow-up may still establish schedule provenance and cap
enforcement. Keep those evidence requirements explicit rather than crediting them retroactively.

## Steps after the pilot

1. **Conclude the experiment explicitly.** The operational pilot has concluded; the record below
   retains reliability, PR volume, reviewed outcomes, workload gaps and the cap investigation.
   Continue the existing manual scope. The owner decides on any separately proposed expansion;
   elapsed time and operational acceptance do not authorize it.
2. **Finish this documentation PR.** Keep it draft until the pilot concludes, including if the
   conclusion is unsuccessful. Replace provisional findings with the final evidence and decision,
   address review feedback, and verify checks on the final commit. Then present it for owner review
   and owner-performed merge. Do not enable auto-merge or merge it during observation.
3. **Refresh coverage before selecting a next batch.** Reconcile the current repository inventory,
   config files, dependency-bearing manifests, includes/workspaces and lock ownership. Distinguish
   configuration, observed updates, security settings and unknowns. Do not schedule every nested
   template, fixture, Helm chart, firmware or downloaded binary as though Dependabot covers it.
4. **Propose a bounded manual-review expansion.** Name the exact repository, ecosystem, directory,
   dependency/runtime scope, schedule and PR cap. Prefer one independently reviewable scope at a
   time, with a new observation gate and recovery plan. Refresh existing queues and effective
   check/review requirements first. Obtain owner approval before implementing that batch.
5. **Evaluate the next batch before widening again.** Apply the same evidence discipline and stop
   promotion on errors, unsupported migrations, unexpected volume or regressions. Preserve evidence
   and give the owner concrete remediation/revert options. Settings changes, reverts and deployments
   are separate actions, not automatic recovery steps.
6. **Consider automation only as a separate proposal.** The automatic-merge allowlist remains empty.
   Any future shadow evaluation must name exact repository/package/source/bot/update scopes and
   measure reviewed samples without merging. A later automation proposal would need enforced checks,
   review gates, protection against changed heads/base races, least privilege and a recovery plan.
   A separate shadow proposal's duration or sample count does not set this pilot's exit criteria.

### Ongoing maintenance proposal

After a separately approved expansion, use a short read-only review pass to discover the complete
open queue, prioritize verified security issues and breaking/runtime changes, inspect changed heads
and failing checks, and record the next owner/action. Bound deep reviews to available capacity.
Send useful changes with direct PR links, without repeating unchanged alerts. Periodically reconcile
coverage and settings again. This is a proposed workflow, not authorization for recurring actions,
dependency edits, messages to other reviewers or automatic merges.

## Conclusion record and independent follow-up

- [x] Record operational conclusion and retained evidence with owner decision.
- [x] Record five later pairs of successful ordinary updater jobs and actual queue dispositions.
- [ ] Strictly prove scheduled origin for two cycles per ecosystem, separately from startup.
- [ ] Reconcile the startup Actions discrepancy and stress-test third-PR denial under controls.
- [ ] Complete representative upstream/source/runtime review evidence and measure active workload.
- [ ] Finish review/checks for this document and hand its final merge to the owner.
- [ ] Obtain separate owner approval for any next batch or automation.

Conclusion date: December 31, 2026 UTC, repository owner accepted the operational pilot.

Evidence window: November 11–December 31 UTC. Four startup and ten later ordinary successful
updater checks verified; strict scheduled-trigger evidence remains pending.

Reviewed updates and dispositions: all six initial updates owner-merged. Of ten later updates,
eight merged and two closed unmerged by December 24 UTC. Repair validation is recorded above;
broader Python review evidence, live Claude coverage and elapsed workload remain explicit gaps.

Cap finding and unresolved risks: later observed queues at or below two per ecosystem, zero open
at final readback. Third-PR denial is unproven; startup four-versus-two Actions anomaly remains.
The controlled stress-regression follow-up is separate from the operational conclusion.

### Recommended next batch (proposal only)

Keep the f2clipboard cap at two per ecosystem and manual review. For the next independently
approved batch, prefer a single non-release-critical repository with a quiet queue: propose
[aquiloop][next-repo], GitHub Actions only in `/`, weekly, cap two; no package or firmware
ecosystems in that batch. Its current repository has an existing [CAD workflow][next-workflow]
with Actions references and returned no open PRs or Dependabot configuration on the final
readback; recheck complete workflow scope, config absence, branch/check requirements, artifact
compatibility, and current queue before any implementation. Changes involving CAD or firmware
behavior must not be folded into the pilot. Begin with the existing manual merge process only.

Observe distinct ordinary execution dates and actual queue outcomes, review at least one real
update, and retain provenance uncertainty and anomalous volume. Stop further expansion on
unexpected queue growth, incompatible versions, failed required checks, or unmanageable rework.
Record the controlled cap-enforcement result separately; observed bounded queues alone are not
a guarantee. No parallel portfolio-wide rollout, auto-merge or DSPACE configuration changes.
The existing proposal is for an owner decision, not approval to write configuration.

Owner decision and exact next scope: operational f2clipboard pilot accepted; no expansion,
auto-merge or repository-setting change approved by that decision.

[pilot-pr]: https://github.com/futuroptimist/f2clipboard/pull/168
[pilot-commit]: https://github.com/futuroptimist/f2clipboard/commit/fb5e068f666434aa31dd1525efdcfef7fa02fec3
[pilot-config]: https://github.com/futuroptimist/f2clipboard/blob/fb5e068f666434aa31dd1525efdcfef7fa02fec3/.github/dependabot.yml
[actions-start-1]: https://github.com/futuroptimist/f2clipboard/actions/runs/42975743807
[actions-start-2]: https://github.com/futuroptimist/f2clipboard/actions/runs/42975750581
[pip-start-1]: https://github.com/futuroptimist/f2clipboard/actions/runs/42975743675
[pip-start-2]: https://github.com/futuroptimist/f2clipboard/actions/runs/42975748769
[pr169]: https://github.com/futuroptimist/f2clipboard/pull/169
[pr170]: https://github.com/futuroptimist/f2clipboard/pull/170
[pr171]: https://github.com/futuroptimist/f2clipboard/pull/171
[pr172]: https://github.com/futuroptimist/f2clipboard/pull/172
[pr173]: https://github.com/futuroptimist/f2clipboard/pull/173
[pr174]: https://github.com/futuroptimist/f2clipboard/pull/174
[merge169]: https://github.com/futuroptimist/f2clipboard/commit/56c91841442bc744ec6beabad48cc03c6fa1bdeb
[merge172]: https://github.com/futuroptimist/f2clipboard/commit/06b8354ac1f50241a7bd36c0991d9c979f1a7577
[merge171]: https://github.com/futuroptimist/f2clipboard/commit/60d29b911e5764d19e1144617fdc9c3f3d838c32
[claude-candidate]: https://github.com/anthropics/claude-code-action/commit/61a9c274fa7110a66dfafc1bbbced03833eb25fe
[claude-ci]: https://github.com/anthropics/claude-code-action/actions/runs/42258364367
[claude-review]: https://github.com/futuroptimist/f2clipboard/pull/171#issuecomment-6789245411
[merge173]: https://github.com/futuroptimist/f2clipboard/commit/e3314a5e6d9b29e414ca7320927503f2c1a29841
[173-test]: https://github.com/futuroptimist/f2clipboard/actions/runs/42978788992
[173-build]: https://github.com/futuroptimist/f2clipboard/actions/runs/42978788960
[173-lint]: https://github.com/futuroptimist/f2clipboard/actions/runs/42978789058
[173-codex]: https://github.com/futuroptimist/f2clipboard/pull/173#issuecomment-6789721905
[173-greptile]: https://github.com/futuroptimist/f2clipboard/pull/173#issuecomment-6789283533
[174-test]: https://github.com/futuroptimist/f2clipboard/actions/runs/42979682753
[174-build]: https://github.com/futuroptimist/f2clipboard/actions/runs/42979682699
[174-lint]: https://github.com/futuroptimist/f2clipboard/actions/runs/42979682672
[174-codex]: https://github.com/futuroptimist/f2clipboard/pull/174#issuecomment-6789859182
[174-greptile]: https://github.com/futuroptimist/f2clipboard/pull/174#issuecomment-6789277754
[170-test]: https://github.com/futuroptimist/f2clipboard/actions/runs/42979763762
[170-build]: https://github.com/futuroptimist/f2clipboard/actions/runs/42979763760
[170-lint]: https://github.com/futuroptimist/f2clipboard/actions/runs/42979763758
[170-codex]: https://github.com/futuroptimist/f2clipboard/pull/170#issuecomment-6789245291
[170-greptile]: https://github.com/futuroptimist/f2clipboard/pull/170#issuecomment-6789273891
[merge174]: https://github.com/futuroptimist/f2clipboard/commit/407c18b48f8b5bf73ff9029237b45e3eb33ddb32
[merge170]: https://github.com/futuroptimist/f2clipboard/commit/203296a0928903474e804632e84553f7ed166a5f

[pilot-current-config]: https://github.com/futuroptimist/f2clipboard/blob/ceaaf24779adab77d275d5d087f27f10ddc5dd16/.github/dependabot.yml
[cycle-before]: https://github.com/futuroptimist/f2clipboard/commit/cd163348c969e8f46bb72b8c48b60410e2bcc24e
[cycle-after]: https://github.com/futuroptimist/f2clipboard/commit/ceaaf24779adab77d275d5d087f27f10ddc5dd16
[pip-dec2]: https://github.com/futuroptimist/f2clipboard/actions/runs/46912173670
[actions-dec2]: https://github.com/futuroptimist/f2clipboard/actions/runs/46912173736
[pip-dec9]: https://github.com/futuroptimist/f2clipboard/actions/runs/48333590400
[actions-dec9]: https://github.com/futuroptimist/f2clipboard/actions/runs/48333590434
[pip-dec16]: https://github.com/futuroptimist/f2clipboard/actions/runs/49829758688
[actions-dec16]: https://github.com/futuroptimist/f2clipboard/actions/runs/49829758814
[pip-dec23]: https://github.com/futuroptimist/f2clipboard/actions/runs/51365707515
[actions-dec23]: https://github.com/futuroptimist/f2clipboard/actions/runs/51365707533
[pr175]: https://github.com/futuroptimist/f2clipboard/pull/175
[pr176]: https://github.com/futuroptimist/f2clipboard/pull/176
[pr177]: https://github.com/futuroptimist/f2clipboard/pull/177
[pr178]: https://github.com/futuroptimist/f2clipboard/pull/178
[pr179]: https://github.com/futuroptimist/f2clipboard/pull/179
[pr180]: https://github.com/futuroptimist/f2clipboard/pull/180
[pr181]: https://github.com/futuroptimist/f2clipboard/pull/181
[pr182]: https://github.com/futuroptimist/f2clipboard/pull/182
[pr183]: https://github.com/futuroptimist/f2clipboard/pull/183
[pr184]: https://github.com/futuroptimist/f2clipboard/pull/184
[merge182]: https://github.com/futuroptimist/f2clipboard/commit/76b5fb8a2406402f2dbdc1d2c9ee54fe96df5ec5
[cycle-final]: https://github.com/futuroptimist/f2clipboard/commit/6dd007a32e029496e6f8c3d0336530854a52e061
[pilot-final-config]: https://github.com/futuroptimist/f2clipboard/blob/6dd007a32e029496e6f8c3d0336530854a52e061/.github/dependabot.yml
[pip-dec30]: https://github.com/futuroptimist/f2clipboard/actions/runs/52778131708
[actions-dec30]: https://github.com/futuroptimist/f2clipboard/actions/runs/52778131636
[next-repo]: https://github.com/futuroptimist/aquiloop
[next-workflow]: https://github.com/futuroptimist/aquiloop/blob/main/.github/workflows/cad-render.yml
