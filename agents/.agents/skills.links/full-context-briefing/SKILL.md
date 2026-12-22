---
name: full-context-briefing
description: >-
  Brief a reader who knows nothing about a subsystem on a whole change (a pull request, branch, commit series or design) in one self-contained response: the vocabulary and fundamentals it rests on, the system it changes, the problem with real numbers, the mechanism, what each commit does and enables on its own, a before-and-after code walkthrough, why each piece exists, the alternatives rejected, and every changed file, so the reader never has to ask a follow-up. Use when the user asks for everything at once, e.g. "brief me fully on PR X", "I know nothing about this, give me all the background", "explain this whole PR end to end", or before they review, defend or land a change they did not write. For one question, one code spot, or a verdict on one claim, use context-briefing.
---

# Full-Context Briefing

A full briefing succeeds when a reader who has never seen the subsystem reads it once, top to bottom, and can then review, defend or land the change without asking anything. The usual failure is a briefing pulled out one question at a time: first the fundamentals, then which paths run where, then why a piece exists, then whether the evidence describes the revision in question. This skill answers those questions before they are asked.

Build on `context-briefing` for its flow, Change walkthrough and Comparison shapes, and on `investigate-dont-assert` for evidence and citation. This skill adds breadth: every topic below is covered once, in dependency order, around one running example.

## Workflow

1. **Pin the object.** Record the base, the head, and each commit's SHA, author and origin; the pull request's current head when one exists; and the platforms the reader cares about (vendor, hardware, configuration). Done when every later claim can name the revision and platform it describes.
2. **Build the question bank.** Before writing, answer every question below that applies, from the code, the history and the recorded data. Mark an unanswerable one unknown instead of dropping it. Done when each question has an answer with its evidence or an explicit unknown.
3. **Verify at the right revision and on the right platform.** Read the base for "before", each commit's own tree for "what commit N does or enables", and the head for "after"; a claim about an earlier state never rests on the current tree. Check a vendor-specific claim on that vendor's path (capability guards, platform checks, the installed package). Run a cheap check where reading cannot decide. Done when each claim's evidence comes from the revision and platform it is about.
4. **Pick one running example** with real values (one device, one batch, one request mix) and carry it through the problem, the walkthrough before and after, and the outcome.
5. **Write in dependency order** (shape below). Each section uses only terms and facts from the sections before it and opens with its conclusion.
6. **Reread as the newcomer.** After each paragraph, ask the next question that reader would ask. If the briefing does not answer it there or earlier, add the answer where the question arises, or mark it unknown. Done when no follow-up is needed to review or land the change.

## Question bank

- **Vocabulary:** every name in the diff, the description and the briefing: library, kernel, flag, environment variable, data structure, abbreviation. What it is, who maintains it, which vendor or platform it runs on, where it lives. Flag misleading names: a CUDA device name that means the AMD GPU on ROCm, a kernel named for one phase that runs in every phase, a library named in a generic path that only exists on one vendor.
- **Fundamentals:** the general mechanisms the change depends on, from first principles, each with the smallest example that shows it: what is fixed at capture and what is read at run time, why work is padded and to what, how work is split across devices and where devices wait for one another.
- **System map:** the components involved and when each runs (startup, per step, per call; capture or replay; eager or graph); what runs per device and what waits on all devices; every execution path the change could touch, named even when the change leaves it alone.
- **Problem:** the base behavior on the running example, its cost or failure with measured numbers, and why that cost matters at the scale that motivated the change.
- **Mechanism:** what the change does, down to the level where the effect happens: what is computed, sent, received, read or written, by whom, and when.
- **Each commit:** what it changes; what it enables on its own and what stays off or breaks with it alone, checked at its tree; who wrote it, where it came from and why the history is split that way; which commits depend on which.
- **Each added piece:** why it exists, what breaks without it, and the evidence (an observed failure, a test that fails without it, a measurement). Say whether it removes a cause or guards a symptom, and what would make the hazard impossible by construction.
- **Coverage:** every path the mechanism must cover, each checked in code, with the code that triggers it on that path; how a path that is missed would show itself, silently or loudly.
- **Ordering and lifetime:** when state is created, what touches it first, why the production order is safe, and which order would break it.
- **Alternatives:** designs considered, rejected or dropped, with their measured costs and benefits, including tempting ones that measured no gain.
- **Every file:** each changed file, including tests, documentation, deletions and moved code: what changed and why; what each test catches; why anything was removed.
- **Evidence and gaps:** what was run, where and at which revision; what could not run and why; which claims are observed and which inferred; risks and decisions left to the reader.

## Shape

```markdown
<the answer in three to five plain sentences: what the change does, why, and its effect on the running example>

## Glossary
<each term and name the reader will meet: what it is, its vendor or platform, where it lives; misleading names flagged>

## Background
<the fundamentals, from first principles, one smallest example each>

## The system today
<components and when each runs; per-device versus all-device work; every path the change could touch; the running example through the base>

## The problem
<the base behavior on the running example, its measured cost or failure, and why it matters>

## The change
<the mechanism in one paragraph; then each commit: what it does, why it exists, where it came from, what it enables alone, what it depends on>

## Walkthrough
<context-briefing's Change walkthrough: the same phases and the same example, base first, then the change, with code at the deciding lines>

## Why each piece, and what was not done
<each added piece: why, what breaks without it, evidence; cause versus guard; coverage per path; ordering; alternatives with their numbers>

## Every file
<a table of file, change and reason; what each test catches; deletions and moves explained>

## Evidence and open questions
<what ran where, at which revision; observed versus inferred; what could not run; risks and decisions for the reader>
```

Length follows the change: walk only the essential path in code, but give every file a row and every path a line. Headings and tables keep a long briefing scannable.

## Completion check

- [ ] Every term is defined in the glossary or at first use, before anything relies on it.
- [ ] Each claim about a commit or an earlier state was checked at that revision, on the platform it concerns.
- [ ] Every path the mechanism should cover is listed with what triggers it there; unchecked paths are labeled.
- [ ] Each added piece states what breaks without it and how that is known.
- [ ] Alternatives that were weighed appear with their numbers.
- [ ] Every changed file, including tests, documentation and deletions, has a reason.
- [ ] One running example carries through the problem, the walkthrough and the outcome.
- [ ] The newcomer reread left no question unanswered.
