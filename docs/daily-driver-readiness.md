# Daily-driver acceptance work

Owner request: finish the remaining integration and implement what prevents
trusting Neo with ordinary development work. Existing changes are retained.
This checklist tracks actual acceptance, not an assertion of readiness.

- [x] One strict verifier-evidence authority, used by every execution path.
- [ ] Ordinary test authoring separated from independently protected oracles.
  General runs without a declared verifier can edit tests by default.
  The operator feature-session API now runs an externally sealed oracle and
  records the evidence. `neo feature run` and `neo feature status` expose the
  workflow. External ledger setup and broader operational acceptance are open.
- [ ] Consistent tool policy/capability enforcement across supported entry paths.
- [ ] Mid-run cancellation, durable recovery and checkpoint identity on real paths.
  Session-controller cancellation and resume-token validation cover both general
  engines. Broader entry-point and interruption checks remain.
- [ ] Recover staged memory/context implementations; enforce stale/retracted exclusion.
- [ ] Recover staged skills/tool discovery through one production authority.
  Daily typed tool deferral now uses the recovered catalog and BM25 discovery.
  Opt-in progressive skill loading is wired into the daily engine. Live-model
  discovery effectiveness remains open.
- [ ] Integrate long-horizon progress/evidence, read-before-edit and runtime policy.
  The harness P4 measurement modules were recovered from staging. Daily typed
  dispatch has opt-in read-before-edit enforcement and receipts. The recovered
  sealed feature ledger now has a trusted host caller with evidence binding.
  The operator provides the feature choice and seals. Runtime policy coverage
  remains open.
- [ ] Exercise Q&A, feature work, refactoring, debugging, tests, review and interruption.
- [ ] Run the full host suite; repair failures without hiding broken expectations.
- [ ] Validate Docker, installed artifacts and terminal/headless/API surfaces.
- [ ] Run bounded live-model acceptance after model/spend settings are supplied.

Evidence goes under `logs/readiness-2026-11-17/`. A live-provider result or a
week of dogfooding cannot be replaced by a scripted-model pass. Shipping and
publication remain separate actions.

## 2026-11-19 continuation

- [Harness integration JUnit](../logs/readiness-2026-11-17/resumed-integration.xml)
  records 323 passes and 2 skips across the engines, verification authority,
  memory eligibility, protected reads, cancellation, and checkpoint recovery.
- [Expanded integration JUnit](../logs/readiness-2026-11-17/final-integration.xml)
  records 555 passes and 2 skips. It includes stepped steering and reflection,
  capability policy, deferred discovery, and the recovered harness P4 tests.
- The final deferred-tool schema check and capability suite passed all 38 tests.
- The historical full-suite receipt in `baseline.txt` stopped at 30 failures.
  It includes removed-loop assumptions, terminal checks, and a session-listing
  performance failure. The narrower integration selection does not certify the
  full host suite.
- [P4 tests](../logs/readiness-2026-11-17/resumed-phase4.xml) passed 168 tests.
  [The three-repetition P4 measurement](../logs/readiness-2026-11-17/resumed-phase4-measure-r3.json)
  supported three scripted claims and found no completion difference from the
  initializer ledger on this corpus.
- [Docker fixture matrix](../logs/evals/20261119-202719-38d7046b418d483a974b9499b77e420c/eval_report.json)
  passed all five tasks across eight arms with zero regressions in that run.
- [Full Docker prompt-regression matrix](../logs/evals/20261119-204909-80882846ae1b4d2e9bdc7888d7de0bb9/eval_report.json)
  passed all 14 tasks across eight arms with zero regressions.
- The scripted Textual quick journey finished clean across four scenarios.
  The first daily-driver quick matrix passed 18 of 24 arms. Retained reports
  identify fixture path, TUI instrumentation, and long-session failures.
- The Windows continuation resolved relative worker roots, enabled Git long
  paths for fixture commands, and fixed the Win32 RSS sampler. Focused reruns
  exercised the previously failing cases. The earlier report remains available.
- [The repeated daily-driver quick matrix](../logs/dd19/20261119-205509-c94d3d86bfe14f88b03434ecaf534c76/daily_driver_report.json)
  passed 23 of 24 arms. The adversarial TUI status/diff arm recorded a 555 ms
  UI-thread stall against its 500 ms limit. The earlier focused TUI rerun
  passed both arms, so terminal performance remains an open acceptance gate.
- [The latest quick matrix](../logs/readiness-2026-11-17/current-daily-driver-quick.json)
  passed all 24 arms using an external scratch root, including both TUI arms.
  The readiness verdict remains `NOT_READY` because the quick selection does
  not cover all required cases, quality capabilities, live provider evidence,
  or sampled real development work.
- [Feature-ledger recovery tests](../logs/readiness-2026-11-17/recovered-ledger.xml)
  passed all 54 behavioral and structural cases.
- The source distribution and wheel were rebuilt. The extracted wheel loads
  the kernel, deferral, and feature ledger. The packaged daily engine completed
  an isolated scratch-repo run as `completed_unverified`, and the packaged CLI
  reports `neo 0.3.0`. A smoke fixture under the enclosing Git checkout reached
  its repository-root scan and was stopped after the external fixture passed.
- [Session durability audit](../logs/readiness-2026-11-17/recovered-durability.json)
  passed all eight recovery and retention cases. The [checkout inventory](../logs/readiness-2026-11-17/resumed-checkout-audit.json)
  finds zero unresolved absolute local imports. Both general engines now check
  the shared pre-turn middleware before making model calls.
- [Runtime and engine follow-up](../logs/readiness-2026-11-17/recovered-runtime.xml)
  passed all 118 tests after the shared pre-turn wiring landed.
- Final collection found 8,907 tests with zero collection errors.

## 2026-11-20 continuation

- The [full deterministic daily-driver matrix](../logs/readiness-2026-11-17/current-full-daily-driver.json)
  passed all 52 arms. It recorded 100% baseline completion, zero false verified
  successes, zero unauthorized mutations, and zero lost edits. The earlier
  plugin-lifecycle errors came from a fixture manifest missing its version.
- Coverage is 16 of 17 required quality capabilities. The remaining aggregate
  requires a measured manual corrective follow-up count from sampled real
  work. The live-provider and real-work acceptance lanes are outstanding.
  The matrix verdict is `NOT_READY`.
- The [feature-session integration](../logs/readiness-2026-11-17/final-feature-headless.xml)
  verifies the CLI run and status paths, pre-edit fingerprint rejection,
  three successive Docker-verified features, and refusal of a visible-only
  pass. It also exercises LF edit arguments against CRLF source.
- The [skills and stepped compatibility selection](../logs/readiness-2026-11-17/final-skills-compat.xml)
  passed 226 tests with 3 skips. It exercised `.agents/skills` discovery,
  runtime prerequisites, path activation, body and text-reference delivery,
  compatibility repeat limits, and the skill-delivery receipt.
- The [full Docker prompt matrix](../logs/readiness-2026-11-17/current-full-prompt.json)
  passed 112 cases across eight arms with zero regressions. The
  [latest quick daily-driver matrix](../logs/readiness-2026-11-17/final-quick-daily-driver.json)
  passed 24 of 24 scripted arms.
- The [verifier and kernel selection](../logs/readiness-2026-11-17/current-verifier-kernel.xml)
  passed 219 tests. The [independent-verifier selection](../logs/readiness-2026-11-17/current-independent-boundary.xml)
  passed 29 after mounting the staged oracle read-only. The [aesthetic gate](../logs/readiness-2026-11-17/current-full-aesthetic.xml)
  passed all 24 in a controlled truecolor terminal. Dedicated terminal parity
  tests cover color-disabled and legacy encodings.
- The [full host run](../logs/readiness-2026-11-17/full-suite.txt) completed with
  8,816 passes, 56 failures, and 35 skips before the follow-up fixes. Focused
  reruns cover search ordering and custom file caps, restored fuzzy editing,
  hard-kill recovery and Docker orphan cleanup, session indexing, narrow help,
  and shared completion authority. A new full-host pass is still required.
- The [previously failing selection](../logs/readiness-2026-11-17/final-host-failure-recheck.xml)
  passed 55 of 56 tests. Its remaining stepped-loop source assertion was
  corrected after the batch started and passed in the
  [subsequent runtime selection](../logs/readiness-2026-11-17/final-turn-pin-fast.xml).
  Fresh collection found 8,934 tests. A full rerun was launched with
  [its own log](../logs/readiness-2026-11-17/final-full-host.txt).
- The reachability audit tracks standalone implementations whose production
  entry points are still missing, including typed command arguments,
  memory consolidation and governance, and the shared policy-language loader.
- The distribution and wheel rebuilt successfully. An
  [isolated wheel smoke test](../logs/readiness-2026-11-17/final-wheel-smoke.txt)
  exercised sealed feature status and the bound pre-turn policy.

## Search and automation follow-up (2026-11-20)

- Repository search enforces the file budget for ripgrep and the Python
  scanner. The ripgrep receipt counts files without matches. Explicit file
  and directory scopes stay inside the requested path. A valid Python regex
  can still use the bounded fallback when ripgrep rejects its syntax.
- The [search and engine suite](../logs/readiness-2026-11-17/next-search-scoped.xml)
  passed 113 tests with one skip. The [retrieval-tool suite](../logs/readiness-2026-11-17/next-retrieval-tools.xml)
  passed 27 with one skip. A [multi-batch check](../logs/readiness-2026-11-17/next-search-batches.txt)
  exercised the file budget across several Windows command invocations.
- The [focused daily-driver matrix](../logs/readiness-2026-11-17/next-search-scoped-daily.json)
  passed all six arms. The [rebuilt wheel smoke test](../logs/readiness-2026-11-17/next-search-wheel-smoke.txt)
  exercised bounded and explicitly scoped search from the package.
- The full-host rerun surfaced a stale expected automation roster following
  the addition of `neo feature`. The roster assertion now includes the new
  command. The [CLI and feature-session suite](../logs/readiness-2026-11-17/next-cli-final.xml)
  passed all 45 checks.

## Host failure follow-up (2026-11-20)

- The [completed full host rerun](../logs/readiness-2026-11-17/final-full-host.txt)
  recorded 8,892 passes, 35 skips, and seven failures. Every failure now has a
  passing focused rerun, including the automation roster check above.
- The [Windows parity and render-path suite](../logs/readiness-2026-11-17/windows-render-recheck.xml)
  passed all 150 checks. Windows edit assertions compare exact bytes for LF
  and mixed-newline files. The render-path pin tracks `neo feature`'s
  structured JSON receipts.
- The [terminal journey suite](../logs/readiness-2026-11-17/session-render-recheck.xml)
  passed all 61 checks, including both repeat-session cases. A separate unit
  check exercised a row break above the viewport. Transcript capture preserves
  rendered row boundaries, and visibility checks still use the actual screen.
- The [daily-driver eval suite](../logs/readiness-2026-11-17/daily-provider-recheck.xml)
  passed all 36 checks. The provider worker receives the endpoint resolved by
  preflight, and a blocked preflight prevents worker launch. The current
  environment has no model selected for the live canary.
- The [full host run](../logs/readiness-2026-11-17/host-after-stabilization.txt)
  finished with 8,901 passes, 35 skips and four failures. The seven failures
  from the previous full run passed.

## Product walkthrough and stabilization

- Neo opened in the native Windows REPL and full-screen terminal. The
  [full-screen scenarios](../logs/readiness-2026-11-17/owner-walkthrough/20261120-203000-004188/journey.json)
  passed all four checks with the existing resume and activity-rail gaps
  retained. The [Docker canary](../logs/readiness-2026-11-17/owner-docker-canary.json)
  completed a verified scripted fix. The walkthrough informs the execution
  order at the top of [the combined plan](current-status-and-plan.md).
- Exact-file search selects ripgrep again and checks the requested glob before
  opening the file. The [search suite](../logs/readiness-2026-11-17/owner-search-recheck.xml)
  passed 81 tests with two skips.
- The palette's session listing limits journal classification to visible
  indexed rows. The [CLI suite](../logs/readiness-2026-11-17/owner-palette-recheck.xml)
  passed 130 tests with one skip. The scale fixture returned the same 737
  entries and went from 600 status calls to 60 in local profiles.
  The [Neo v2 session suite](../logs/readiness-2026-11-17/owner-neo2-recheck.xml)
  passed all 24 checks.
- Both [PyPI-dependent tests](../logs/readiness-2026-11-17/owner-webfetch-recheck.xml)
  passed on a focused rerun. Live provider and sampled real-work acceptance
  remain open.
- A [full host rerun](../logs/readiness-2026-11-17/host-after-walkthrough.txt)
  finished with 8,901 passes, 35 skips and four failures. All four pass in the
  [current diagnostics and render checks](../logs/readiness-2026-11-17/remaining-host-pins.xml).

## Terminal UX follow-up

- Opened the full-screen app in a native Windows terminal without a model.
  Checked setup visibility, composer focus and footer fit in rendered tests at
  62, 80 and 120 columns. The
  [80-column screenshot](../logs/readiness-2026-11-17/terminal-ux/opening-80.svg)
  shows the revised opening.
- The [terminal replay](../logs/readiness-2026-11-17/terminal-ux/20261120-213842-008352/journey.json)
  passed four scenarios with zero findings and zero registered gaps, including
  the previously silent resume and unreadable-event receipts. The
  [terminal contract suite](../logs/readiness-2026-11-17/terminal-ux-contract-final.xml)
  passed all 236 tests. The
  [TUI and aesthetic selection](../logs/readiness-2026-11-17/terminal-ux-ui-final.xml)
  passed 237. The [onboarding and REPL selection](../logs/readiness-2026-11-17/terminal-ux-setup-final.xml)
  passed 110 with one skip after confirming the header also honors existing
  global provider settings.
  The [full human-session suite](../logs/readiness-2026-11-17/terminal-ux-human-final.xml)
  passed all 62 checks, including both repeat-typing cases.
- The full host run predates this terminal pass. Remaining readiness work is a
  full run on the reviewed candidate, live setup through an independently
  verified change, sampled real tasks with manual-repair counts, production
  memory and cross-session continuity evidence, and a held-out routing
  comparison with actual success and cost receipts.

## Installation, continuity and memory governance (2026-11-21)

- [Thirteen continuity checks](../logs/readiness-2026-11-17/remaining-continuity.xml)
  passed. One Docker feature session was interrupted after making an edit.
  Its working bytes, pending ledger claim and checkpoint survived. A new turn
  inspected the retained edit and passed its sealed oracle. Three distinct
  sessions completed with the same project constraint and with previously
  verified feature IDs supplied to later prompts.
- `neo memory audit` and `neo memory revoke` expose provenance and scoped
  operator revocation. [CLI, render and module-reachability checks](../logs/readiness-2026-11-17/remaining-memory-cli.xml)
  passed 36 tests. [Store and governance checks](../logs/readiness-2026-11-17/remaining-memory-core.xml)
  passed 93. A cross-repository revocation is refused by the store transaction.
  The audit still exposes the tombstone, and ordinary recall excludes it.
- The [clean-install test suite](../logs/readiness-2026-11-17/remaining-clean-install.xml)
  passed all five checks. The final source distribution and wheel built in an
  isolated build environment. A separate
  [final-wheel smoke test](../logs/readiness-2026-11-17/remaining-installed-smoke.json)
  installed the updated wheel in a fresh Windows environment and exercised the
  console entry points, scoped memory commands and sealed feature status from
  outside the source tree. The installed TUI also opened and exited cleanly in
  a dedicated scratch Git repository.
- The [stale-memory replay](../logs/readiness-2026-11-17/remaining-stale-memory.json)
  ran a scripted model in the real Docker verification loop. Both memory arms
  passed three of three, with zero worse outcomes in the paired comparison.
  Live-model memory effectiveness remains unmeasured.
- The [full candidate host run](../logs/readiness-2026-11-17/remaining-final-host.txt)
  started after the source changes. Live acceptance is still blocked. The
  local provider config is missing an API key, and the live eval has no model
  selected. No provider calls were made.

## Terminal shell redesign (2026-11-21)

The shell now starts with the composer focused and provider setup available
through `/login`. The slate-and-sea-glass palette applies to both the TUI and
the fallback REPL. The transcript keeps the most space at desktop widths.
Plan and context appear beside it as the run produces data.

- Viewed the real TUI render at [60 columns](../logs/readiness-2026-11-17/terminal-redesign/workspace-60.png)
  and [80 columns](../logs/readiness-2026-11-17/terminal-redesign/workspace-80.png).
  The [active run](../logs/readiness-2026-11-17/terminal-redesign/working-120.png)
  and [palette](../logs/readiness-2026-11-17/terminal-redesign/palette-120.png)
  previews use 120 columns.
- All four quick scripted journeys passed, covering a daily session,
  cancellation and resume, an unverified result, and hostile repository text.
  The Windows terminal smoke check opened and exited the TUI in a scratch
  Git repository.
- The [terminal regression suite](../logs/readiness-2026-11-17/terminal-redesign-recheck.xml)
  finished with 550 passed and one skipped.

## Conversation-first workspace

The second pass centers the actual composer on first launch and docks it below
the conversation on submit. At 120 columns the default gives 94 columns to
the transcript and 26 to run details. The plan can be opened with `Ctrl+5`.
The [landing](../logs/readiness-2026-11-17/conversation-redesign/landing-120.png),
[active session](../logs/readiness-2026-11-17/conversation-redesign/working-120.png),
[Quick open](../logs/readiness-2026-11-17/conversation-redesign/quick-open-120.png),
and [36-column split](../logs/readiness-2026-11-17/conversation-redesign/landing-36.png)
were captured from the actual TUI. The active session preview uses scripted
events. The four quick session journeys passed and a native Windows terminal
opened and exited the application in a scratch Git repository.

The [broad terminal run](../logs/readiness-2026-11-17/conversation-redesign-final.xml)
had 550 passing tests and one skip. Its sole failure still expected the
previous accent. After updating that assertion, the
[REPL suite](../logs/readiness-2026-11-17/conversation-redesign-repl.xml)
passed all 49 checks. The final contrast and 256-color adjustments passed all
62 [theme and aesthetic checks](../logs/readiness-2026-11-17/conversation-redesign-final-theme.xml).

## Contrast and spacing refinement

The ice-blue and rose palette was chosen after rendering four alternatives
against the same launch and live states. The updated
[launch](../logs/readiness-2026-11-17/tui-contrast/final-landing-120.png),
[active session](../logs/readiness-2026-11-17/tui-contrast/final-working-120.png),
and [49-column split](../logs/readiness-2026-11-17/tui-contrast/final-working-49.png)
are actual TUI renders. The active previews use scripted journal events.

There were 551 distinct passing checks and one skip across the
[interaction run](../logs/readiness-2026-11-17/tui-contrast/interaction.xml)
and [focused rerun](../logs/readiness-2026-11-17/tui-contrast/final-focused.xml).
The focused rerun supersedes the interaction run's earlier expectations
about the announcement band. All four scripted session journeys passed,
and the native Windows launch opened and exited cleanly.

## First useful task (2026-11-22)

Neo now opens model setup with Enter from the initial workspace. A failed
model check returns focus to its field. The connection flow and both
inference paths preserve the full OpenRouter model ID. A real LiteLLM
round trip against a loopback fixture demonstrated a rejected model, a
successful correction, and a ready-to-edit read-only prompt. The
[OpenRouter picker](../logs/readiness-2026-11-17/first-task/openrouter-84.png)
and [connected workspace](../logs/readiness-2026-11-17/first-task/ready-for-first-task.png)
are actual TUI renders.

The explicit `/ask` path now carries the selected endpoint into the
kernel. The local HTTP fixture requested a real repository read and
returned an answer after receiving the file contents. Both the
[84-column answer](../logs/readiness-2026-11-17/first-task/first-answer.png)
and [44-column keyless answer](../logs/readiness-2026-11-17/first-task/first-answer-keyless.png)
show the completed response and the way back to its trace. The fixture
also reopens the file-read record with `/trace` and checks that the footer
returns to idle controls. Provider exception tests check that echoed keys
are redacted before error text reaches a reader or the journal.

The [broad regression run](../logs/readiness-2026-11-17/first-task-regression.xml)
passed 531 checks, with two skips and one Docker case deselected. The
[final UI and authentication rerun](../logs/readiness-2026-11-17/first-task-release-ui.xml)
passed 198 checks with two skips. The
[routing and authentication follow-up](../logs/readiness-2026-11-17/first-task-release-routing.xml)
passed 324 checks, with two skips and one Docker case deselected. The
[submission and setup checks](../logs/readiness-2026-11-17/first-task-release-submit.xml)
passed 179 checks with one skip. The
[terminal and kernel release checks](../logs/readiness-2026-11-17/first-task-terminal-release.xml)
passed all 406 checks. The native Windows launcher rendered both theme
accents and exited cleanly. All four
[scripted session journeys](../logs/readiness-2026-11-17/first-task/final-journeys/20261122-171732-044300)
passed. Live OpenRouter authentication and sustained use on a real
project remain to be validated.

## Edit, review, and reopen (2026-11-22)

On Windows, a standard Build turn read a source file, presented the
proposed replacement, and waited for approval. The fixture checked the
original file contents while the prompt was open. After approval, Neo
applied the edit and recorded a passing target test and full regression
suite. The run remained labeled Build and its verification appeared in
the conversation. The model returned scripted responses over the local
HTTP endpoint through LiteLLM.

A separate Neo process listed the saved run as verified. Selecting the
run and opening `/diff detail` showed its actual Git change, with no new
model request. Typed edit previews expose the approval keys in a narrow
terminal and default to rejection on blank Enter. Diff detail applies
add/remove styling as each page is opened.

[Approval](../logs/readiness-2026-11-17/edit-review-return/approval.png)
· [Completed build](../logs/readiness-2026-11-17/edit-review-return/completion.png)
· [Reopened diff](../logs/readiness-2026-11-17/edit-review-return/reopened-diff.png)
· [Run receipt](../logs/readiness-2026-11-17/edit-review-return/windows-sdk-final.json)

All 394 [terminal, projection, and trace regressions](../logs/readiness-2026-11-17/edit-review-return/terminal-release.xml)
passed. The four [scripted session journeys](../logs/readiness-2026-11-17/edit-review-return/scripted/20261122-212320-026384/journey.json)
also passed. Interruption recovery in the scripted suite and reopening a
completed result in the HTTP fixture are separate checks. A live-provider
run through interruption and checkpoint resumption remains pending.
