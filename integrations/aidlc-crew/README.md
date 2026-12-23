# AI-DLC Studio delegation

**Worker selection is opt-in.** The [installation and acceptance guide](WORKER_BACKEND.md) covers the Kiro/Codex switch, per-backend Jev tiers, native Codex effort and Studio binding. The feature branch includes source patches and offline checks. Authenticated use still needs local acceptance. The [earlier isolation findings](WORKER_BACKEND_P0.md) remain relevant for Trust mode.

The active launcher uses `.runtime/kirocrew-venv`, Kiro Crew **0.13.0**, Python 3.12 and Kiro CLI **2.37.0** in KAS V3 CLI relay mode. `kirocrew-venv-current` points to 0.14.3 and is not the launcher environment. Studio is **2.0.1** at `8b3881d4737399c3394d8d187f102a5c95d6e528`. Its payload is AI-DLC **2.11.3** at `a8721be3631e6a254cf524ea57e5932aa56b4149`, with Studio's four upstream patches. Bun is **1.4.4**. Keep the upstream license notices.

## Rebuild from pinned sources

Set `MAS_REPO` to this repository, `CREW_SOURCE` and `STUDIO_SOURCE` to separate clean source directories outside it. Check and apply patches from the respective source directory:

```bash
cd "$CREW_SOURCE"
git apply --check "$MAS_REPO/integrations/aidlc-crew/crew.patch"
git apply "$MAS_REPO/integrations/aidlc-crew/crew.patch"
git apply --check "$MAS_REPO/integrations/aidlc-crew/crew-posttooluse-input.patch"
git apply "$MAS_REPO/integrations/aidlc-crew/crew-posttooluse-input.patch"
for patch in crew-worker-routing-0.13.0.patch crew-worker-ui-0.13.0.patch; do
  git apply --check "$MAS_REPO/integrations/aidlc-crew/$patch" && git apply "$MAS_REPO/integrations/aidlc-crew/$patch" || exit 1
done
(cd website && npm ci && npm run build) || exit 1
mkdir -p src/kiro_crew/static/dist
cp -a website/dist/. src/kiro_crew/static/dist/
cd "$STUDIO_SOURCE"
git apply --check "$MAS_REPO/integrations/aidlc-crew/studio-2.0.1.patch"
git apply "$MAS_REPO/integrations/aidlc-crew/studio-2.0.1.patch"
git apply --check "$MAS_REPO/integrations/aidlc-crew/studio-worker-binding-2.0.1.patch"
git apply "$MAS_REPO/integrations/aidlc-crew/studio-worker-binding-2.0.1.patch"
```

Do not refresh Studio's payload from AI-DLC after applying our patch: the refresh overwrites it. Recut Studio's `scripts/payload-patches/` against the pinned AI-DLC runtime before any future refresh, then regenerate the manifest and verify the resulting diff.

1. Obtain the official Crew `v0.13.0` source and Studio at the pinned commit. Verify the source IDs and the official Crew release artifacts. Install Crew 0.13.0 in the designated `.runtime/kirocrew-venv` using the official installer and its signature checks, with `KIROCREW_HOME` set to this repository's `.runtime/kirocrew`. See [the recorded install](../../docs/UPGRADE_0.13.0.md). Preserve any existing data home and back it up before replacing a live environment.
2. In the clean Crew source, apply the four Crew patches in the order above. Build and stage the dashboard before packaging. Install the patched source into the designated venv with `.runtime/kirocrew-venv/bin/python -m pip install --no-deps <crew-source>`. Verify the installed files match the patched source. This source-install route was checked in a temporary venv with existing runtime dependencies, not on a fresh machine.
3. In the clean Studio checkout, apply both Studio patches in the order above. They include the corresponding payload manifest and targeted tests. Do not regenerate the manifest unless payload content changes. Install the patched local app using `kirocrew app install <studio-source>` and enable only this app. If an app already exists, use Studio's documented update flow and inspect the preview.
4. Start from VS Code **Kiro Crew: Start**. Studio → Settings → About must show Bun available to conversations. Register the target repository in Studio, run its preflight and use its receipt-backed **Install AI-DLC** flow. For an existing installation use the previewed upgrade and preserve project files, intents, audit and session bindings. Check the transaction receipt and the 376-entry payload manifest, accounting for managed JSON merge targets.
5. Use Crew's owner-facing agent MCP controls to add its managed `kirocrew-core` server to the `aidlc` template. The conductor's patched profile exposes `@kirocrew-core/spawn_run`; its existing hook refuses other tools from that server. Add the target's canonical directory to `agent.subagent_cwd_allowed_roots` while retaining the existing roots. Keep Crew's normal permissions and project hook consent.
6. With the gateway stopped, set `hooks.auto_approve_subagent_spawn=true` and add only `@kirocrew-core/spawn_run` to `hooks.auto_approve_tool_identities`. These hooks fields are consumed by the Crew 0.13.0 loader even though its single-key CLI setter does not expose them. Keep `hooks.auto_approve_subagent_tools` off. Crew's native worker-start flag is gateway-wide. The separate tool grant still goes through the conductor's PreToolUse. Give project hook consent for the reviewed fixture through Crew's normal project hook setting.
7. Configure `agent.acp_backend=kas`, `agent.kas_bundle=false`, `decisions.model_route_derive=true` and owner-approved Jev consent for `tool_args`. Use `kirocrew config set` for `decisions.model_route.simple=claude-haiku-5.5`, `.medium=claude-sonnet-5.5` and `.complex=claude-opus-5.5`, after checking that the signed-in KAS account offers them. Pins override derivation. The KAS model-list routing gap can still report `unpriced`.

Without worker settings, named unpinned agents still enter native routing. With worker settings, explicit spawn pins stay outside automatic selection and conflicting global worker role pins cause a visible refusal. This affects other eligible named agents too. The reviewer's spec hook blocks exit 2, but Crew can continue after a crashed or timed-out spec hook, so this is not a proven fail-closed write boundary.

## Offline verification

Run in isolated source trees and a test venv, with Bun 1.4.4 on `PATH`. The Crew source `pyproject.toml` pins its test tools, including pytest 9.0.3 and pytest-asyncio 0.21.2. Install the pinned test dependencies in the test venv, with the Crew runtime dependencies available there. From each patched source directory run:

```bash
# Crew source
python -m pytest -q -o addopts='' test/test_decisions_model_route_derived.py test/test_dashboard_chat_tool_calls.py
# Studio source
python -m pytest -q tests/test_payload_crew_reviewer_flow.py tests/test_payload_crew_reviewer_preflight.py tests/test_sessions.py tests/test_manifest.py tests/test_installer.py
# This repository
python3 -m unittest -v tests/test_startup.py
```

Compare the installed Crew runtime files and built dashboard with the patched source and check Studio's payload against its manifest. Two target-project paths are merge targets and may legitimately differ from the bundle. Test in a temporary data home and project so that existing workflow state is not changed.

## Rollback

Stop the gateway and preserve the current data home, Studio app data, target repository, intents, receipts and conversations. Restore the exact previous Crew venv and app files from verified backups, or build a clean pinned installation separately. Restore the project harness through Studio's receipt-backed rollback/preview, preserving unrelated files and workflow data. Restore the previous model, MCP and allowed-root settings as appropriate. Start again through the VS Code task and check readiness, Studio health and the existing binding before continuing. Never apply an old whole-tree backup blindly over newer runtime data.

## Evidence and limits

On 2026-12-11 the consolidated Studio patch applied to a clean export of the pinned commit. Its 18 changed files matched the installed Studio files byte for byte. The patched app manifest matched all 376 bundled entries. Crew's two patches applied cleanly to the official 0.13.0 source and the patched runtime files matched the active installation. The isolated Studio regression suites recorded 275 passed and 1 skipped. The Crew routing and PostToolUse suites passed 97 tests using Crew's pinned pytest dependencies, with 46 warnings including AsyncMock warnings. The first run with a newer pytest-asyncio failed in the upstream fixture setup. Five launcher tests passed. The patched Crew source was installed into a temporary venv and all six patched files matched the active environment. The Studio app installed into an isolated data home. Enabling was refused by the expected third-party app policy until owner trust is granted. The earlier live Todo reviewer reached an approval gate, with one erroneous HUMAN_TURN and an unverified actually served model. See [the pilot record](LIVE_REVIEWER_FIXES.md). Clean installation, app registration, saved MCP consent and restart on a fresh data home are not yet verified end to end.

### Offline prerequisites for shared delegation

The same Crew hook patch now carries dashboard prompt origin into the Studio hook and forwards child tool arguments on PostToolUse. Studio records a machine or unknown dashboard prompt as `HOST_TURN`. Genuine dashboard gate replies go through the admitted prompt hook. Transcript-only KAS steers carry no trusted origin, so send gate replies when the conversation is waiting for input. Standalone Kiro keeps its existing steer handling. Install the two updated Crew and Studio sides together at the recorded versions.

On a fresh patch application, 297 targeted Crew tests passed, including the native start queue and the child PostToolUse regression. The latter reproduced the missing input before the fix. Studio passed 180 tests covering prompt origin, human replies, reviewer dispatch/completion, session binding and the payload manifest, with one upstream skip. Crew emitted fixture AsyncMock and deprecation warnings. Fresh pinned source exports accepted the patches and matched the tested changed files byte for byte. That result describes the first offline prerequisite run. See the [calculator trial](../../docs/NEXT_STEP.md) for the current runbook.


### Shared dispatch deployed, 2026-12-11

The existing Studio hook now accepts the active directive's regular pipeline, lead and collaborator requests. It uses the same audit reservation, Crew receipt and sealed host completion as reviews. A regular reservation carries the ACP conversation, stage, optional Unit and a SHA-256 of the brief. The host checks its own successful subagent transcript row and Crew run state before publishing the handoff. The conductor continues with native AI-DLC link, verdict and stage commands. The architecture and product review profiles use the existing request and review-file boundary. The deployed Crew patch also tags automatic prompt origin and keeps the original file input for the worker's PostToolUse audit.

Crew's KAS projection retains the specialist persona, visible tools and owner-consented project hooks. It drops project resource preload and allowed-tool grants. Managed briefs therefore name the applicable rule and knowledge files for the worker to read. The existing Testing Contract guard still checks the approved Code Generation handoff. A long build brief can reference the original approved plan and test instructions through the existing `brief` command, which validates the digest before returning the full handoff. The amount of context a real worker reads remains part of live verification.

- **Crew:** 394 offline checks passed on the pinned patch application, including native spawn approval, named-model routing, dashboard origin and worker tool receipts. The suite emitted existing fixture warnings.
- **Studio:** 300 checks passed and one was skipped on the clean pinned build. The pipeline test covers selected role, refusal before a scoped completion, wrong/duplicate receipts, native link recording and admission of the next owed specialist. The reviewer and genuine-human gate regressions passed. The full Studio payload manifest has 376 entries. The five VS Code launcher tests also passed.
- **Active installation:** Verified the 10 Crew runtime files and 30 Studio patch files against the checked builds. CrewLab was updated through Studio's receipt transaction. The calculator fixture lives under `fixtures/calculator/` in CrewLab. The wizard plan and a separate offline intent creation both resolved the expected stages. The fixture's project-owned scope keeps strict guards, Plan Approval on, advisory review and deployment skipped.
- **Preflight:** Crew doctor reported the KAS V3 CLI relay ready. Kiro CLI's model-list request returned all three configured Haiku 5.5, Sonnet 5.5 and Opus 5.5 IDs with catalog multipliers 0.06, 1.3 and 2.0. The live Crew configuration admitted only the verified managed spawn identity in the exact tool-grant probe. The developer, architecture reviewer and product lead resolved to the fixture's profiles and hooks, with no worker model pin.

The [Studio steps and objective](../../docs/NEXT_STEP.md) document the completed CrewLab pilot. Worker credit attribution, asynchronous completion and independent review were observed there; actual model delivery still lacks independent confirmation. The installer preserved the previous active app and config files in the local Crew backups. The CrewLab payload refresh has its own Studio receipt.

To re-create the disposable fixture, copy `demo/calculator.py` and `demo/test_calculator.py` into `fixtures/calculator/` under CrewLab. The project's `.kiro/scopes/aidlc-calculator-pilot.md` preset uses `depth: Minimal`, `existing_code: true`, `skeleton: off`, `review_cap: advisory`, `guard_policy: strict`, `plan_approval: on`, `collaborators: off`, `summary_confirmation: off`, `learnings: off` and `sensors: on`. Its grid column follows `bugfix` with Deployment Pipeline and Deployment Execution skipped. Re-create the fixture when needed after a harness update.


### Calculator worker pilot, 2026-12-11

The redo of reverse engineering dispatched `aidlc-developer-agent` using Crew `spawn_run`. The real receipt and Studio audit bind run `41b13a2342039d00` to request `work:caf7349d4f16a6a829b118caea5083d2`. Jev logged `complex` at 0.96 and chose `claude-opus-5.5`. Crew recorded the same requested and resolved model. Its KAS usage record attributes 9.327859170812603 credits to that worker. The served model is not independently established by those fields. A host turn and one successful structured completion reached the conductor.

The worker reported it could not write the required CodeKB staging output. The Crew gateway logged eight PreToolUse refusals. The existing worker guard now permits the nine expected reverse-engineering files in the exact current intent's `codekb-stage-<repo>` directory for the developer agent. It still rejects other hidden paths, audit, state, other repos and symlink targets. The clean pinned patch and 44 focused Studio tests passed, including a new path and identity regression. Studio's receipt-backed refresh installed the fix in CrewLab without changing the existing intent files.

The dashboard was in Trust mode. Crew's security events show `parent_policy_auto` approved several worker calls, including a shell copy into the staging directory before the worker's file tool refusals. Consequently this run did not independently verify restricted worker approvals. The worker returned its candidate outside the target staging folder and the conductor completed the staging copy and AI-DLC validation before recording the redo link. The overrestrictive staging guard was subsequently patched; the existing worker was not rerun to prove that patch live. Treat unexpected permission prompts as real prompts; a normal-mode test remains open.

The intent subsequently reached `WORKFLOW_COMPLETED`: the audit records human approval for reverse engineering, requirements, code generation and build-and-test, as well as a person-origin plan approval before implementation. Requirements and build-and-test used inline personas; the developer, product lead reviewer and architecture reviewer used Crew dispatch. Seven `SUBAGENT_COMPLETED` records show successful Crew completions: reverse-engineering developer `41b13a2342039d00`, requirements reviewer `ee4db7732c6239b9`, implementation developer `ee832514099aefba`, and code reviewers `d6f44c0d4255d919`, `15804ba3b87dc0bb`, `477af569a16a50a4` and `a7a69a2232a005ac`. Reviewer request IDs, run IDs, review-file digests and READY verdicts are recorded in the intent audit. Completion notifications are recorded as `HOST_TURN`; human gate decisions remain `HUMAN_TURN`.

The Jev and Crew records identify six complex/Opus workers and one medium/Sonnet implementation worker. The matching seven KAS usage entries total **25.14823492145937 credits for workers only**; they do not include the conductor or other session charges. Crew's requested/resolved model and usage labels agree, but do not independently prove the model actually served. No simple/Haiku worker was observed. The configured tier-to-model mappings are explicit pins, not proof that native price-derived routing works.

The reviewed calculator implements exact `int` operand checks, rejects `bool` and other types with `TypeError`, and preserves integer addition. Local reruns passed seven calculator and eight simulator tests. The live review accepted minor coverage findings; there is no separate list-input case and not every rejected type is checked in both positions. Four code-review workers and repeated plan/gate activity show that the small pilot incurred significant overhead. The first run encountered staging guard refusals, and code-generation dispatch initially hit the testing-contract guard; the successful reference-based brief preserved that contract. These observations do not establish that all guards were never bypassed or that all specialist types work automatically. Raw sessions, project artifacts, credentials and usage records stay local, outside Git.
