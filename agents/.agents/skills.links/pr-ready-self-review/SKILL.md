---
name: pr-ready-self-review
description: >-
  Turn a working change into a focused, reviewable diff by checking it
  independently against intent/specification and repository standards. Use
  after a solution works but before opening a PR, or when asked to finalize,
  clean up, harden, polish, or self-review a branch or working-tree change.
  Pins the exact tip and comparison base, decides the design shape (where a
  value is decided and code lives, which checks, state, and parameters earn
  their place, distance from the base), minimizes scope, audits test quality,
  and runs targeted verification without pushing to a PR implicitly.
---

# PR-Ready Self-Review

A passing change is not finished until the diff is necessary, understandable, and faithful to its intent.

Apply `investigate-dont-assert`: ground findings in the actual diff, code, tests, and project guidance. Preserve unrelated user changes.

Establish authority before proceeding. A request to review or report is read-only: inspect and report findings without editing. A request to clean up, finalize, harden, or polish authorizes in-scope edits, followed by another review pass.

## 1. Pin the review object

Record the current branch, tip SHA, `git status --short`, and fixed comparison point. Resolve the base and inspect its merge-base diff (`<base>...HEAD`), staged and unstaged diffs, and the full contents of in-scope untracked files. Fail early on a bad ref or unexpectedly empty review object.

Identify the originating issue, spec, task contract, or conversation. Find repository standards in applicable `AGENTS.md`, `CLAUDE.md`, rules, contributing docs, and neighboring code. State when no written spec exists.

## 2. Review two independent axes

Keep findings separate until both passes are complete:

- **Intent:** missing or partial requirements, behavior that was not requested, and implementation that appears to satisfy the words but not the intended behavior.
- **Standards:** correctness, project conventions, abstraction boundaries, maintainability, diagnostics, performance/compatibility/security risk when relevant, and test quality.

Repository-specific standards override generic preferences. A construct that fails a step 4 question is a finding with a decided fix, not a judgment call; leave other style questions as judgment calls unless a documented rule makes them hard requirements. Do not let success on one axis hide a failure on the other.

Reading a conventions list and eyeballing the diff against it does not catch breaches; the list is abstract and the diff is concrete, so force a per-line join. For each import or dependency edge, new module, new function, new field, and new check the diff introduces, grep the package for existing uses of the same kind. Zero precedent means you are either the first of a new category or in breach of a convention — resolve which before shipping, and say which it was.

## 3. Understand before reshaping

State the one problem solved, the original behavior, the exact corner case, and why the new mechanism addresses it. Back non-trivial decisions with a concrete case from the real path: the triggering input plus a representative accepted and rejected case where useful.

## 4. Decide the design shape

Ask the questions below of every construct the diff adds or changes: each value, function, module, field, parameter, check, branch, and documentation sentence. A construct that fails a question is a finding with a decided fix, not a judgment call. When cleanup edits are authorized, make the fix; when the request is review-only, report the principle, the lines, and the fix. Ask the user only when principles conflict or a fix changes user-visible behavior beyond the change's intent.

1. **Fit the existing design.** The change should read as if the codebase had been designed for it from the start.
   - Does the base already have a mechanism, contract, or pattern carrying this meaning? Use it.
   - Is each touched function as close to the base as the change allows? Revert what the change does not need.
   - When the change removes a constraint, are its remnants gone from the code too: floors, special cases, and defaults derived from it?
2. **One owner, one decision.** Every value and every piece of knowledge has one owner, the component that has its inputs and the responsibility for it, and is decided there once.
   - Where does the codebase already make decisions of this kind, and from which resolved source? Decide there, from that source, rather than from a raw copy read at an earlier stage; trace the call order to confirm every reader comes after it.
   - Is the value decided exactly once? A provisional assignment corrected later, or a second resolution pass, fails even when each step is right; so does discarding an input to decide earlier.
   - Does a shared or generic layer now know about one specific backend, model, or case?
   - Does each new function or table live in the module whose concept it expresses and whose callers use it?
3. **Necessity.** Every check, fallback, parameter, field, helper, branch, and cache key earns its place with a realistic case on a supported path.
   - What concrete input exercises it, and what breaks if it is removed?
   - Is it already guaranteed by construction upstream, or refused by the code the value flows into next? Read one level down to find out.
   - Does it serve the main use case, or a rare one that the codebase elsewhere handles with a simple error?
   - Does a key or field carry something that never varies in production?
   - Where a mechanism looks more complex, or more naive, than the obvious alternative, measure both, keep the one correct by construction, and say why at the site.
4. **Users need no internals.** The interface is correct without knowledge of implementation limits.
   - Is every default correct on the primary configuration, using the most specific knowledge the system has?
   - Is every explicit user choice honored, or refused with an actionable message, and never silently changed?
   - Does any documentation sentence or number become false when implementation details change? Correct what the change makes false; leave users' documented choices (commands, settings) as they are unless the change's intent includes them.

## 5. Minimize the diff

When cleanup edits are authorized:

- Fix the root cause rather than adding cost or complexity around it.
- Remove incidental edits, speculative options, and dead or contradictory code; checks, state, parameters, and helpers follow step 4.
- Preserve existing names, order, comments, logging, and style unless changing them is necessary.
- Keep generated changes separate and explain why they are present.

The default for each added line is removal until it earns its place.

## 6. Consolidate at the right seam

When cleanup edits are authorized, audit sibling call sites for the same logic. When duplication is real, move only the common policy behind one well-named interface; keep caller-specific decisions with their owners.

For a new abstraction, apply the deletion test: if removing it only removes indirection, it is too shallow; if its policy would spill across callers, it earns its seam.

## 7. Audit tests and comments

- Cover behavior at the cheapest faithful seam; use a unit/pass/IR test instead of end-to-end coverage when it proves the same contract.
- Verify the test would fail on the bug or missing behavior and that expected results come from an independent oracle.
- Reuse existing positive coverage; add representative negative cases for distinct branches without duplicating layers.
- Comments follow the shared AGENTS.md Comments section: match the surrounding density and remove redundant ones.
- A comment must explain how the assertion detects what it claims, not merely restate the defect. If the reader cannot get from the asserted expression to the property being protected, the missing step belongs in the code or on the type — not in a comment about consequences.
- Take expected values from the codebase's real classes and data (a configuration class with its defaults, a checked-in file) rather than fixtures whose field names mirror the code under test, which pass even when the code reads the wrong field.
- Choose inputs that separate the terms of a formula, so a test of `max(a, b)` fails if either term is dropped; confirm by breaking the code once and watching the test fail.
- Test the same abstraction level as the surrounding tests and the code under change; never a layer below. A case that exercises the diff's own test helper, fixture, or hand-built input reads as coverage while catching nothing shipped code could break. Ask which shipped component fails if this assertion is wrong — if only the helper does, drop the test and keep its guard inline.

## 8. Verify and present

Run the narrow targeted checks after each code-changing cleanup, and the repository's mandated pre-commit command exactly as its instructions state. When the change moves when or where a shared value is decided, run the tests that read that value on the base and on the change and compare outcomes, so pre-existing failures are not mistaken for regressions. Run broader validation only in proportion to risk and user authorization; do not start a long build silently.

Before presenting PR text or a commit message, remove private repository names, links, run identifiers, and internal hosts when the target is public. Commit a message with Markdown headings using `git commit --cleanup=verbatim`; the default cleanup deletes lines starting with `#`.

Present:

1. Current branch/tip, comparison base, and evidence freshness.
2. Intent findings and standards findings, kept distinct and ordered by severity.
3. Final problem/fix/trade-off summary and targeted test results.
4. Remaining risks, untested axes, and any deliberately deferred work.

## Completion check

- [ ] Review base, tip, tracked and untracked scope, and originating intent are explicit.
- [ ] Intent and standards were reviewed independently.
- [ ] Review-only requests produced findings without file edits.
- [ ] Every changed line is necessary; unrelated user work is untouched.
- [ ] Abstractions reduce policy duplication rather than add forwarding layers.
- [ ] Every added or changed construct was asked the step 4 questions; each failure has a decided fix, and touched functions differ from the base only where the change needs it.
- [ ] Tests use faithful seams and independent expected results, at the abstraction level under change rather than a layer below.
- [ ] Targeted validation passes; broader checks are authorized and proportionate.
- [ ] No publishing push occurred without current-turn authorization.
