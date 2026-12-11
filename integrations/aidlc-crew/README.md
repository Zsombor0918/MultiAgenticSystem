# AI-DLC Studio reviewer integration

The active launcher uses `.runtime/kirocrew-venv`, Kiro Crew **0.13.0**, Python 3.12 and Kiro CLI **2.37.0** in KAS V3 CLI relay mode. `kirocrew-venv-current` points to 0.14.3 and is not the launcher environment. Studio is **2.0.1** at `8b3881d4737399c3394d8d187f102a5c95d6e528`. Its payload is AI-DLC **2.11.3** at `a8721be3631e6a254cf524ea57e5932aa56b4149`, with Studio's four upstream patches. Bun is **1.4.4**. Keep the upstream license notices.

## Rebuild from pinned sources

Set `MAS_REPO` to this repository, `CREW_SOURCE` and `STUDIO_SOURCE` to separate clean source directories outside it. Check and apply patches from the respective source directory:

```bash
cd "$CREW_SOURCE"
git apply --check "$MAS_REPO/integrations/aidlc-crew/crew.patch"
git apply "$MAS_REPO/integrations/aidlc-crew/crew.patch"
git apply --check "$MAS_REPO/integrations/aidlc-crew/crew-posttooluse-input.patch"
git apply "$MAS_REPO/integrations/aidlc-crew/crew-posttooluse-input.patch"
cd "$STUDIO_SOURCE"
git apply --check "$MAS_REPO/integrations/aidlc-crew/studio-2.0.1.patch"
git apply "$MAS_REPO/integrations/aidlc-crew/studio-2.0.1.patch"
```

Do not refresh Studio's payload from AI-DLC after applying our patch: the refresh overwrites it. Recut Studio's `scripts/payload-patches/` against the pinned AI-DLC runtime before any future refresh, then regenerate the manifest and verify the resulting diff.

1. Obtain the official Crew `v0.13.0` source and Studio at the pinned commit. Verify the source IDs and the official Crew release artifacts. Install Crew 0.13.0 in the designated `.runtime/kirocrew-venv` using the official installer and its signature checks, with `KIROCREW_HOME` set to this repository's `.runtime/kirocrew`. See [the recorded install](../../docs/UPGRADE_0.13.0.md). Preserve any existing data home and back it up before replacing a live environment.
2. In the clean Crew source, apply `crew.patch` followed by `crew-posttooluse-input.patch`, checking each before applying. Both include source and test changes. Install the patched source into the designated venv with `.runtime/kirocrew-venv/bin/python -m pip install --no-deps <crew-source>`. Verify the installed files match the patched source. This source-install route was checked in a temporary venv with existing runtime dependencies, not on a fresh machine.
3. In the clean Studio checkout, run `git apply --check <repo>/integrations/aidlc-crew/studio-2.0.1.patch`, then `git apply` it. The diff contains the updated payload manifest and targeted tests. Do not regenerate the manifest unless payload content changes. Install the patched local app using `kirocrew app install <studio-source>` and enable only this app. If an app already exists, use Studio's documented update flow and inspect the preview.
4. Start from VS Code **Kiro Crew: Start**. Studio → Settings → About must show Bun available to conversations. Register the target repository in Studio, run its preflight and use its receipt-backed **Install AI-DLC** flow. For an existing installation use the previewed upgrade and preserve project files, intents, audit and session bindings. Check the transaction receipt and the 376-entry payload manifest, accounting for managed JSON merge targets.
5. Use Crew's owner-facing agent MCP controls to add its managed `kirocrew-core` server to the `aidlc` template. The conductor's patched profile exposes `@kirocrew-core/spawn_run`; its existing hook refuses other tools from that server. Add the target's canonical directory to `agent.subagent_cwd_allowed_roots` while retaining the existing roots. Keep Crew's normal permissions and project hook consent.
6. Configure `agent.acp_backend=kas`, `agent.kas_bundle=false`, `decisions.model_route_derive=true` and owner-approved Jev consent for `tool_args`. Use `kirocrew config set` for `decisions.model_route.simple=claude-haiku-5.5`, `.medium=claude-sonnet-5.5` and `.complex=claude-opus-5.5`, after checking that the signed-in KAS account offers them. Pins override derivation. The KAS model-list routing gap can still report `unpriced`.

The routing patch intentionally allows named unpinned agents to enter native routing. Explicit spawn, role and backend settings retain their existing precedence. This affects other eligible named agents too. The reviewer's spec hook blocks exit 2, but Crew can continue after a crashed or timed-out spec hook, so this is not a proven fail-closed write boundary.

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

Compare the ten installed Crew runtime files with the patched source and check Studio's payload against its manifest. Two target-project paths are merge targets and may legitimately differ from the bundle. Test in a temporary data home and project so that existing workflow state is not changed.

## Rollback

Stop the gateway and preserve the current data home, Studio app data, target repository, intents, receipts and conversations. Restore the exact previous Crew venv and app files from verified backups, or build a clean pinned installation separately. Restore the project harness through Studio's receipt-backed rollback/preview, preserving unrelated files and workflow data. Restore the previous model, MCP and allowed-root settings as appropriate. Start again through the VS Code task and check readiness, Studio health and the existing binding before continuing. Never apply an old whole-tree backup blindly over newer runtime data.

## Evidence and limits

On 2026-12-11 the consolidated Studio patch applied to a clean export of the pinned commit. Its 18 changed files matched the installed Studio files byte for byte. The patched app manifest matched all 376 bundled entries. Crew's two patches applied cleanly to the official 0.13.0 source and the patched runtime files matched the active installation. The isolated Studio regression suites recorded 275 passed and 1 skipped. The Crew routing and PostToolUse suites passed 97 tests using Crew's pinned pytest dependencies, with 46 warnings including AsyncMock warnings. The first run with a newer pytest-asyncio failed in the upstream fixture setup. Five launcher tests passed. The patched Crew source was installed into a temporary venv and all six patched files matched the active environment. The Studio app installed into an isolated data home. Enabling was refused by the expected third-party app policy until owner trust is granted. The earlier live Todo reviewer reached an approval gate, with one erroneous HUMAN_TURN and an unverified actually served model. See [the pilot record](LIVE_REVIEWER_FIXES.md). Clean installation, app registration, saved MCP consent and restart on a fresh data home are not yet verified end to end.

### Offline prerequisites for shared delegation

The same Crew hook patch now carries dashboard prompt origin into the Studio hook and forwards child tool arguments on PostToolUse. Studio records a machine or unknown dashboard prompt as `HOST_TURN`. Genuine dashboard gate replies go through the admitted prompt hook. Transcript-only KAS steers carry no trusted origin, so send gate replies when the conversation is waiting for input. Standalone Kiro keeps its existing steer handling. Install the two updated Crew and Studio sides together at the recorded versions.

On a fresh patch application, 297 targeted Crew tests passed, including the native start queue and the child PostToolUse regression. The latter reproduced the missing input before the fix. Studio passed 180 tests covering prompt origin, human replies, reviewer dispatch/completion, session binding and the payload manifest, with one upstream skip. Crew emitted fixture AsyncMock and deprecation warnings. Fresh pinned source exports accepted the patches and matched the tested changed files byte for byte. The active runtime continues to use the previous reviewer baseline. See [the next trial and permission findings](../../docs/NEXT_STEP.md).
