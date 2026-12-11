# Completed live check: calculator in AI-DLC Studio

**Result, 2026-12-11:** The existing `261211-integer-add-contract` intent reached `WORKFLOW_COMPLETED`. Seven Crew workers completed; human plan and stage approvals, delegated implementation, independent reviews and the calculator and simulator tests are recorded. The [integration record](../integrations/aidlc-crew/README.md#calculator-worker-pilot-2026-12-11) describes the results and limits. The following instructions are the preserved pilot runbook, not a request to repeat the paid workflow. Any new paid run requires its own purpose and authorization.

Use the active Crew 0.13.0 gateway and Studio 2.0.1. The session, scope and receipt checks for ordinary specialists reuse the reviewer path and AI-DLC's native audit. The rollout and offline evidence are in the [integration record](../integrations/aidlc-crew/README.md).

Use **CrewLab**, the existing test project in Studio, and its **default** AI-DLC space. The calculator input files are under `fixtures/calculator/`. The project-owned **calculator-pilot** scope keeps the short existing-code workflow, with strict guards, Plan Approval on, advisory review, and deployment skipped. The earlier Todo intent is at its domain-design approval gate.

## Historical calculator runbook

1. In VS Code, choose **Tasks: Run Task → Kiro Crew: Start**. Open **Apps → AI-DLC Studio** on the dashboard that opens. In **Repos**, select **CrewLab**. Confirm that Studio reports AI-DLC installed.
2. Open **New intent**. Pick **CrewLab**, the **default** space, and the label `integer-add-contract`. Paste the text below into **Objective**. On **Preset**, select **calculator-pilot**, depth **Minimal**, and review cap **Advisory**. Keep the scope's other defaults. Check that the preview includes Reverse Engineering, Requirements Analysis, Code Generation and Build and Test, with Deployment Pipeline and Deployment Execution skipped. Continue with **Create the intent, paused**.
3. Open the new intent under **Intents**. Use **Create and bind only** for its conversation, then **Start the workflow**. The second action sends the first paid workflow turn. Answer actual AI-DLC questions in that conversation while it is waiting for input.
4. At **Plan Approval**, read the plan and the testing instructions. Check that the two files under `fixtures/calculator/` still match the tracked fixture in `demo/`. Approve only the reviewed plan from the waiting conversation. The developer then implements it and Code Generation calls its independent reviewer before Build and Test. Follow AI-DLC's own gates. Stop if a worker launch asks for approval, an unexpected tool grant is required to proceed, a human gate is skipped, or Crew/Studio cannot match a mandatory receipt. Preserve that run's evidence.
5. For each run, capture the AI-DLC role, `spawn_run` receipt and Crew run ID, Jev tier and requested model, KAS served model, usage source and credits, and the Crew completion matched to the AI-DLC audit. Check the native pipeline receipt, matching reviewer request and verdict, and the separate human Plan Approval. Unavailable served model or credits stay unknown.

## Objective to paste

> Fix `add` in `fixtures/calculator/calculator.py` so non-integer operands, including booleans, raise `TypeError`. Keep integer addition unchanged, including negative numbers and zero. Add focused `unittest` coverage in `fixtures/calculator/test_calculator.py` and run `python3 -m unittest discover -s fixtures/calculator -v`. Keep the change within this fixture. Use normal AI-DLC plan approval before coding and independent review of the finished implementation. No dependencies or deployment.

## Historical first extension trial

The remainder dates from November 16 and describes the original bounded extension trial, not the current pilot status.

Prepared: 2026-11-16. Status: **sections A/B are partially completed; live section C is NOT RUN**. Studio is installed/recorded enabled, Bun is local, payload checks and selected offline tests pass. Read [STEP_1_RESULTS](STEP_1_RESULTS.md) before resuming; do not reinstall or repeat passed checks without a changed input or concern.

**Kiro Crew is fixed and trusted.** This run checks a ready-made extension against our workflow; it does not reconsider or benchmark Crew. Read the [current extension research](research/CREW_EXTENSIONS_2026-11-16.md), [extension source inventory](research/CREW_EXTENSION_SOURCES_2026-11-16.json), and [system plan](../WORK_PLAN.md). This supersedes the earlier diagnostic-skill and BMAD-first experiments.

Reuse order: native Crew → existing Crew extension → portable/adapted component → implement only the remaining gap. The proposed first extension is **AI-DLC Studio 2.0.1**, commit `8b3881d4737399c3394d8d187f102a5c95d6e528`. It bundles **AI-DLC 2.11.3 plus four documented patches**; it is not upstream 2.11.4. The official store currently lists older Studio 1.0.1, so do not accidentally test that while reporting 2.0.1.

## The bounded outcome

**Resume point:** the user's actual VS Code task start, then extension backend/Bun health and section C. Component/capability records already exist. The fixture is prepared but its AI-DLC harness is not installed yet. Keep the source/payload pins; no alternative candidate has been installed.

Use the actual extension to produce a code-grounded technical plan and separate specialist review for a tiny fixture issue. Verify a real human approval checkpoint, then stop **awaiting the user's technical-plan approval**. Record precisely what remains to connect Crew's backend/model/effort choices, context and usage to the extension.

A separate detailed implementation plan and its second approval are **optional**, depending on task complexity; the later implementation, CI, independent code review, delivery and portability checks remain required. No mock plan, mere installation, or discovery response counts as a successful planning/review integration.

## Facts and unknowns

- Installed Crew 0.12.2 meets Studio 2.0.1's declared minimum 0.11.0. Existing Kiro/Codex delegation is trusted; do not repeat its old benchmark. Check only changed or extension-specific prerequisites.
- Studio is Apache-2.0; bundled AI-DLC is MIT-0. Its manifest records the upstream base, payload hashes and compatibility patches. Retain these notices and receipts.
- Studio requires Bun reachable by the gateway and AI-DLC sessions; its guide recommends 1.4.4 or newer. Bun was not on the research shell's PATH; configured paths were not exhaustively checked. Node/npm may be needed for a one-time UI build; inspect the pinned package/installer before choosing commands or assuming prebuilt files exist.
- It already has gateway startup/shutdown hooks, a Crew session bridge, approval evidence and transactional per-project installation. Reuse these; do not write an alternative app loader, approval UI or lifecycle engine.
- Crew already has backend capability cards, live model/effort data, optional model derivation, usage sources and spec-hook handling. Use those. The missing native ACP hook advertisement alone does not prove incompatibility or require changing Crew.
- Studio's model/effort pickers do not establish dynamic worker routing. Its AI-DLC usage module lacks a Kiro/Codex producer. Current extension phase/child attribution and cross-backend worker mapping remain unknown.
- Older upstream Docker installation checks explicitly excluded model calls; they do not prove this combined version works locally.

## A. Record the exact extension decision

Read AGENTS, README, WORK_PLAN, RESEARCH_ALIGNMENT and the extension research. Preserve unrelated changes; use ordinary Git here, no worktrees. Keep credentials, account identifiers, raw sessions and runtime data out of commits.

Create `docs/COMPONENT_DECISIONS.md`: selected app/source/pin, actual payload version/patches, licenses/notices, necessary dependencies/assets, verified installation method and changed paths. Note native Spec Builder plus a minimal portable specialist set as the fallback to consider if this trial fails, without installing it now.

Create a compact `docs/CAPABILITIES.md` referencing Crew's native cards/model/effort/usage surfaces. Add only relevant local account/version observations and unknowns; do not hand-copy its whole capability matrix. Distinguish role/persona, backend, model, effort and skill.

Inspect the pinned installer/manifest and supplied bridge before choosing commands. Do not invent flags, silently use `latest`, replace Studio's payload with a newer upstream release, or apply a second framework's global setup. Missing required source/license/assets is a mandatory blocker.

## B. Prepare the existing app and harmless fixture

Use ignored `.runtime/pilots/aidlc-studio-2.0.1/` for the pinned checkout and a small separate fixture project. This is not a worktree. Record a sanitized fixture/asset manifest so the experiment can be reproduced. Keep raw generated outputs ignored.

Running the execution prompt below authorizes the bounded app/dependency installation, per-app enablement/trust, fixture harness installation and planning/reviewer sessions described here. **The research turn does not perform them.** Prefer project-local dependency placement where supported; inspect the exact changes before invoking installation. No blanket third-party trust, unrelated upgrade, sandbox weakening, global agent replacement, or patching installed Crew/adapter code.

Use the installed Crew app contract and exact selected version. Preserve existing configuration and back up local changes. Verify the declared UI entry/build, backend health, bundled payload hashes and Bun reachability from the actual extension sessions. Use Studio's supplied transaction/receipt flow to install into the fixture; inspect the affected `.kiro` paths, settings and optional MCP dependencies. Do not silently enable unrelated integrations just because the payload lists them.

Keep normal startup behind **VS Code → Tasks: Run Task → Kiro Crew: Start**. Integrate only necessary repeatable environment/configuration preparation into its existing launcher. One-time installation/authentication is setup, not another normal start command. Do not start a second gateway or separate daemon. If the executor cannot operate the VS Code UI, identify that user action and wait for evidence; do not substitute a shell-launched gateway or claim the task was clicked.

## C. Exercise only planning, review and its user gate

1. Register the harmless fixture through Studio's supported flow. Use a tiny issue with actual source, acceptance criteria and one design decision, such as proposing validation for a small command-line parser. It is an input fixture, not permission to implement. The final product's intake remains an approved GitHub issue; no dummy remote issue is required here.
2. Select the smallest supported lifecycle scope that retains technical planning, independent specialist review and a human gate. Preview actual stages/artifacts. Do not force all 33 stages onto a tiny issue or let a Quick/Express path bypass owner approval, substantive plan review or the no-code-before-approval boundary. A second implementation plan and approval are optional; record how the selected scope would support them if justified, without requiring them for every task.
3. Verify the extension's actual hook owner, project-agent resolution and human-turn recording on the selected route. Use existing Crew spec-hook handling and Studio's compatibility patches. At a checkpoint, a harmless attempted premature transition must be refused and leave the fixture unchanged. Never fabricate approval, auto-send a human answer, flip handshake flags or bypass the guard. Stop if the required behavior fails.
4. Run its real code-grounded technical planning and obtain a different specialist worker/session's plan review, with scoped context and observed completion. Use one active worker at a time where the supported configuration allows it. If a smaller review configuration needs a patch, document it before the trial; do not quietly replace independent review with planner self-review. A rejected plan ends this run without automatic correction.
5. Record the chosen model/effort and why, what was actually applied/exposed, context/artifact handoffs, parent/child identities and native usage with source/units/freshness/coverage. Native Kiro children may be accepted for this first extension slice if their identity and review independence are evidenced; explicitly record that this does not establish Crew-wide Kiro/Codex dispatch or per-child accounting. Parent-only accounting is partial coverage, not full worker metering. A missing native parent usage record or unidentifiable reviewer is a mandatory blocker; missing price/quota or unavailable per-child fields remain named gaps for step 2.
6. Compare fixture code before/after. Only designated planning/state artifacts may change. Stop **awaiting technical-plan approval**; do not send that approval yourself, generate the detailed implementation plan or start construction. Confirm no host notice or automated continuation was mistaken for the user's approval.
7. Stop/restart using the same VS Code task. Confirm extension/library/artifact availability and the pending checkpoint without rerunning paid planning. This is an extension persistence check; it does not establish whole-system recovery or another-project portability.

This trial does not certify complete hostile-agent write isolation, full smart routing, optional second-plan handling or cross-project support. The production system still requires its relevant acceptance checks, including an actionable approved plan before coding. Record a native-review/dispatch/telemetry limitation explicitly rather than calling it solved because the app opened.

## D. Record results, commit the checked slice and stop

Write `docs/STEP_1_RESULTS.md`: baseline commit, pins/dependencies/licenses, exact changed paths, startup/app health, payload checks, fixture issue, actual plan/review identities, hook/approval evidence, settings/context/usage, persistence, failures/unrun checks and remaining adapter work. Keep a concise sanitized plan/review summary, not raw transcripts.

Decide **continue extension / integration blocked / trial incomplete** from evidence. Mark only this slice complete if all mandatory checks pass; not all of step 1 or the whole system. Commit checked changes locally on success and report the commit. Do not advance automatically or install a fallback in this run. Push only if requested for that implementation run.

## Mandatory success checks

- Exact Studio 2.0.1 pin, payload/patches/notices and supported installation established; UI/backend/payload and extension-session Bun checks pass.
- Real fixture planning and independent specialist review occur through the app/Crew integration.
- Hook ownership and genuine human checkpoint evidence are established; a premature transition is refused without code changes.
- Settings/context/identities and actual native parent usage are recorded; partial child attribution is disclosed as remaining work.
- Planning stops awaiting the user's technical-plan approval; no construction, merge or impersonated approval runs.
- Extension/pending-artifact availability survives normal VS Code task restart; no second startup command is required.

## Stop and rethink rule

**At the first mandatory failure or missing required evidence, stop dependent work.** No automatic retry, candidate/provider switch, suppression, permission weakening, upgrade or workaround in the same run. Independent inspection of the failing check and writing its result report are allowed.

Report expected/actual behavior and exit code, redacted evidence, changed state, anything running, and later checks not run. Preserve unrelated work. Label hypotheses and propose the simplest next experiment. A needed user action not performed is **NOT RUN / awaiting evidence**, not FAIL or PASS. Revise the plan with the user before a replacement trial.

## Copyable prompt for the next Codex session

```text
Work in /home/zsom/MultiAgenticSystem. Read docs/STEP_1_RESULTS.md and resume
only the remaining work in docs/NEXT_STEP.md: actual VS Code startup and
section C, then results/commit. Reuse the prepared Studio 2.0.1 installation,
local Bun and fixture; do not reinstall or rerun passed checks without cause.
Read AGENTS, README, WORK_PLAN, RESEARCH_ALIGNMENT and the extension research.

Crew is our fixed, trusted foundation. Reuse native features and the supplied
extension/bridge first, adapt existing components for real gaps, then implement
only what is missing. Do not benchmark or replace Crew or install several
lifecycle systems. Preserve owner approval before implementation; treat a second
planning stage/approval as optional. Preserve smart multi-tool worker
selection, context handling, credit-aware decisions and independent review.

Inspect the pinned manifest/installer first. This prompt authorizes bounded
app/dependency setup, per-app trust/enablement, fixture harness installation
and planning/reviewer sessions in the plan. Preserve payload versions/notices;
no blanket trust, unrelated upgrade, global agent replacement or Crew patches.
Use ordinary Git here, no worktrees. All normal startup/restart uses the
existing VS Code task Kiro Crew: Start. If UI/auth action is needed, identify
it and wait for evidence; do not launch a substitute gateway.

Use a harmless fixture, actual planning and a separate review. Verify the
extension's hook/human-gate behavior, native usage, settings and context.
Stop awaiting technical-plan approval; do not approve for me, implement,
advance stages or pretend partial attribution proves complete metering.

At the first mandatory failure, stop dependent work, write expected/actual
behavior and changed state in docs/STEP_1_RESULTS.md, propose the next
experiment and end the run. Do not auto-retry or switch candidates. If all
checks pass, commit the bounded result locally, report remaining gaps and
stop. Do not declare the whole step/system complete or push unless requested.
```
