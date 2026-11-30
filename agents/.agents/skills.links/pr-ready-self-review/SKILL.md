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

Repository-specific standards override generic preferences. A design smell covered by step 4 is a finding with a decided fix, not a judgment call; leave other style questions as judgment calls unless a documented rule makes them hard requirements. Do not let success on one axis hide a failure on the other.

Reading a conventions list and eyeballing the diff against it does not catch breaches; the list is abstract and the diff is concrete, so force a per-line join. For each import or dependency edge, new module, new function, new field, and new check the diff introduces, grep the package for existing uses of the same kind. Zero precedent means you are either the first of a new category or in breach of a convention — resolve which before shipping, and say which it was.

## 3. Understand before reshaping

State the one problem solved, the original behavior, the exact corner case, and why the new mechanism addresses it. Back non-trivial decisions with a concrete case from the real path: the triggering input plus a representative accepted and rejected case where useful.

## 4. Decide the design shape

Aim for the shape the base would have if it had been designed with this change in mind, then keep each touched function as close to the base as that allows. Apply every rule below to the diff. When cleanup edits are authorized, make the decided change; when the request is review-only, report the rule, the offending lines, and the decided fix. Ask the user only when two rules conflict or the fix changes user-visible behavior beyond the change's intent.

1. **Lift a limit by deleting it.** When the change removes a hard-coded value, delete every floor, default, encoding base, and special-case set built on it rather than keeping it as the minimum or the common case. Check: the old value no longer appears as a floor, default, base, or special case.
2. **Defaults work on the primary configuration.** A default that fails on the change's main target is a bug; derive it from what the system knows rather than asking users to understand an internal limit. Use the most specific information available about the target (for example, the model's own shape) rather than a conservative floor that happens to be right for the main case. Honor an explicit user value or refuse it with the actionable limit; never change it silently.
3. **Join an existing contract before adding one.** Search for a field, trait, hook, or plan entry that already carries the same meaning (grep for synonyms of the concept) and use it. Add a new key only when none fits, and say why.
4. **Decide a value once, where its inputs exist.** Do not assign a placeholder that a later stage overwrites with better information. Leave it unset until the owner that has the inputs decides it, as the codebase already does for comparable settings, and run every check on the final value. When the inputs exist only at a later stage, move the decision there and confirm every reader comes after it; never discard inputs to decide earlier. Check: list each value assigned twice and every reader between the two assignments.
5. **Place code with its callers and its concept.** A function belongs in the module whose concept it expresses and that its callers already import, not in a convenient shared module none of them use it from. Knowledge of a recurring kind (a per-architecture table, a backend capability) goes beside the existing instances of that kind. Create a module only for a concept with no home. Check: for each new function, name its callers and the defining module's relation to them.
6. **Keep shared entry points and generic layers free of backend specifics.** Backend logic lives in the backend's module or branch. Prefer zero diff in entry points; when one must call backend logic, gate it exactly as existing features are gated.
7. **Every check names a realistic case where it fires.** For each new or kept check, including per-call checks on hot paths, walk one concrete input on a supported path that triggers it and state what it adds. Delete checks that upstream construction already guarantees or that a lower layer already refuses, unless the stated case shows an actionable message the lower layer lacks; find out by reading the callee the guarded value flows into next, one level down.
8. **Store nothing derivable.** Do not add a state field, flag, or cached reference for a value the code can derive or look up where it is needed; prefer the existing lookup. A value that is the same for every caller in a process (a server-wide setting) belongs neither in a cache key nor in per-object state: key and store by what varies in production, and let tests that vary it reset the cache themselves.
9. **Minimize each touched function's distance from the base.** Diff every touched function against the base and revert changes the feature does not need: signatures, keys, lookups, orderings. A new parameter that every caller must pass but only one operation uses means two operations share a function; split them (for example, build versus lookup) so only the operation that needs it takes it.
10. **No machinery for rare cases.** A fallback, extra resolution pass, or helper that serves only a first run, an uncached input, or a misconfiguration becomes the simplest correct behavior plus a clear warning or error, following how the codebase handles the same situation elsewhere. This applies to fallbacks, not to the change's main path: a more precise answer for the primary use case is not a rare case.
11. **Helpers need two callers; conditionals need a caller that exercises them.** Inline single-use helpers. Replace an `if value is None:` fallback with a plain assignment when no caller supplies the value.
12. **Correct documentation minimally.** Remove or fix statements the change makes false. Do not rewrite runnable commands or add numbers that drift with implementation details; point to the authoritative page instead.
13. **Justify a non-obvious algorithm where it looks naive.** Measure it against the obvious alternative, keep the one that is correct by construction, and leave one comment at the site saying why.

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
- [ ] Every step 4 rule was applied: each finding has a decided fix, and touched functions differ from the base only where the change needs it.
- [ ] Tests use faithful seams and independent expected results, at the abstraction level under change rather than a layer below.
- [ ] Targeted validation passes; broader checks are authorized and proportionate.
- [ ] No publishing push occurred without current-turn authorization.
