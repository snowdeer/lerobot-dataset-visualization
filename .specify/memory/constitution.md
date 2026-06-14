<!--
  Sync Impact Report
  ==================
  Version: (unversioned) → 1.0.0
  Bump type: MAJOR — initial ratification; all principles newly defined.

  Principles Added:
  - I. Library-First
  - II. Simplicity
  - III. No Authentication
  - IV. Full-Width Responsive Design
  - V. Backend + Frontend Architecture

  Sections Added:
  - Tech Stack Requirements
  - Development Workflow
  - Governance

  Templates Reviewed:
  - .specify/templates/plan-template.md ✅ — Constitution Check section is generic; no changes needed.
  - .specify/templates/spec-template.md ✅ — No auth requirements to add; example placeholders unaffected.
  - .specify/templates/tasks-template.md ✅ — Auth example is sample-only text marked for removal; no changes needed.
  - .specify/templates/commands/ ⚠ pending — Directory not found; skipped.

  Deferred TODOs: None — all placeholders resolved.
-->

# snowdeer-lerobot-visualization Constitution

## Core Principles

### I. Library-First

Verified libraries — especially Huggingface's official `lerobot` package — MUST be used in preference
to custom implementations. Re-implementing functionality already provided by `lerobot` or other
established packages is prohibited unless a documented limitation makes it unavoidable.

**Rationale**: Reduces maintenance burden, leverages battle-tested robotics tooling, and keeps the
codebase thin and auditable.

### II. Simplicity

The UI MUST remain simple and intuitive. Unnecessary visual or interaction complexity is prohibited.
Any feature that adds overhead without clear user value MUST be rejected.

**Rationale**: This is a PoC; clarity over feature richness ensures fast iteration and unambiguous
demonstrations.

### III. No Authentication

The service MUST NOT require login or authentication of any kind. All functionality MUST be
accessible without user accounts, sessions, or tokens.

**Rationale**: PoC scope — removing auth eliminates an entire implementation category and keeps the
demo immediately accessible.

### IV. Full-Width Responsive Design

The frontend MUST occupy 100% of the browser viewport width. Layouts MUST be responsive and adapt
to different screen sizes without causing horizontal scrolling.

**Rationale**: Robotics data visualization benefits from maximum horizontal real estate; responsive
design avoids the need for a separate mobile implementation.

### V. Backend + Frontend Architecture

The project MUST be structured as two separate layers:

- **Backend**: Python service managed with `uv`, built on FastAPI, using the official LeRobot
  library for dataset loading and manipulation.
- **Frontend**: Vue 3 application written in TypeScript.

Cross-layer API contracts (endpoints, request/response schemas) MUST be explicitly defined and agreed
upon before implementation of either layer begins.

**Rationale**: Separation of concerns enables independent iteration on UI and data logic; the stack
aligns with the LeRobot ecosystem and team expertise.

## Tech Stack Requirements

| Layer    | Technology                           | Notes                                   |
|----------|--------------------------------------|-----------------------------------------|
| Backend  | Python (managed via `uv`)            | `pyproject.toml` + `uv` lockfile        |
| Backend  | FastAPI                              | REST API framework                      |
| Backend  | LeRobot (official Huggingface lib)   | Dataset loading and manipulation        |
| Frontend | Vue 3                                | Composition API preferred               |
| Frontend | TypeScript                           | Strict mode SHOULD be enabled           |

Deviations from this stack MUST be justified and recorded in the relevant `plan.md` Complexity
Tracking table before implementation begins.

## Development Workflow

- Every feature MUST start with a `spec.md` and `plan.md` before any code is written.
- Backend–frontend API contracts MUST be agreed upon before either layer is implemented.
- The backend and frontend MAY be developed in parallel once contracts are established.
- No feature branch merges to `main` without a passing local smoke test of the core PoC flow.

## Governance

This constitution supersedes all other per-feature guidelines. Amendments require:

1. A clear statement of the principle being changed and the reason.
2. A version increment following these rules:
   - **MAJOR**: Removal or fundamental redefinition of an existing principle.
   - **MINOR**: Addition of a new principle or material expansion of guidance.
   - **PATCH**: Clarifications, wording improvements, typo fixes.
3. `Last Amended` date updated to the ISO date of the change.

All implementation plans (`plan.md`) MUST include a Constitution Check section verifying compliance
with Principles I–V before Phase 0 research begins.

**Version**: 1.0.0 | **Ratified**: 2026-06-14 | **Last Amended**: 2026-06-14
