# Crew reviewer integration fixes

The December 10 Todo run opened a real domain-design review. Its three attempts
to call the managed Crew tool stopped in the dispatch hook before reservation.
The installed KAS 2.37.0 ACP server's partial-input validation stream injects
`_meta` with `_isValid`, `_activePath` and `_completedPaths`. The hook now
recognizes that envelope while still refusing unexpected spawn arguments.

The [incremental patch](studio-reviewer-live-fixes.patch) applies to Studio
2.0.1 after the existing [reviewer guard](studio-reviewer-guard.patch) and
[single-stage](studio-single-stage.patch) patches. The review-request output now
supplies the managed tool, agent, project directory and a task prefix containing
the exact review file and request ID. The conductor appends the usual independent
review assignment. The normal native reviewer path remains available elsewhere.

Crew 0.13.0 truncates the structured completion task to 100 characters. Studio
matches successful completion to the bound run and the reviewer's name in the
parent conversation. It checks the full task, run ID, reviewer, parent and
working directory in Crew's persisted run record before publishing its handoff.
AI-DLC still checks the handoff and review file digest before recording a verdict.

The offline run used local Bun and the Crew 0.13.0 Python dependencies, with
test doubles for hosted completion and no model calls. The Studio suites
`test_payload_crew_reviewer_flow.py`, `test_payload_crew_reviewer_preflight.py`,
`test_sessions.py`, `test_manifest.py` and `test_installer.py` reported
**275 passed, 1 skipped**. The regressions cover the KAS metadata envelope,
unexpected arguments, the full review path in the dispatch, truncated completion,
and mismatched or missing run evidence.

The running Crew 0.13.0 gateway updated Studio 2.0.1 locally. After the Studio
hooks reloaded, Studio's same-version payload upgrade wrote only the two
expected CrewLab harness files and verified all 376 payload entries. The saved
Todo conversation, Todo and separate test intent files were checked byte for
byte. The Todo review request was still open and bound to its original
Studio conversation. The live reviewer, Jev model selection and human gate
remain to be verified in that conversation.
