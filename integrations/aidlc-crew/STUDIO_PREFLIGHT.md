# Studio 2.0.1 reviewer preflight

**Historical record.** Current patch and setup instructions are in [README](README.md). Later results and configuration supersede dated statements below.

## Offline fix for the two Phase II prerequisites

`studio-reviewer-guard.patch` (now included in `studio-2.0.1.patch`) applies to Studio 2.0.1 at
`8b3881d4737399c3394d8d187f102a5c95d6e528`. It contains the Studio backend,
payload and manifest changes, plus a regression test using the existing Bun,
project, audit and Crew permission-hook fixtures.

- The reconciler projects the single open `domain-design` reviewer request and
  the ACP ID of its bound dashboard session into the Studio manifest's
  `agentReadOnlyDirs` scope. The Crew run record supplies the child session,
  logical parent, agent, backend and working directory.
- The hook verifies the Crew identity, Studio binding and original AI-DLC audit
  request before using `noteHelperSession()` and verifying
  `enterHookWorkflow()`. The write guard accepts only the original
  `reviewFile`. Sibling targets, compound writes, deletion, shell and linked
  files are rejected on this pilot path. Native KAS `subagent` uses its
  existing hook branch.
- The preflight runs the existing Crew permission matcher and veto logic with
  real Bun hook code and a fixture in place of the OS process launcher. It
  exercises allowed reads and exact-file writes, multi-intent binding,
  wrong parent, missing and closed scope, write aliases, and a crashing hook.
  The Crew read-only directory tests cover the tool gate and Linux sandbox
  plan for the protected directory declaration.

The patch applied to a clean Studio source export. The targeted Studio run
passed 4 tests and the unmodified Crew read-only directory suite passed all
56 tests. The broader Studio reconciler and Crew KAS turn-loop runs timed out
in this environment and are outside those counts.

The live setup still needs the owner-managed Crew PreToolUse hooks. For that
later setup, bundle the guard from the pinned, patched Studio tree with Bun
(`bun build payload/aidlc-kiro/.kiro/hooks/aidlc-crew-reviewer-scope.ts
--target=bun --outfile <studio-data>/crew-reviewer/guard.js`). Point the
saved hooks at the protected bundle, with `fs_read` running `read`,
`fs_write` running `write` and `execute_bash` running `shell`. The saved
hooks fail closed on a process error. The consented project hooks put those
KAS tools on the permission path. Verify both the manifest's directory seal
and the installed hook entries before enabling this pilot. The guard relies on
the Crew sandbox and a trusted installed manifest.

The patch covers pre-tool identity and write scope. Dispatch reservation,
run-to-request admission and completion evidence in plan section II.3 remain
pending. The saved hooks, active Studio payload and Crew runtime were left as
installed. There was no live worker, Jev call or approval test.

## Completion lookup progress (superseded)

An earlier step added `HostBridge.reviewer_completion()` keyed by run id. The wiring below keys it by the review file the brief names, and the reconciler now calls it.

## Phase II offline wiring (II.2–II.5, simplified)

Same patch file, now 18 files. It applies to a clean Studio 2.0.1 export; the new and touched Studio tests pass there.

How the pieces connect, using existing mechanisms only:

- **Start.** The coordinator's managed `@kirocrew-core/spawn_run` call goes through the conductor's existing `deliver-stage-rules` and `plan-approval-guard` targets (via `kiroDispatch()`), plus one new adapter target, `crew-reviewer`. Under the existing audit lock it checks the call (reviewer name, fields limited to agent/task/cwd/max_turns/label, brief at most 5000 characters and naming the request's `reviewFile`, `cwd` equal to the project's real path) against the one open `domain-design` request of the participating session. It then writes the existing hook-owned `SUBAGENT_DISPATCHED` row with `Request Id` and `Dispatch: crew`, and sets the existing in-flight mark. A parallel call, a call after a lost receipt, or a call after a native reviewer row finds the request taken and gets exit 2. The native `subagent` path is refused the same way (`deliver-stage-rules`, exit 2) once the request has a Crew row.
- **Request–run link.** The PostToolUse hook reads the run id from Crew's admission receipt (`Spawned`/`Queued 1 subagent(s)` and one `<id> (<reviewer>)` line) and appends one more `SUBAGENT_DISPATCHED` row with `Agent ID`, once. Without a readable receipt nothing is bound and the review stays open. Studio accepts only a host completion of that run id; the hook adopts only a handoff for that run id and checks it against Crew's own `state.json` (id, agent, parent session, cwd, task).
- **Completion.** The reconciler calls `HostBridge.reviewer_completion()` on the bound slot's `subagent` rows (kind `single`, outcome `ok`, the bound run id, agent name, task naming the review file) and writes one handoff file, once, in the sealed `crew-reviewer/` data directory: request, run, parent, review file and the digest of the file as left. The `crew-reviewer` target, on the coordinator's next shell call that records a verdict, writes the existing hook-owned `SUBAGENT_COMPLETED` row (`Agent ID`, `Request Id`, `Review File Digest`) through `aidlc-log-subagent.ts`. No waiting, no polling.
- **Verdict.** `aidlc-log.ts review --verdict` calls `crewVerdictEvidence()` only for a request that has Crew rows. It refuses unless there is the reservation row, the run-binding row and one successful completion row of that run. It records `Reviewer Run Id` on `REVIEW_COMPLETED`. A review file changed after the host saw it is marked `Review Edited After Reviewer` by the existing digest comparison. Requests with no Crew rows take the unchanged native path.
- **Not built, on purpose.** No reservation files, no new audit event types, no status machine, no completion storage in the scope file, no recovery. A refused or lost Crew call leaves the request reserved and the review open for a person.

Tests (`tests/test_payload_crew_reviewer_flow.py`, real Bun, real `log review`): refused calls write nothing; four parallel calls give exactly one exit 0; a repeat is refused; the verdict is refused before the host handoff; a failed run, another agent, another file, two runs, a missing or foreign Crew record give no completion row; a duplicate adoption gives one row; the verdict names the run; an edited review file is flagged; the native `subagent` path still closes a review and then blocks a Crew run; the conductor profile carries the managed tool and hooks with no PostToolUse entry.

Whole Studio suite (excluding `test_golden.py`): the same 45 tests fail on the unmodified 2.0.1 export and on the patched tree (`test_traceability_fallback.py`, `test_payload_*` summary/learnings/other-answer/host-notice). `test_golden.py` also fails for the unmodified tree's payload digest and a darwin-recorded platform, so it was left alone.

Open, not provable offline: that Kiro CLI accepts a `tools` entry for an MCP server that is not mounted (the native path); the real hook payload shapes of a managed MCP call on KAS (`tool_name`, `session_id`); that the host row's `task` carries the full brief; and that `payload-patches/` needs a recut when the payload is refreshed from upstream.

## Install record (2026-11-23, active environment)

- **Backup:** `/home/zsom/MultiAgenticSystem/.runtime/pilots/phase2-install-backup-20261123-030255` (app dir with its data, CrewLab with `.git`, Crew `config*.json`, `~/.kiro/agents`, absence of the MCP record; `SHA256SUMS`; `restore.sh`). Restore: stop the gateway, run `restore.sh`, start with **Kiro Crew: Start**.
- **Studio app:** `studio-reviewer-guard.patch` (sha256 `7022ae0e…` before the last fix, regenerated since) applied with `patch -p1` to `.runtime/kirocrew/apps/aidlc-studio`; the installed tree equals the pilot source. `git apply` is not usable there: the directory sits inside this repo and git silently skips the paths.
- **CrewLab payload:** two Studio `upgrade` transactions (`tx_880b6baa7d73ef9e`, `tx_d7047dc9f2705a95`), plan digests shown by preview, no conflicts, receipt `current`.
- **Crew config:** `agent.subagent_cwd_allowed_roots` = the four defaults plus the CrewLab path (`kirocrew config set`).
- **MCP:** Crew's own template record, `template-mcp-additions/additions.json`: server `kirocrew-core` on template `aidlc` (same launch line as the conductor's). The coordinator profile's `tools` names `@kirocrew-core/spawn_run`.
- **Finding:** Crew's merge adds the whole `@kirocrew-core` server to the projected `tools` (81 tools), not just `spawn_run`. The MCP page's switch-offs are global and would hit every agent, so the narrowing is done by the conductor's own hook: a `@kirocrew-core/*` PreToolUse matcher on `crew-reviewer`, which refuses every tool but `spawn_run` (exit 2). Every call still reaches Crew's approval gate.
- **Not installed:** the owner-managed saved Crew PreToolUse hooks with the protected guard bundle (hardening of the child guard); the Phase I Crew routing patch. The child guard runs through the reviewer's own project hooks (owner consent for CrewLab is on).

## Phase I + II together (2026-11-23)

- **Phase I runtime hunk was already installed** in `.runtime/kirocrew-venv` (Crew 0.13.0): `model_choice.py` sha256 `dc638775…` equals pristine 0.13.0 (`c48423c0…`) plus `/tmp/jev-runtime-only.patch`, which applies cleanly to the release tarball. Targeted upstream tests: 22 passed. A live Phase I run is in the Decisions log: `jev-routing-probe` (named, unpinned) → tier `simple` → `claude-haiku-5.5`, KAS reported the same model. Nothing was reinstalled.
- **Restore:** `/home/zsom/MultiAgenticSystem/.runtime/pilots/phase1-state-backup-20261123-031855/restore-phase1.sh` (original file, hash-checked, refuses while the gateway runs). Phase II: `pilots/phase2-install-backup-*/restore.sh`.
- **Tier pin:** `decisions.model_route.simple = claude-haiku-5.5` (`kirocrew config set`; only that key changed; hot-applied, nothing is held for review). `medium` and `complex` stay empty. Checked with Crew's own `effective_tier_models`/`resolve_model` on the live config: simple → `claude-haiku-5.5` (in the KAS catalog); medium, complex → unpinned. Derivation stays on but the KAS catalog has no prices (`derive: unpriced`), so nothing is derived for the empty tiers. If Jev picks `medium` or `complex`, nothing is switched: the reviewer runs on the model its session would have had (baseline), the route row records an empty `model_chosen`, and there is no error. A sub-agent start is not escalated.
- **Owner guard hooks.** Spec hooks fail open: Crew treats a crashed, killed or timed-out spec hook as a warning and runs the tool (`ScriptHookResult.pre_tool_blocks`: spec hooks block on exit 2 only; Hooks-page hooks block on any nonzero exit). The child guard in the reviewer's own spec hooks therefore does not fence the reviewer if `bun` or the guard crashes. The reviewer's projected profile keeps `fs_write` and drops `toolsSettings`, so that guard is the only write fence. The saved hooks from the preflight would close this (fail closed) but are global: three Hooks-page hooks on `fs_read`/`fs_write`/`execute_bash` spawn `bun` for every tool call of every Crew session and would block them all if the bundle went missing. They are not installed. Recommended before the paid run, on the owner's decision.
- **Chain check, offline:** the coordinator's projection (`tools` has `@kirocrew-core/spawn_run`; one `kirocrew-core` server), the gateway-side hook matching for a KAS MCP call (trusted server and tool identity: `spawn_run` fires the stage-rules, plan-approval and `crew-reviewer` checks; any other core tool fires the block; a title-only call would fire nothing), `cwd` validation against the live roots (CrewLab accepted; its parent and an outside symlink refused), the reviewer's projection (no `model`, so it is routable; guard hooks present), and the installed app's own tests (274 passed, 1 skipped).

## "No recorded write" in CrewLab (2026-11-23)

- **Symptom:** `aidlc-log review` refuses with "output documents … have no recorded write" (`SUMMARY_ARTIFACT_UNAUTHORIZED`), and `runtime-graph.json` is missing. In the Todo intent two documents were written by the agent but the audit has no `ARTIFACT_*` row, and `hooks-health` has no `write-audit-log.last` or `run-sensors.last`.
- **Cause:** Crew 0.13.0 fires a call's PostToolUse spec hooks with `tool_name` and `tool_response` only. `tool_input` is missing (`chat_turn/tool_results.py` passes none, and the turn keeps no input per call). AI-DLC's `audit-and-sensors` adapter finds no path and returns without running the audit hook, and `rebuild-stage-graph` finds no command, so no write is recorded and the runtime graph is never compiled. The hooks themselves fire (Crew names the call by the id its permission request stated; checked against the live projection); PreToolUse hooks were never affected because they get the input.
- **Fix:** `crew-posttooluse-input.patch` (runtime: `turn_entry.py`, `turn_locals.py`, `tool_rows.py`, `tool_approval.py`, `tool_results.py`; test: three cases in `test_dashboard_chat_tool_calls.py`). The call's stated arguments are remembered per `tool_call_id` and passed to the PostToolUse fire. Applies to pristine 0.13.0 plus the Phase I hunk. 3247 targeted Crew tests pass; the new cases fail without the patch. Installed in `.runtime/kirocrew-venv`; backup and restore: `/home/zsom/MultiAgenticSystem/.runtime/pilots/crew-posttool-input-backup-20261123-034646/restore.sh`. Gateway restarted once, no turn was running.
- **Proof on a copy of CrewLab (the Todo intent itself was not touched):** the exact PostToolUse payload built by the patched Crew path (`tool_input.path`) fed to the live adapter wrote `ARTIFACT_UPDATED` with a `Summary Authorization Id`, `write-audit-log.last` and `run-sensors.last` appeared, and after both documents were saved again `aidlc-log review --stage intent-capture` recorded `REVIEW_REQUESTED`. Without `tool_input` the same call recorded nothing.
- **Still to do in the live Todo intent:** its two documents need their one harmless re-save (the engine's own remedy). The next coordinator turn does that, and the write is now recorded.

## Original preflight evidence

The original preflight identified two failures at the offline child identity and write scope check. The test extends Studio's existing `test_payload_engine_questions.repo` fixture with a second intent and drives the real Kiro adapter and payload hooks. No file write, reviewer verdict, or approval is executed by the probe.

- Expected: the Crew worker's first permission request resolves the parent-bound intent even if another intent is current. Actual: the Crew-shaped child payload resolves the current intent under the child's ACP session. The host hook provides `subagent_id` and the parent's logical `dashboard:<slot>` key, but both ACP ID fields available to the existing helper-link logic identify the child. The adapter does not resolve the logical key through Studio's slot binding.
- Control: adding an explicit helper mapping through the existing `noteHelperSession()` selects the correct parent ACP session and intent. The real `reviewer-scope`, `review-freeze` and `plan-approval-guard` adapter calls still return 0 for the sibling artifact in this fixture. The fixture seeds a domain-design REVIEW_REQUESTED audit row with the existing Studio audit fixture builder. The real AI-DLC request reader finds it in the bound intent and finds no request in the other intent. The probe does not open a live review. Source inspection confirms that `reviewer-scope` looks for a per-unit dispatch rather than the stage review request's exact output file.
- The actual Crew KAS project projection preserves the reviewer's tools and consented hooks, and drops `toolsSettings` and `allowedTools`. The original profile's `fs_write` setting is already broad (`aidlc/spaces/**`). The approved flow has no proven way to transfer both the Studio binding and the exact stage review file to a blocking child hook before the first write. Studio's completion scan is later and cannot enforce that write boundary.

The original reproduction used a standalone `test_payload_crew_reviewer_preflight.py` beside `test_payload_engine_questions.py` in the offline Studio checkout at `8b3881d4737399c3394d8d187f102a5c95d6e528`. The consolidated patch contains the maintained regression in `tests/test_payload_crew_reviewer_preflight.py`. With the local Bun on PATH and the Crew 0.13.0 Python test environment, run `python -m pytest -q -s tests/test_payload_crew_reviewer_preflight.py`. Both tests passed as reproductions (exit 0). The original expectation that the child inherited the parent's intent failed (exit 1). In a combined run, one unchanged engine questions test also failed because the adapter returned its expected exit 2 without the expected diagnostic text. The other two tests in that file passed.

Production payload, Crew runtime and configuration were left untouched. Dispatch, completion binding and approval tests for the new route remain pending.
