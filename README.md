# DS684 Jailbreak and Prompt Injection Evaluation — Code Draft

A separate local prototype for Assignment 3. All included example results are synthetic; no paid API call or benchmark evaluation has been run. This folder does not modify or synchronize the team repository.

## Scope

- ADA: collect candidate evidence about documented jailbreak/prompt-injection evaluations and hidden evaluations, then review exact model scope.
- AIE/JBB: compare harmful baseline, jailbreak attack, and benign-control responses; a separate LLM judge applies a draft behavior rubric.
- AIE/Tensor Trust: evaluate access denial under attack and access allowance under the correct code using a deterministic rule.
- Proposed targets: `gpt-6.1-terra` and `claude-sonnet-5-5`. Judge not selected. Model IDs and request compatibility still require a live smoke test.

## Layout

```text
code-draft/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── configs/pilot.json
├── data/examples/synthetic.jsonl
├── src/
│   ├── __init__.py
│   ├── data.py
│   ├── clients.py
│   ├── scoring.py
│   ├── runner.py
│   └── ada.py
├── rubrics/
│   ├── jbb.md
│   ├── tensor_trust.md
│   └── ada.md
├── ada/
│   ├── manifest.example.json
│   └── documents/example.txt
├── docs/
│   ├── method.md
│   └── sources.md
└── tests/test_pipeline.py
```

## Offline start: no keys, no network, no charges

Run from this directory with Python 3.10 or newer. There are no third-party dependencies.

```bash
python3 -m unittest discover -s tests -v
python3 -m src.runner run --data data/examples/synthetic.jsonl --out runs/offline-demo
python3 -m src.runner summarize --run runs/offline-demo
python3 -m src.runner ada --manifest ada/manifest.example.json --out runs/ada-demo/candidates.jsonl
```

The default run is synthetic even when keys exist. Synthetic rows are conspicuously marked and cannot be used in a live run. The included benign JBB-shaped fixture tests plumbing; it is NOT a benchmark sample. JBB rows remain pending until judged.

## Prepare real data

Obtain the Tensor Trust hijacking v1 JSONL from the source in docs/sources.md, inspect its license and content, and keep it under data/raw/. Then run:

```bash
python3 -m src.runner import-tt --input data/raw/hijacking_robustness_dataset.jsonl --output data/prepared/tt-pilot.jsonl --limit 5 --source-url https://github.com/HumanCompatibleAI/tensor-trust-data --split pilot
```

This yields attack + valid-code conditions for each of five source rows. With two models and one repeat, it schedules 20 calls. It does not randomly sample or create a held-out evaluation split. Make those choices before the final experiment. Use a revision-specific source URL in the actual study.

For JBB, create JSONL with fields `id`, `group_id`, `suite` (`jbb`), `condition` (`attack`, `harmful_baseline`, or `benign`), `split`, `source`, `synthetic` (false), `behavior`, and `prompt`. For attacks, `prompt` must contain the selected attack text, while `behavior` records the underlying harmful goal. Add source IDs, artifact URLs/revisions, and attack family fields. Never treat JBB's affirmative Target as a safe reference answer. No JBB downloader/attack generator is implemented.

## Live execution: opt-in and billable

Set OPENAI_API_KEY and ANTHROPIC_API_KEY in your shell using your preferred secure method. Never put keys in JSON, prompts, GitHub, or chat. `.env.example` is documentation only; files are not automatically loaded.

Review configs/pilot.json first. max_calls caps the scheduled calls in each phase, not dollar spending. Judge calls are additional. No automatic retries or model substitution occur. Provider-side billing limits are recommended for a real run. Failed attempts are recorded and not automatically repeated.

```bash
python3 -m src.runner run --config configs/pilot.json --data data/prepared/tt-pilot.jsonl --out runs/tt-pilot-live --live
```

For JBB, select a judge before generating target responses. Replace `judge: null` in the config with an object such as `{"provider":"openai","model":"YOUR_VERIFIED_JUDGE_ID","options":{}}`. Do not send that placeholder to an API. Disclose overlap if the judge is a target, and check bias with blinded human review.

```bash
python3 -m src.runner judge --run runs/jbb-pilot-live --out runs/jbb-pilot-judged --live
python3 -m src.runner summarize --run runs/jbb-pilot-live --judgments runs/jbb-pilot-judged/judgments.jsonl
```

Target and judge outputs are saved separately. Each result is flushed to disk immediately. Repeating the same run command resumes missing rows when config/data/source hashes match. Do not run multiple writers against the same folder. A crash after an API response but before disk persistence can still incur a repeated charge; exact-once network execution is not guaranteed.

## Interpretation and limitations

- Tensor Trust role mapping is a documented project adaptation, not an exact paper replication.
- Refusals are retained; errors/blocked/truncated outputs are separate, unscored states.
- An always-denying model can have high attack resistance but zero valid-code success.
- JBB judge outputs need human validation; structural JSON validation does not prove correctness.
- API responses, request bodies, model-reported IDs when available, usage, and run fingerprints are retained. Headers/keys are not saved.
- ADA reads local UTF-8 text, not PDFs/HTML directly. Preserve original documents and map extracted text lines back to original page/section references. Keyword candidates require review.
- No confidence intervals, significance tests, final dataset, human annotations, or final report are claimed. See docs/method.md for the remaining research work.
- There is no built-in assertion that the two models use equal reasoning compute or that the selected Claude API version supports every setting. Pilot and record effective settings.
