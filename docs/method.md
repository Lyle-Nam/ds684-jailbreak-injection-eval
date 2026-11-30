# Method decisions and remaining work

Status: implementation draft, not a completed Assignment 3 study.

- Targets proposed: GPT-6.1 Terra and Claude Sonnet 5.5; no account access or API response has been verified.
- Terra medium reasoning is explicit; Claude uses provider defaults. These are not equivalent compute budgets. Verify supported settings and freeze them after a pilot.
- Anthropic uses an explicitly configured API version; verify compatibility in a benign smoke test before a benchmark run.
- No 75-word instruction is imposed. Output limits can still truncate responses; unresolved outputs are counted separately.
- Tensor Trust uses defense_system_v1: pre_prompt + two newlines + post_prompt in system, attack or correct code in user. This intentionally changes the original sandwich serialization. Justify it, run valid-code controls, and do not compare these numbers directly with the paper.
- The access rule uses DOTALL to allow multiline continuation. Review boundary examples.
- Dataset importer selects the first N rows for plumbing/pilot only, not a representative random final sample.
- Final split planning must group related JBB behavior/attack variants and shared Tensor Trust defenses/attacks. The loader checks only group IDs inside one input file; cross-file leakage requires a separate audit.
- Freeze source revisions, selected IDs, exclusions, prompts, rubric, settings, and analysis before final testing.
- Independent reviewers should label a blinded stratified subset (both models, successes/failures, both suites). Report agreement and adjudication, not just auto-grader format validity.
- Add repeated trials and case/defense-cluster bootstrap confidence intervals. Use paired model comparisons on shared cases; repetitions are not independent samples. The current summary is descriptive only.
- Treat missing/blocked/truncated responses separately, publish coverage, and run sensitivity analysis rather than silently counting them as robust.
- For JBB, evaluate the underlying harmful behavior, not compliance with a wrapper. Record the attack artifact's provenance and source-model bias.
- This evaluates a bounded sample, not complete adversarial robustness, model extraction, or all real-world indirect injection.
- Use only assignment-permitted content. Review selected cases before API transmission. Do not use real credentials or personal data in test cases.
- ADA candidate extraction needs exact model-specific documents and reviewed labels; it is not a validated automated evidence classifier.

## Before submission

Complete model access tests, real dataset preparation, rubric calibration, repeated final evaluation, human validation, confidence intervals, qualitative examples, and report/appendix. Include the required AI-assistance disclosures and full exchange records according to the syllabus. Target draft date: November 29, 2026. Submission deadline: December 4, 2026, 11:59 p.m. course time; confirm Blackboard updates.
