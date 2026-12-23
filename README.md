# MultiAgenticSystem — intelligent Crew development workflow

MultiAgenticSystem aims to make **Kiro Crew** a reusable, project-aware AI development team. The owner discusses an idea in ChatGPT, approves a strategic GitHub issue, and gives it to Crew. Crew should understand the target repository, produce an actionable plan for owner approval, coordinate suitable specialists, implement and test the approved work, obtain an independent review, and deliver a PR or report for the owner's decision.

This is a work in progress. The integration below is a demonstrated part of that goal, not the finished system. TARS is the architectural inspiration; there is no assumed TARS package.

## Intended workflow

`Idea → approved GitHub issue → repository-grounded plan → owner approval → implementation and tests → independent review → PR/report → owner decision`

A single plan is enough when it covers affected code, implementation, risks and verification. A separate technical plan and a second approval are optional for complex or uncertain work. The workflow must respect each target's instructions, permissions, Git conventions and CI. Genuine human approval remains separate from worker tool permissions.

Crew should select appropriate **agents, skills, backend, model, supported effort, tools and context** for each task. Capability knowledge and credit/usage-aware decisions belong in planning and execution, not just an end-of-run report. The owner should not need to launch each specialist or choose its model. These are product requirements; the pilot does not demonstrate all of them.

## What works today

The feature branch adds an optional [Jev worker backend switch](integrations/aidlc-crew/WORKER_BACKEND.md). It keeps Kiro as coordinator and selects Kiro or Codex for new unpinned workers. Applying the patches and updating the local dashboard and Studio payload are separate from pulling this repository.

The active local setup uses **Kiro Crew 0.13.0**, **AI-DLC Studio 2.0.1** and its bundled **AI-DLC 2.11.3**. The launcher uses `.runtime/kirocrew-venv`; the separate 0.14.3 venv is not its active environment. Version pins, patches, setup, rollback and offline checks are in the [integration record](integrations/aidlc-crew/README.md).

In the completed CrewLab calculator pilot, AI-DLC maintained the workflow and genuine human gates while Crew `spawn_run` ran a developer, a product reviewer and architecture reviewers. Their completions reached the orchestrator and the workflow reached its end. The approved plan was implemented, independently reviewed and tested. Requirements and build-and-test also contained inline work: the pilot does not show that every stage or specialist delegates. The earlier Todo reviewer reached its domain-design approval gate.

For the seven calculator workers, Jev selected **medium → Sonnet 5.5 once** and **complex → Opus 5.5 six times**. The configured simple tier points to Haiku 5.5 but was not exercised. Worker usage records total about **25.15 credits**, excluding the orchestrator and other charges. The routing uses configured tier-to-model mappings; independently verified served-model evidence and reliable native price-derived selection remain open. See the [pilot evidence and limitations](integrations/aidlc-crew/README.md#calculator-worker-pilot-2026-12-11).

The pilot is a useful integration result, not a usability or cost target: it involved multiple review rounds, permission prompts and guard corrections. It does not prove all roles, normal-mode worker permissions, every backend or cross-project operation.

## What remains

- Complete and verify the **GitHub issue → Crew → reviewed plan → implementation → PR/report** path on real project work.
- Build on Crew's native capabilities to select suitable profiles, skills, backends, supported effort and tools, and verify what workers actually receive. Broader specialist coverage, cross-backend selection and effective effort remain open.
- Make usage, allowance and context information available to the coordinator **during** work, with clear source and coverage; worker credits from a pilot are not full task accounting or a spending limit.
- Improve workflow efficiency and permission handling based on measured failures and unnecessary review cycles, while preserving independent review and genuine approvals.
- Verify fresh installation/recovery and reuse on another project. Do not treat successful fixture results as a production-readiness guarantee.

The [work plan](WORK_PLAN.md) keeps the complete requirements and incremental build order. Changes in scope or architecture are agreed with the owner. Prefer existing Crew features, then suitable extensions and compatible components, adding focused code only when needed.

## Start and operate

In VS Code, run **Tasks: Run Task → Kiro Crew: Start**. Wait for readiness and open the dashboard, then open **Apps → AI-DLC Studio**. Register the target repository explicitly and use its installed AI-DLC workflow. **CrewLab** is the dedicated local space for disposable Crew tests; it is not the product repository. Existing sessions and intents are local runtime data.

First-time installation, login, project registration and genuine approvals may still require owner action. Setup and recovery are described in the [integration record](integrations/aidlc-crew/README.md); the [calculator runbook](docs/NEXT_STEP.md) is a record of the completed pilot, not an instruction to repeat a paid run.

## Documentation and repository

| Where | Purpose |
| --- | --- |
| [WORK_PLAN.md](WORK_PLAN.md), [AGENTS.md](AGENTS.md) | Product scope, build order and contributor instructions |
| [Integration record](integrations/aidlc-crew/README.md) | Active versions, patches, installation, verification and pilot limits |
| [Research alignment](docs/RESEARCH_ALIGNMENT.md), [extension research](docs/research/CREW_EXTENSIONS_2026-11-16.md) | Requirements, reuse choices and supporting research |
| [Historical results](docs/CREWLAB_TRIAL_REPORT.md), [design and implementation plan](docs/NATIVE_DECISIONS_IMPLEMENTATION_PLAN.md) | Dated evidence and decisions; not a current implementation checklist |
| `scripts/`, `.vscode/`, `tests/` | Startup launcher, VS Code task and focused local checks |
| `demo/` | Small source fixture; disposable execution copies belong in CrewLab |
| `docs/history/`, `docs/research/` | Preserved research, provenance and earlier findings |

This repository is developed directly with ordinary Git commits. Runtime installations, credentials, sessions and generated test artifacts under `.runtime/` stay outside Git. Separate target projects retain their own files and conventions.

## License

Copyright (C) 2026 Zsombor Kovács.

This repository's original work is licensed under the **GNU Affero General Public License, version 3 only** (`AGPL-3.0-only`). See [LICENSE](LICENSE) for the full terms.

The goal is to keep covered derivatives open source: distribution must comply with the license's corresponding-source requirements, and modified versions used over a network must offer their corresponding source to the users interacting with them. Purely private modifications do not have to be published. Commercial use is permitted under these terms. See the [GNU AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html).

Separately licensed dependencies and any adopted third-party components retain their applicable licenses and attribution. This license does not relicense Kiro Crew, the coding backends, or separate target projects merely because this workflow is used to develop them.
