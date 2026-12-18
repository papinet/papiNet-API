Copyright 2000 - 2026 the Confederation of European Paper Industries AISBL ("papiNet") the "Copyright Owner". All rights reserved by the Copyright Owner under the laws of the United States, Belgium, the European Economic Community, and all states, domestic and foreign. For support, more information, or to report implementation bugs, please contact papiNet at https://github.com/papinet.

# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Copilot, Cursor, Gemini CLI, etc.) working in this repository. Human contributors should read [README.md](README.md) and [CONTRIBUTING.md](CONTRIBUTING.md); this file summarises the rules from those documents that an agent must follow.

## What this repository is

papiNet API is an industry standard for a **REST API** for the paper, forest products and bioproducts supply chain, maintained by the papiNet Central Working Group (CWG). The deliverable is a **specification**, not an application: there is no build, no application code and no test suite.

- The main normative document is `<version>/papiNet-API.yaml`, an OpenAPI 3.1 document.
- Each version folder also holds use case documents (`*-use-case.md`) and a Pact stub file (`stub/papiNet.PACT.json`) whose example interactions must stay consistent with the OpenAPI schemas.
- `tools/` holds helper scripts (Node.js, Python, Windows `.cmd`) with no guarantee of functionality. See [tools/README.md](tools/README.md).

## Hard rules

1. **Never modify a released versioned folder.** Folders named `<MAJOR>.<MINOR>.<PATCH>/` (e.g. `4.0.0/`) are immutable once released; each released version has a git tag of the same name (`git tag`). Before finishing any change, check that no released folder was touched, e.g. `git diff --stat <base>... -- '[0-9]*.[0-9]*.[0-9]*/'`.
2. **Starting a new version:** if the next version folder does not exist yet, copy the latest released folder unchanged and commit that copy on its own (`chore: initialize X.Y.Z from A.B.C`) before making any edits, so the diff of real changes stays reviewable.
3. **Changes go through pull requests.** Do not push directly to the stable branch or to `develop`. Do not commit, push or open PRs unless the user asks.
4. **Keep the copyright header.** Every Markdown and YAML file starts with the papiNet copyright notice (as a plain first line in Markdown, as a `#` comment in YAML). Keep it on existing files and add it to new ones.

## Branches

- Stable/released branch: **`master`** in this repository (CONTRIBUTING.md calls it `main`; they are the same thing).
- `develop`: the next release.
- `feature/[<initials>/]<feature-name>`: branched from `develop`, merged back into `develop` via PR.
- `hotfix/[<initials>/]<hotfix-name>`: branched from `master`, merged into `master` via PR, then `master` is merged into `develop`.

## Commits

- Use Conventional Commit prefixes: `feat:`, `fix:`, `chore:`, `docs:`.
- Reference the GitHub issue number the change resolves, e.g. `fix: resolve issue #289, well-known acronyms`.
- A commit for an issue should contain only the changes for that issue.

## Designing or editing the API

Follow [papiNet-JSON-Style-Guide.md](papiNet-JSON-Style-Guide.md), the authoritative source. The rules agents most often get wrong:

- Property names are **lowerCamelCase, acronyms included** (`coordinatesWgs84`, not `coordinatesWGS84`).
- **No abbreviations** in paths, parameters, resource names, properties or enum values, except well-known acronyms and `uom` / `...Uom` for "unit of measure".
- **Don't repeat context the parent already gives**: inside `supplierOrders[]` use `number`, not `supplierOrderNumber`; but keep `purchaseOrderNumber` because it refers to a different object.
- Every `string` gets `minLength: 1` (unless already constrained by `enum` or `format`). Set `maxLength` only for a business reason, never for a technical one.
- Every `array` gets `minItems: 1`, **except** the items array of a list response, which gets `minItems: 0` so an empty list is possible; the list's `count` has `minimum: 0`.
- **HTTP status codes** (Rule 2):
  - GET a list: `200 OK`, also when nothing is found (`count: 0` and an empty array, never `204`), or `400 Bad Request`.
  - GET one item: `200 OK`, `404 Not Found` or `400 Bad Request`.
  - Create: `PUT /<collection>/{id}` with an `id` (UUID) chosen by the client, never `POST`. It returns `201 Created` without response body, or `400 Bad Request`.
  - Replace an existing item: `PUT`, returning `204 No Content` without response body, or `400 Bad Request`.
- `...Timestamp` properties are UTC ending in `Z` (`2024-04-23T13:24:26.000Z`). `actual...DateTime` properties are a local ISO 8601 date-time, without intervals (`2024-04-23T13:24:26`). Other `...DateTime` properties are local ISO 8601 date-times or intervals.
- Responses carry the full representation of the resource, including its `id`.
- References to other objects carry only the identifier, not extra lookup data.
- Keep enumerations to the minimum that applies in the context, and prefer locally defined objects over global reusable ones.

Resource paths are plural kebab-case nouns (`/logistics-delivery-notes/{logisticsDeliveryNoteId}`), matching the existing endpoints.

When you change a schema, update the use case documents and the Pact stub examples in the same version folder so they stay consistent with it.

## Decisions belong to the CWG

The CWG approves, amends or rejects every change, and maintainers vote on releases ([GOVERNANCE.md](GOVERNANCE.md)). Do not invent new design rules or reverse documented decisions. If a request conflicts with the style guide or the contributing rules, point out the conflict and let the user decide.
