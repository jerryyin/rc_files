---
name: close-perf-gap
description: >-
  Find where a performance gap to a reference implementation lies and steer
  work toward closing it: state the gap in the benchmark's own outcome unit,
  compare each piece with the reference's same piece at equal work, keep costs
  apart from waits, and derive every deciding number again for the current
  target. Use when our system (for example TokenSpeed) trails a reference
  (vLLM, SGLang) on a benchmark and you must decide where the gap is or what to
  fix next; when scoping, steering or judging a campaign or round that chases
  such a gap; or when work on a gap stalls or fixes stop moving the outcome.
---

# Close a Performance Gap

A gap is one outcome, on one workload, that differs between two systems. Effort is lost less to weak fixes than to wrong targets: steering by a unit the benchmark does not score, ranking pieces by how large they are instead of by how much larger they are than the reference's, and building on numbers produced for another question. Work from the outcome down, compare like with like, and let measurements of both systems choose the target before anything is built.

Apply `investigate-dont-assert` to every claim. This skill decides what to measure, compare and rank.

## 1. Start from raw records, not inherited conclusions

Earlier reports, summaries, fitted lines and rankings were produced for their own targets: the precision, the load they were measured at, the caveats they kept and their interpretations all served that question. Use them to know where to look. Read every number that will decide this target (the reference's behaviour, the size of each piece, any bound or fit) again from the raw records, such as logs, client records and traces, or measure it again where the records never held it. Carry each number's kind with it: measured value, bound, fitted parameter, or measured under a stated load or instrumentation.

Done when every input that decides the ranking traces to a raw record or to a measurement made for this target.

## 2. State the gap in the outcome's unit

Write down what the benchmark scores and the chain that produces it; for a closed-loop client, for example, time per output token sets request time, request time sets the request rate, and the rate sets throughput. Find the link that carries the gap, and steer by the least diluted quantity that still determines the outcome, pooled the way the outcome pools it. Per-request averages, percentiles and composite scores weight things differently: use one only after it reproduces the gap.

Done when one steering metric, its relation to the outcome and both systems' values from full runs are written down.

## 3. Measure the noise first

Repeat identical full runs of each system. The run-to-run spread decides how many runs resolve a given change, and whether short runs, traces or single-device benchmarks may judge anything before they are calibrated against full runs.

Done when each system's spread and the resulting resolution are known.

## 4. Configure like the reference

Serve with the reference's settings wherever both systems support them, and read startup logs and the resolved configuration for silent fallbacks: ignored tuning files, disabled fast paths, workarounds for bugs the current stack no longer has. Settings the reference does not use are a separate tuning avenue for after the match; mixing them in now confounds the comparison.

Done when every setting difference is matched, or named with the reason it cannot be.

## 5. Compare structure at equal work, then parts

Split both systems' runs into the same pieces: the kinds of step, how often each runs, how long each lasts and the work each carries, from untraced full runs and each system's own records. Instrument the reference where it records nothing. Compare each piece with the reference's same piece at equal work, and account separately for the work each carries: in a closed loop the slower system carries more per step, which magnifies a cost difference. Rank pieces by their excess over the reference, priced in the steering unit, and only then descend into the parts of the pieces that differ, the same way.

A piece's share of your own time ranks nothing, and neither does a total that nets phases against each other or compares references measured at different loads.

Done when a table gives each piece both systems' values at equal work and each excess in the steering unit.

## 6. Keep costs apart from waits

A cost is time spent on a fixed amount of work. A wait is idle time, such as a late peer at a synchronization point, an empty queue or the host, whose size is set by something else. Rank costs. Trace each wait to the cost or decision behind it and give it to that owner; never rank a wait beside costs, and never make one a target or criterion.

Done when the ranking holds only costs and every wait names its cause.

## 7. Close the books before choosing a target

The ranked excesses, priced in the steering unit, must add up to the measured gap, and any model of the reference built from its pieces must reproduce its measured outcome. A miss that is a meaningful fraction of the gap is not "approximate": an input is wrong, and finding it comes before any target.

Done when the accounting closes within the spread, or the unexplained remainder is named as the next measurement.

## 8. Predict, change, judge, rank again

- Reason and measure before building. Give each candidate a predicted change in the steering metric, with the model's uncertainty stated (feedback that amplifies or offsets it), the layer to fix it in, and the measurement that will judge it.
- Develop kernels on single-device benchmarks at the shapes the system actually runs; judge in full runs.
- Judge each change by the steering metric against its prediction. A gain in the outcome is progress even when an intermediate criterion worsens; a criterion that moves against the outcome measures something else.
- After each change lands, measure and rank again on the new build. Closing one piece promotes the others.

Done when every landed change has its prediction beside its measured outcome, and the next target comes from the current build's ranking.

## When work on the gap stalls

Suspect the target before the effort when:
- the pieces being worked on, priced in the steering unit, explain a small fraction of the gap;
- fixes close their named pieces while the outcome stays, or the outcome moves while the criterion stays;
- the model of the reference misses its measured outcome;
- the ranking in use comes from an earlier build, or from evidence gathered for another target.

Then repeat steps 1, 5 and 7 before attempting another fix.

## Running it as a campaign

State the outcome, the steering metric at the reference's within the spread, as the scope, and let the first round write the criteria after measuring; never fix the scope to a list of parts. Plan the first rounds as steps 1 to 7: read again, measure again, compare, reconcile. Count movement in the outcome as progress. Campaign mechanics belong to `initiate-loop-campaign`.

## Completion check

- [ ] The steering metric is in the outcome's unit and reproduces the measured gap.
- [ ] Each system's run-to-run spread is known, and conclusions sit above it.
- [ ] Every input that decides the ranking traces to a raw record or a new measurement for this target.
- [ ] The ranking compares each piece with the reference's at equal work, holds only costs, and every wait names its cause.
- [ ] The ranked pieces add up to the gap, and the model of the reference reproduces its measured outcome.
- [ ] Every landed change has a prediction, a measured outcome, and a fresh ranking on the new build.
