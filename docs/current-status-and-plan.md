# Current status and daily-driver plan

The [daily-driver acceptance checklist](daily-driver-readiness.md) tracks the
integration receipts. The walkthrough and execution order below are current as
of 2026-11-20. The original checkout audit starts further down.

## Product walkthrough and current execution order

I opened Neo 0.3.0 against a fresh Windows Git repository. The line-mode REPL
handled `/help`, `/status`, `/diff`, `/files`, `/doctor`, and `/quit`. File browsing
found `totals.py` and its `total` symbol. The empty-state commands reported an
idle session and no agent diff. First launch scaffolded `.neo/` and `.gitignore`
in the scratch repository. The native full-screen frontend
also opened in an 80-column terminal with `TERM=xterm-256color`. The REPL
startup mixed provider setup guidance with an internal context breakdown, and
the full-screen header showed `router (adaptive)` before a model was selected.

The [scripted full-screen walkthrough](../logs/readiness-2026-11-17/owner-walkthrough/20261120-203000-004188/journey.json)
passed four scenarios covering a failed edit and recovery, cancel/resume,
unverified completion, and display of hostile repository content. It exposed
silent resume and misleading journal warnings. The terminal follow-up below
has the post-fix replay.

The checkout progressed from 79 collection errors to a runnable integrated
product with a shared verification decision, protected edit and cancellation
paths, a sealed feature CLI, and wired search, skills and model routing. The
[deterministic daily-driver matrix](../logs/readiness-2026-11-17/current-full-daily-driver.json)
passed 52 arms and observed 16 of 17 required capabilities. The
[latest full host run](../logs/readiness-2026-11-17/host-after-stabilization.txt)
passed 8,901 tests with 35 skips and four failures. It cleared the previous
seven failures and surfaced exact-file search engine selection, cold palette
latency, and two PyPI-dependent checks. Live-model quality, the rate of manual
repair, and routing cost and success remain unmeasured on this checkout.

The [Docker canary](../logs/readiness-2026-11-17/owner-docker-canary.json)
completed a verified fix with a scripted model. This exercised real Docker and
verification during the walkthrough.

Use the following order to implement the existing A–F plan. Each row gives the
evidence required to advance.

| Order | Work | Evidence required |
| --- | --- | --- |
| 1. Stabilize the current checkout (A, E) | Restore ripgrep for explicit-file search while retaining scope, glob and file caps. Profile cold palette construction. Recheck the PyPI failures and distinguish a network outage from a fetch or repair defect. | Focused regressions, then a full candidate host run with documented environmental outcomes. |
| 2. Make the first session legible (B, E) | The TUI now shows provider setup, has a compact opening and keeps context details on demand. Resume and recognized journal events have visible receipts. Continue with the live setup-to-first-verified-change journey, then tune composer, diff and approval ergonomics using that session. | A repeatable Windows walkthrough from first launch through provider setup, interruption, resume and diff review. |
| 3. Pilot regular coding tasks (B, E) | Use an approved provider and spend cap. Start with read-only repository Q&A and a small independently verified change, then exercise feature work, refactor, test authoring and review. Record edits, verification, cost and human corrective follow-ups. | Retained receipts for sampled real work and a measured manual-repair rate. |
| 4. Prove continuity in the daily engine (C, D) | Finish memory governance, retrieval and context-reset reachability. Walk one sealed feature across three bounded sessions, interrupt a session and verify the final state independently. | Actual entry-point traces that demonstrate eligible memory, preserved constraints and an oracle-backed final outcome. |
| 5. Measure routing and qualify a release (F) | Compare adaptive routing with fixed-model baselines on the same held-out live tasks. Rebuild and test the selected candidate in a clean installation. | Comparable task success, observed usage and pricing, and a reviewed release candidate that clears its gates. |

Step 1 started during the walkthrough. Explicit-file search now uses ripgrep
when available, honors the glob and retains case-insensitive matching. The
palette now classifies its 60 visible indexed sessions once each. In the
300-session fixture, the two local profiles showed 600 and 60 calls to
`session_status` and returned the same 737 entries. Both PyPI-dependent tests
passed on rerun. The original fetch failure remains in the full-run receipt.

The terminal follow-up replaced the full-screen startup hero with a compact
workspace orientation, shortened footer hints, and removed rotating jokes
from live model progress. `/resume` acknowledges the requested task, and the
activity rail no longer labels `plan` or `verify_skipped` as unreadable.
Screenshots at [62 columns](../logs/readiness-2026-11-17/terminal-ux/opening-62.svg),
[80 columns](../logs/readiness-2026-11-17/terminal-ux/opening-80.svg), and
[120 columns](../logs/readiness-2026-11-17/terminal-ux/opening-120.svg) show the
opening state. The [new terminal journey](../logs/readiness-2026-11-17/terminal-ux/20261120-213842-008352/journey.json)
passed all four scenarios without registered gaps.

On 2026-11-21, the [Docker continuity test](../logs/readiness-2026-11-17/remaining-continuity.xml)
verified three sealed feature sessions across an interruption and confirmed
that later sessions received the original constraint and verified feature IDs.
Operator memory audit and repository-scoped revocation are mounted through
the CLI. Live-model effectiveness, broader memory lifecycle integration,
manual corrective follow-ups, and routing proof remain open.

Reviewed 2026-11-17. Product objective: a general coding assistant you can use
every day for implementation, investigation, debugging, refactoring, testing,
and review. Bug fixing is one workflow and an evaluation surface.

## The most important finding: there are two different project states

The active checkout started clean on `main`, commit `ddc844c`. Much of the
work described by `INTERFACES.md` was absent there. The local `_staging`
branch, commit `4127c60`, contains that work. Their merge base is `aaef609`;
the branch comparison reports 307 files changed, 238,983 insertions and
3,304 deletions. These are branch-diff counts, not a quality measurement.

This explains why reading the handoffs alone produces a false understanding
of the runnable product. Before this review's repairs, `main` could not
import `shared.types`: it referenced security functions present on `_staging`
but absent on `main`. Initial pytest collection reported 79 errors.

An isolated export of `_staging` is at `Temp/status-staging/`. It has been
inspected and tested without switching branches or merging the whole branch.
Treat that directory as a disposable audit copy, not the next source of truth.
Recover implementations from the recorded Git commit, not from test artifacts.

**Do not rebuild the missing P3 features from scratch.** Reconcile the existing
work first. Conversely, do not merge every file simply because its handoff says
it passed. Both branches contain real defects and unfinished integrations.

## Architecture knowledge transfer

| Layer | Responsibility and current shape |
|---|---|
| `cli/` | Textual TUI, REPL, headless entry, config/auth, sessions, approvals, trace projection, review and extensions surfaces. There is already substantial daily-use functionality. |
| `harness/` | Repository retrieval, context compilation, tool catalog, editing, skills, planning, general tool loop, verifier-gated fix loop, structured state and repair. |
| `harness/agent_kernel/` | Run/session identity, strategy dispatch, model gateway, policy decisions, tools, conversation, checkpoints, event journal and completion. It is intended to be the shared kernel. |
| `execution/` | Docker boundary, workspace safety, baseline/target/regression/flake verification and independent evidence. Approval and containment are separate concerns. |
| `runtime/` | Worker scheduling, checkpoint supervision, provider access/resilience, budget accounting, model capabilities/routing, orchestration and worktrees. Later middleware/lineage work is mostly on `_staging`. |
| `memory/`, `mcp_server/` | Tree-sitter structural graph and SQLite decisions exposed to the harness and external MCP clients. `_staging` adds FTS search, snapshots, inbox/governance, extraction/consolidation and feature-ledger storage. |
| `shared/` | Contracts, trust boundaries, approval primitives, tracing and other bottom-layer authorities. |
| `integrations/`, `extensions/`, `agent_sdk/`, `acp/` | MCP/deferred tools, skills/plugins/hooks, programmable/server clients and editor protocol adapters. |
| `evals/`, `tests/`, `scripts/` | Deterministic regression matrices, trust/evidence gates, subsystem tests and release checks. A scripted-model pass proves machinery, not frontier-model coding quality. |

The active checkout now registers `daily`, `verified_fix`, `planning`,
`question`, `research`, and `agent_step`. The unsafe duplicate legacy loop is
removed. Its API/config spelling remains a deprecated alias for contained
`agent_step` execution; journals record the actual engine. The default is
still `daily`. Three completion-mint sites remain, so the doctrine's single
authority is still an integration requirement.

The authoritative per-task journal is `logs/<task>/trace.jsonl`. The shared
trace overlay is adjacent under `_trace/`. Structured state, checkpoints,
conversation continuity, code memory and learned decisions have different
purposes; they should not be collapsed into a chat-history blob.

## Phase status

The phases folder is the more relevant product roadmap than the original
bug-fixing-oriented spec. Its five-slot ownership map supersedes the older
four-terminal framing for an explicitly launched phase wave. This review is
an integration audit, not an assertion that a new five-terminal wave ran.

| Phase | Evidence-based status |
|---|---|
| P0 foundation | Significant measurement/security/tracing infrastructure exists. Baseline imports and collection were broken on `main`; repaired in the first integration below. A docs/CI consistency pass is not a functional certification. |
| P1 daily usable | TUI/REPL, configuration, sessions, tools and routing exist. Selected daily/harness tests pass. Trust Ladder on `main` is `MEASURED_RED`; there is no new readiness claim. |
| P2 trusted execution | Unsafe legacy loop removed; contained step dispatch, protected-test inspection and guard integration are host-tested. Fresh scripted daily path passes 10/10 real upstream tasks with Docker. Three completion-mint sites, engine policy parity and full release/provider certification remain outstanding. |
| P3a memory/compaction | Substantial implementation on `_staging`, with 311 selected tests passing and one skip in this review. The checked-in historical G3a report is RED because a live-provider lane was blocked. Its Docker-backed scripted experiment found no demonstrated memory benefit and documented harm from stale memory. That experiment was not rerun here. |
| P3b tools/skills/prompts | Implementation and measurement code exists on `_staging`; 194 selected tests pass. The fresh go/no-go probe is non-vacuous: a scripted model that searches retains capability; one that never searches loses deferred tools. This does not prove live-model discoverability or a net product win. Recorded competing deferral authorities still need reconciliation. |
| P4 long horizon | Work exists beyond P3b: initializer/feature ledgers, read-before-edit, middleware, lineage/worktrees and W2 probes on `_staging`. 91 selected ledger/multi-session tests pass. Handoffs still identify production reachability gaps; a bounded registry/session experiment is not proof that the daily agent autonomously finishes work across sessions. |
| P5 developer experience | Some P5/W1 harness work is already present on `_staging` (vision gating, diagnostics, retract). The complete daily UX, all panes and their live mounts are not certified by this review. |
| P6 routing proof | Model-routing infrastructure and historical ablations exist. No fresh paid/live-provider quality or cost comparison ran. Revalidate on the integrated engine rather than inheriting old headline numbers. |
| P7 ship | Not ready to certify. Source declares 0.3.0; publication statements in older docs are historical and were not checked against external registries. No release, upload, tag or push was performed. |

“P3b is implemented on another branch” and “P3b passed its complete product
gate” are different statements. Only the first is established here.

## Fresh verification and its limits

Raw receipts are under `logs/status-review-2026-11-17/` (gitignored). Counts
below overlap; do not sum them into a unique test total.

| Checkout / check | Result |
|---|---|
| `main`, initial collection | 79 collection errors, including missing security ingress APIs |
| `main`, after minimal startup repair | 2 remaining collection errors: absent corpus constants and `shared.skipset` |
| `main`, after bounded shared integration | Full collection exits 0; combined shared/startup/repair selection: 197 passed, 4 skipped |
| `main`, shared foundation plus graph compatibility | 94 passed, 1 skipped |
| `main`, final source-policy/completion/AST/skip/import-without-runtime regressions | 117 passed |
| `main`, harness/kernel/tool/context selection | 226 passed, 2 skipped |
| `main`, memory/MCP/state selection | 74 passed, 2 skipped, 1 failed: `phase4_measure` imports absent `harness.long_horizon` |
| `main`, router/ensemble/execution selection | 162 passed, 11 skipped, 2 failed: UTF-8 BOM broke runtime AST checks; subsequently repaired, all 15 signature checks pass |
| `main`, CLI/config/session/ACP/skills selection | 328 passed, 2 skipped, 3 failed: skill planner/event expectations were not reached; Docker was unavailable, so these are not evidence of isolated skill matching defects |
| `main`, focused startup/kernel/compatibility/repair selection | 115 passed |
| `main`, verification wiring plus new regressions | 22 passed, 13 skipped, 1 failed on an unconditional real-Docker path |
| `main`, mint-site pins plus new regressions | 28 passed, 6 failed: pins describe the removed legacy engine while `main` still contains it. Single-mint completion is not established. |
| `_staging`, full collection | Exit 0, with collection warnings; not a full-suite run |
| `_staging`, selected P3a memory tests | 311 passed, 1 skipped |
| `_staging`, selected P3b tools/prompt tests | 194 passed |
| `_staging`, selected P4 ledger/multi-session tests | 91 passed |
| `_staging`, selected security tests | 206 passed, 4 skipped |
| `_staging`, broader sweep (`--maxfail=12`) | 168 passed, 3 skipped, 12 failed; stopped at the failure cap, not a completed full-suite run |
| `_staging`, tools go/no-go | Non-vacuous mechanism probe; search behavior determines capability retention |
| `main`, eval task self-check | 14/14 CLEAN; host task validation, not the Docker matrix |
| `main`, documentation and CI-lane consistency | Both pass; these check declared structure, not all claims' present behavioral truth |
| `main`, wheel packaging | Isolated build passes; command-arity JSON is present and extracted-wheel policy/Task smoke passes |

During the initial audit Docker's Linux-engine pipe was unavailable. Docker
was started for the subsequent engine continuation below; its receipts are
separate. No live-provider quality lane is claimed, and no credentials were
probed or printed. Full-suite and release certification remain outstanding.
Timing from concurrent audit jobs must not be published as a latency benchmark.

The staged broader sweep stopped at 12 failures. They include terminal/aesthetic
layout assertions, a real timeout being reported as `failed`, and old agent-loop
tests still requesting the removed `legacy_agent` strategy. Some are stale tests,
some are product defects; classify each before changing code or expectations.
The export demonstrates substantially more completed work, not a clean release.

The AST inventory initially found 11 unresolved absolute local import modules
and 67 absent contract file references on `main`. `_staging` had no unresolved
absolute local module imports and only two absent references, one to the
deliberately removed legacy module. These are conservative static findings:
optional imports and historical references need adjudication, not automatic
code generation. The audit excludes relative-import/symbol validation and
cannot certify runtime correctness.

## Work started in this review

1. Recovered `shared/security.py`, `shared/security_corpus.py`, and
   `shared/skipset.py` from `_staging` commit `4127c60`, after isolating and
   testing the existing implementation. This replaces the initial minimal
   ingress repair; it is not a second security implementation. Also recovered
   `shared/policy_lang.py` and its command-arity JSON, declared that JSON as
   package data, and recovered the code graph's shared skip-set variant.
2. Added regressions for startup, issue delimiter escape, source-mode precedence,
   payload-free receipts and invalid configuration. They found an additional
   staging defect: wildcard/invalid source modes could silently fall back to
   `flag`. Both issue and repository-instruction policies now use the common
   fail-closed parser for explicit overrides.
3. Tightened daily completion: absent regression evidence cannot mint verified
   completion. Preserved object verifier errors through normalization.
4. Tightened the fix adapter: error-bearing verifier evidence cannot mint
   verified completion, and the error remains visible in the receipt.
5. Removed the leading UTF-8 BOM in `runtime/session_durability.py`; all 15
   runtime signature checks now pass.
6. Added `python -m scripts.checkout_audit --out logs/<task>/inventory.json`
   for repeatable static inventory without importing or executing product code.

No permanent feature stub, provider call, default-engine switch, branch merge,
commit, publication or deployment was introduced.

## Execution plan toward a daily driver

### Terminal experience

#### First useful task

I would pick a different agent for a real task in the previous build. Neo had
a strong keyboard foundation, but the first screen offered a generic prompt
while model access was still missing. Setup exposed implementation terms,
recommended retired models, and sent failures to the API-key field. Live
output made it easier to see that the engine was busy than to understand
what the developer could do next. Completion evidence deserved a clear
path back to the code.

The DevEx framework identifies feedback loops, cognitive load, and flow as
different dimensions. The Microsoft study also points to agency. GitHub's
Copilot research measured reported satisfaction and flow separately from
time on task. METR's early-2025 controlled study is a reason to measure
actual work too. The design inference for Neo is to make the first useful
result reachable, keep the user's choices reversible, and give results one
clear route to review.

1. Connect from the first screen with Enter. Keep the workspace available
   through Escape, and let an already connected developer preview a real
   read-only prompt before submitting it.
2. Make connection failures actionable. Preserve the model and endpoint
   when stepping backward, return to an unavailable model field, cancel a
   pending check without writing credentials, and share the model route
   between setup and inference.
3. Offer review and trace at the point a completed run produces changes.
   Keep verifier language tied to the recorded evidence. Show completed
   read-only answers in the conversation with a link to the run details.
4. Validate the keyboard path, a real SDK request against a local fixture,
   failure recovery, and normal session journeys. Follow through from the
   first prompt to a completed answer so a passing connection check
   cannot hide inference routing problems. Evaluate sustained preference
   over real tasks on the developer's provider.

[DevEx framework](https://doi.org/10.1145/3610285) ·
[Microsoft developer workday study](https://www.microsoft.com/en-us/research/publication/today-was-a-good-day-the-daily-life-of-software-developers/) ·
[GitHub Copilot research](https://github.blog/news-insights/research/research-quantifying-github-copilots-impact-on-developer-productivity-and-happiness/) ·
[METR controlled study](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)

#### Visible workspace revision

The previous accents occupied small areas of the launch screen. The
current default uses a violet canvas and workspace panel, with amber
for keyboard actions. A filled Neo label and a violet panel edge make
the new layout recognizable on opening. The composer and primary action
remain visible down to the 44-column, 12-row test viewport.

The checkout resolved the built-in default with no palette overrides.
A Windows terminal launch from the repository emitted the new truecolor
values after clearing the shell's `NO_COLOR` setting. The
[launch screenshot](../logs/readiness-2026-11-17/violet-launch/launch-84x26.png)
and [narrow answer](../logs/readiness-2026-11-17/violet-launch/first-answer-keyless.png)
were captured from the running TUI.

#### Contrast and layout refinement

OpenCode's sidebar and grouping settings, Codex's pinned composer and expandable
output, and Warp's command blocks illustrate three ways to keep detail close
without filling the reading area. Claude Code exposes deeper output through
interactive controls. Crush and Amp demonstrate how a small amount of color
can give a terminal product a distinct identity. LazyGit's dedicated panes
work for many simultaneous Git objects. A coding conversation benefits from
fewer persistent panes and a clearer reading order.

Rendered the same Neo launch and active states with four pairs. On the raised
slate surface `#242D39`, ice blue and rose measured 9.03:1 and 7.40:1, with
149° of hue separation. Teal and gold felt closer to warning colors, violet
and lime felt sharper during sustained activity, and blue and coral left less
visual separation from errors. Ice blue and rose gave the cleanest two roles
in this comparison.

1. Use ice blue `#83DEED` for input and commands and rose `#F6A6C4` for live
   progress. Use `#131820`, `#1B222C`, and `#242D39` for surfaces, with pale
   neutral text. Keep error, warning, and success legible through words and
   markers as well as color.
2. Put the two launch actions on one line when they fit. Leave keyboard
   focus at the composer, shorten the footer, and reduce the visual weight
   of the inspector.
3. Use one visible row for routine progress and keep explicit announcements
   when a task starts, a tool needs attention, or an outcome is ready.
   Keep the existing terminal font with weight and spacing for hierarchy.
4. Compare actual renders at normal and split dimensions and exercise
   focus, resize, cancellation, and verification state.

[OpenCode settings](https://opencode.ai/docs/cli/config/) ·
[Codex fullscreen](https://github.com/openai/codex/discussions/49129) ·
[Warp blocks](https://docs.warp.dev/terminal/blocks/) ·
[Claude Code interactive mode](https://code.claude.com/docs/en/interactive-mode) ·
[Crush](https://github.com/charmbracelet/crush) ·
[Amp](https://ampcode.com/news/towards-a-new-cli) ·
[LazyGit](https://lazygit.dev/) ·
[Catppuccin style guide](https://github.com/catppuccin/catppuccin/blob/main/docs/style-guide.md) ·
[W3C text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

[Ice blue and rose](../logs/readiness-2026-11-17/tui-contrast/study-ice-rose-active.png) ·
[Teal and gold](../logs/readiness-2026-11-17/tui-contrast/study-teal-gold-active.png) ·
[Violet and lime](../logs/readiness-2026-11-17/tui-contrast/study-violet-lime-active.png) ·
[Blue and coral](../logs/readiness-2026-11-17/tui-contrast/study-blue-coral-active.png)

The previous redesign improved contrast and readability but still gave the
UI the visual structure of a dashboard. OpenCode's first screen makes the
prompt the focus. Claude Code layers shortcuts and details around the
conversation. Codex's fullscreen design and tool-output feedback show the
value of compact summaries with details available for inspection. Crush and
Amp illustrate how a small visual identity can make a terminal tool feel
recognizable. Public feedback on OpenCode's sidebar also makes a case for
preserving space in split terminals.

1. Put the actual composer in a centered first-use workspace and keep that
   widget through the transition to the conversation. Use the terminal's
   monospace font, weight and position for hierarchy, and a small Neo mark.
2. Use charcoal `#14171E`, raised charcoal `#1B2029`, cool slate `#252B38`,
   periwinkle `#BBC0F3`, light text `#ECEEF5`, and muted text `#A9B1C5`.
   Use surface changes for separation and reserve saturated color for state.
3. Give the transcript the space by default, reveal the plan at wider
   viewports or through the existing control, and keep indexed activity in
   `/feed` and `/trace`. Use the same surface language in Quick open.
4. Inspect launch, live work, Quick open, and a terminal split. Exercise
   resize, focus retention, verification state, and cancel/resume.

[OpenCode's first screen](https://opencode.ai/) ·
[Sidebar feedback](https://github.com/anomalyco/opencode/issues/20774) ·
[Claude Code interactive mode](https://code.claude.com/docs/en/interactive-mode) ·
[Codex fullscreen design](https://github.com/openai/codex/discussions/49129) ·
[Codex tool-output feedback](https://github.com/openai/codex/issues/39903) ·
[Crush](https://github.com/charmbracelet/crush) ·
[Amp CLI design](https://ampcode.com/news/towards-a-new-cli)

### Continuation: trusted inspection and remaining adapter verification

The protected-read regression was present in four layers: kernel policy,
execution policy, workspace reads and search filtering. Configured mutation-
protected paths can now be inspected through all four. Intrinsic secret/VCS/
artifact guards and explicit denies remain. Read-only effect is checked against
the tool catalog, so a caller cannot relabel a write to bypass protection.
The real daily loop can read a protected test and still refuses to edit it.
The broader selection passed 178 tests with 1 skip, including kernel, tools,
workspace and compatibility tests; no Docker/provider quality was measured.

The legacy adapter's missing-regression/error loophole is tightened too:
supplied invalid evidence fails; absence of a verifier remains unverified.
The subsequent engine integration below removes that adapter entirely.

The staged timeout failure is diagnosed: `_staging`'s
`runtime.turn_policies._wall_clock` interprets `max_wallclock_s <= 0` as
unbounded, while the current daily kernel treats explicit zero as immediate
timeout. The staged zero-budget test therefore calls its empty scripted model
instead of timing out. Resolve this configuration-contract difference before
integrating middleware; do not relax the current timeout test to hide it.
The following continuation resolves this difference.

### Continuation: contained engine dispatch and guard integration

Recovered the existing stepped adapter/kernel changes from staging 4127c60,
preserving the active verification/read-protection fixes. Removed the old
general-agent loop and `agent_kernel/legacy.py`; retained compatibility shims
so old settings call contained `agent_step` with a deprecation receipt.
`run_agent_kernel` also delegates to the common dispatcher. The obsolete
kernel-enabled flag cannot override a named strategy. General results use
canonical statuses and retain errors and model-call receipts.

Integration found and repaired a staged contract mismatch (`repository_path`
versus `repository_identity`), duplicate terminal events, absent callback
unification, incomplete resume checkpoint integration, dropped pre-start
steering, and installed plugin verbs omitted from the parser. Checkpoint
identity blocks unrelated resumes; pristine/original files and owned changes
survive continuation. Approved plan/session context reaches daily and stepped
models. Cancellation during a model call wins over DONE.

Recovered the runtime middleware/policy library and its pure test-protection
dependency. Only clock, spend and cancellation are integrated into agent_step
here. None is unbounded at that middleware API; explicit zero expires before
model spend. Scheduling preserves zero ceilings and resolves against the same
shared engine registry. Full P4/daily middleware wiring remains outstanding.

The removed production host-stub import pin now passes and is promoted to
INVERTED_PINS. The empty known-failing list has an explicit explanation rather
than an implicit suppression. Both mint-site audits now pin the observed count
of three; the fix adapter's error rejection is pinned as a passing invariant.

Fresh receipts in `logs/engine-integration-2026-11-17/`:

| Check | Result |
|---|---|
| Engine, adapter, kernel, scheduling, gate and evidence integration | 205 passed, 1 skipped |
| Pure matrix, mint, source safety, known-pin and hook selection | 183 passed, 3 skipped |
| Final receipt/purity/guard/entrypoint checks | 36 passed |
| Audit, evidence, protected-read and CLI surfaces | 80 passed |
| Full collection after shadow follow-up | 8,242 tests, no collection errors |
| Real Docker fixture prompt regression | Five tasks x eight arms: CLEAN, 0 regressions |
| Eval task self-check | 14/14 CLEAN |
| Isolated source distribution -> wheel build | Both artifacts built; removed engine absent, new runtime dependencies and policy data present |
| Extracted-wheel engine smoke (`python -I -B`) | Correct module origin, agent_step dispatch, unverified completion, model-call receipt |
| Shadow follow-up: workspace, read and retrieval regressions | 104 passed, 1 skipped |
| Final post-fix wheel smoke | Removed engine absent; actual extracted-wheel engine and source-guard controls pass |

The fixture matrix uses deterministic model boundaries and the real sandbox
and verifier; it is machinery evidence, not model-quality evidence. No live
provider or full 12-task prompt matrix was run. Module prompt constants are
unchanged. Full trusted-execution/release cutover is not claimed.

The initial four skips are explicit: the gate unit suite lacked its default clone
cache; two older real-adapter cancellation fixtures have no injected token;
one host cannot create symlinks. Direct kernel-token cancellation now has a
passing integration test. The skipped task-source control was subsequently run
against the fresh pinned cache and passed. The remaining skips are not coverage.
The first non-isolated packaging attempt lacked setuptools in the task venv;
the subsequent isolated build installed the pinned backend and produced the
artifacts verified above. A stale legacy.py in the ignored local build cache
was moved to the receipt directory as legacy-build-cache.py.bak. The fresh
source-distribution build already excluded it; archiving the generated copy
also prevents a later incremental wheel build from carrying it forward.

The first upstream shadow attempt blocked all 20 runs because cached clones
did not match pinned revisions. Separate checkouts at the five exact upstream
commits were prepared under the system temp directory. The rerun preserves the
reference clones and uses the shipped default profile and both actual engines.

| Real upstream Docker run | Verified and behavior-correct | Reference clone mutations |
|---|---|---|
| Initial pinned comparison, agent_step (historical arm label legacy) | 10/10 | 0 |
| Initial pinned comparison, daily | 8/10; both Bottle tasks refused edits | 0 |
| Separate post-fix daily run, all ten tasks | 10/10 | 0 |

Reports: `shadow-pinned-report.json` and `shadow-followup-report.json` under
the continuation receipt directory. These use five repositories at exact pinned
commits, real pristine/defective/post-edit tests and independent behavior probes,
scripted models, default shipped policies, and no live provider. The post-fix
run used separate worker processes, three at a time, so mutable model-boundary
overrides were not shared. Concurrent timing is not a latency benchmark.
The final code's wheel was rebuilt and its extracted modules/engine/source
guards smoke-tested. The graph was refreshed after the follow-up code changes.

The pinned comparison found two Bottle failures in the daily arm: the source
scanner mistook a computed `password = request.auth` reference for a credential,
so an unrelated source edit was refused. Verification correctly stayed failed.
The trace also exposed a real-ripgrep decoding defect (`str(mapping).get`).
Both are repaired with regressions. The source scanner exempts only AST-proven
Name/Attribute load spans in valid Python; credential literals, comments,
malformed source, non-Python files and exact edit fragments remain guarded.
The initial failure report is retained. A separate post-fix daily-only rerun
checks all ten tasks on the new code rather than overwriting the failures.

### A. Reconcile and establish one runnable baseline — in progress

- Inventory `_staging` by integration unit and recover existing implementations
  with their tests and handoffs. Preserve newer `main` edits; do not copy every
  file over the branch indiscriminately. Carry this review's safety fixes forward.
- Finish the shared-foundation integration, then memory/context, tools/skills,
  runtime/policy, and the CLI consumers. Check contracts before each boundary.
- Resolve collection/import errors and adjudicate every red test. Update inverted
  pins when an actual gap closes; never hide failures or change the baseline
  merely to turn a lane green.
- Finish the single verification authority: migrate all three remaining mint
  sites through one dependency-light evidence decision, and update AST pins
  across the shared/kernel/step boundary in that same change. Preserve target
  AND regression AND non-flaky AND error-free evidence; reject malformed terms.
  Engine compatibility migration and contained dispatch are now integrated.
- Close agent_step's typed-policy/capability-surface parity with daily before
  advertising interchangeable engines. The actual default remains daily.
- Separate reading protected tests from modifying independent verification
  evidence; scope infrastructure protection to the actual harness state rather
  than banning arbitrary user directories named `harness` or `runtime`.
- Validate Docker explicitly when available. Provider checks must be intentional,
  bounded and credential-redacted; an unavailable lane stays blocked.

Exit: clean collection, passing required host lanes, known gaps explicitly
recorded, and a documented integrated source revision. No new feature phase
is declared complete before its own gate passes.

### B. Prove the everyday coding loop

A Windows walkthrough now covers a real workspace edit, approval,
target and regression checks, and reopening the saved diff. The model
responses were scripted at the HTTP boundary. See the
[edit, review, and reopen evidence](daily-driver-readiness.md#edit-review-and-reopen-2026-11-22).

Make a small, repeatable real-work corpus spanning repository Q&A, a new
feature, cross-file refactor, debugging, test creation, change review and
interrupted work. Include existing Python repositories of different sizes and
a Windows terminal path. Use the current model/provider interfaces.

Exercise plan -> inspect -> edit -> run/check -> review through TUI, REPL and
headless entry. Measure task correctness, unwanted changes, manual repair,
approval interruptions, retries, cost when priced, and first useful response.
Question/review tasks need honest read-only outcomes, not compulsory bug tests.
Normal development must be able to author tests while independently protected
verification evidence remains protected; these must be distinct concepts.

Exit: repeated real-model sessions on ordinary development work, with observed
outcomes and failures retained. Scripted doubles remain the regression floor.

### C. Close P3's effectiveness and integration gaps

- Memory: ensure detected-stale/retracted memories stop reaching decisions;
  prove the inbox, provenance, bounds and revocation are on production paths.
  Re-run the stale-memory harm task before claiming memory improves quality.
- Compaction: preserve objectives, constraints, working state and recoverable
  source references across actual daily-loop resets, cancellation and resume.
- Tools: choose one deferral authority, measure prompt/schema cost and discovery
  overhead on the actual request, and test description-based discovery with
  real models. Keep common operations eager when measurements justify it.
- Skills: prove metadata/path triggers and body loading reach the real loop;
  measure misses as well as token savings. Do not inflate the system prompt to
  compensate for a missing call site.

Exit: production reachability tests plus quality/non-regression measurements.
An honest negative is acceptable evidence, not a reason to ship the mechanism
as a default optimization.

### D. Finish P4 through the actual daily engine

Wire initializer, durable feature/progress ledgers, independent evidence,
read-before-edit and middleware at their real integration points. Drive at
least three genuinely separate bounded agent sessions with interrupted work
and retained constraints. Test isolated worktrees/subagents under failures.
Keep ledgers from editing their own success criteria.

Exit: independent end-to-end feature verification after cross-session work,
with measured rework and constraint retention. A standalone registry demo or
scripted direct writer is insufficient.

### E. Finish P5 around daily friction

Prioritize onboarding/provider setup, predictable approvals, readable progress,
searchable sessions, cancellation/resume, useful diff review/undo, responsive
terminal input, diagnostics and coherent tool discovery. Wire existing surfaces
before adding more. Verify with actual PTY/Windows evidence, not only widget
tests. Keep the design and exposed concepts consistent across entry points.

Exit: a recorded week of ordinary dogfooding (or explicitly labeled simulation),
with a friction log, measured manual intervention and fixed recurring problems.

### F. Routing proof and shipping

Only after the integrated loop is stable, compare routing against fixed-model
baselines on the same real tasks/providers with repetitions, true pricing or
explicitly unpriced receipts, and held-out evaluation. Then run the P7 release
lanes on the reviewed candidate: clean-room install, packaged entry points,
Docker/provider lanes, docs reconciliation, provenance and artifacts.

The target is demonstrated usefulness and reliability. Matching another
harness's feature checklist is not, by itself, evidence of daily-driver quality.
