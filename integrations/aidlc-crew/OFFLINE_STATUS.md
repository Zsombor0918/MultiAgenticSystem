# Crew 0.13.0 offline routing status

**Historical record.** Current patch and setup instructions are in [README](README.md). Later results and configuration supersede dated statements below.

The patch is against the official `v0.13.0` source archive. Its runtime hunk deletes only `or info.agent` and updates the adjacent docstring. The installed runtime file matched the original release before the experiment. The active runtime was not modified.

The baseline positive tests failed as expected with the original named-agent guard. After the change, the mock Jev receives each actual task and returns simple/complex tiers resolving to `fake-mini`/`fake-frontier`; the parent session and one mock call are checked. The existing runner fixture now checks the named agent and routed model passed to `get_or_create`; the usage test remains intact. Explicit `model="auto"` remains excluded.

A sandbox diagnostic demonstrated that `asyncio.to_thread(Path('/etc/hostname').read_text)` blocks in this environment; the same operation succeeds outside that sandbox. The routing trace stopped at `decisions.gate._consented_for` reading the temporary consent file before the provider call. Tests ran in the isolated source and virtualenv outside that sandbox, with a temporary pytest fixture blocking external TCP connect, connect_ex and DNS. The routing fixture substitutes `SystemOneProvider` with `_Oracle`; no real Jev call was made.

- `pytest -n 0 -q -x test/test_decisions_model_route_derived.py test/test_kas_agents.py test/test_kas_model_verb.py test/test_kas_model_select_capture.py test/test_kas_mode_binding.py`: **329 passed**, before the final addition of the explicit auto case.
- `pytest -n 0 -q -x test/test_decisions_model_route_derived.py::TestSpawnRouting test/test_decisions_model_route_derived.py::TestTheUsageRowOfARoutedStart`: **22 passed**, including explicit auto and runner assertions.
- Two pre-existing AsyncMock warnings occur in the usage runner fixture, alongside two deprecation warnings.

## Connected KAS peer check and offline status

The added `test_named_routed_worker_reaches_kas_peer` reuses the upstream `mode_stub`, `crew_agent`, session manager and context fixtures. A mock Jev chooses `fake-mini` from the task. The real Crew runner passes the name and model to a mocked session-manager boundary; that boundary creates an actual `AcpRuntime` connected to the existing KAS-shaped subprocess peer, and calls the real session handle. The peer records the injected profile, prompt and tools, the accepted `session/set_config_option` value, and the following `session/prompt`. The test checks the runner's `resolved_model` and passes it to the existing completion metadata builder. The session manager/provider boundary is a test double; this is not a real KAS or live hosted Jev test.

The final planned targeted regression command, `pytest -n 0 -q -x test/test_decisions_model_route_derived.py test/test_kas_agents.py`, passed **253 tests** with four warnings (two deprecations and two existing AsyncMock warnings). The connected check passed independently. Earlier related KAS mode and model tests also passed as recorded above.

The offline phase is closed for the agreed minimal patch. Live Jev classification, the actual served model and real worker profile are unverified. No active runtime, live provider, gateway, commit or push was involved. The temporary external network guard lives only in the isolated source's `conftest.py`; it is not part of the patch.
