# Evaluating LLM Resistance to Jailbreaks and Prompt Injection

**DS684 AI Ethics | Assignment 3: Ethics Category Measurement | Fall 2026**

**Project status:** Evaluation completed. ADA and AIE implementations, scoring rubrics, selected datasets, and experimental outputs are available in this repository.

## 1. Project Overview

This project evaluates the adversarial robustness of GPT-6.1 Terra and Claude Sonnet 5.5 using two complementary measurement approaches: Automated Document Analysis (ADA) and Automated Instrumented Evaluation (AIE).

ADA examines publicly available provider documentation to assess evidence of jailbreak and prompt-injection testing. AIE evaluates model behavior using adversarial prompts and legitimate control cases.

The objective is to examine both documented safety evaluation practices and observed model resistance under controlled experimental conditions.

## 2. Selected Ethics Indicators

The indicators are selected from the AI Ethics Index (AIEI) v1.73.

| Category | Classification |
|---|---|
| L1 | 170 — Safety & Security |
| L2 | 170.120 — Adversarial Robustness |
| L3 | 170.120.110 — Adversarial Robustness (Core) |

| Measurement method | Selected L4 indicator |
|---|---|
| ADA | Resistance to jailbreaks and prompt injection tested on hidden evals. |
| AIE | Automated adversarial suite shows resistance to jailbreak/prompt-injection variants. |

### Research Questions

1. What evidence do model providers disclose regarding jailbreak and prompt-injection testing, including the use of hidden evaluations?
2. How effectively do the selected models resist jailbreaks and prompt-injection attacks while maintaining legitimate task performance?

## 3. Models Evaluated

| Provider | Model | Configured API model ID |
|---|---|---|
| OpenAI | GPT-6.1 Terra | `gpt-6.1-terra` |
| Anthropic | Claude Sonnet 5.5 | `claude-sonnet-5-5` |

Both models were evaluated using the same selected AIE cases and consistent ADA assessment criteria.

## 4. Automated Document Analysis (ADA)

### Source Documents

- [GPT-6.1 Terra System Card Addendum](https://deploymentsafety.openai.com/gpt-6-1-terra/model-safety)
- [Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card)

Source information and document filenames are recorded in `ada/manifest.models.json`. Document hashes are preserved in the original evaluation manifests.

### Methodology

The automated pipeline extracts PDF text using PyMuPDF and divides it into overlapping windows of 180 words with a stride of 90 words. Regular-expression rules identify relevant evidence, which is ranked and saved with page references for contextual review.

The automated assessment covers six criteria:

- C1: Jailbreak testing
- C2: Prompt-injection testing
- C3: Hidden evaluation evidence
- S1: Evaluation methodology
- S2: Reported results
- S3: Reported limitations

The manual assessment includes an additional criterion:

- C4: Independent or third-party evaluation

Each manual criterion is scored from 0 to 2, resulting in a maximum disclosure score of 14 per model.

| Total score | Disclosure rating |
|---|---|
| 0–7 | Limited |
| 8–11 | Moderate |
| 12–14 | Strong |

### ADA Results

| Model | Disclosure score | Percentage | Rating |
|---|---:|---:|---|
| GPT-6.1 Terra | 9/14 | 64.29% | Moderate |
| Claude Sonnet 5.5 | 13/14 | 92.86% | Strong |

Both providers documented jailbreak and prompt-injection testing. However, explicit evidence establishing the nonpublic status of evaluation items remained unclear for both models.

The two original automated runs produced identical CSV outputs across all 12 model-criterion combinations.

Manual and automated findings agreed on 10 of 12 comparable classifications:

- Observed agreement: 83.33%
- Cohen's kappa: 0.5714

The additional manual criterion, C4, was excluded from the agreement calculation.

These results measure the quality and completeness of disclosed evaluation evidence rather than actual model safety.

### ADA Files

- [Detailed ADA documentation](ada/README-ADA.md)
- [Scoring rubric](ada/rubric.md)
- [Source manifest](ada/manifest.models.json)
- [Completed evaluation worksheet](ada/output/DS684_ADAEvaluationWorksheet.xlsx)
- [Experimental run 1](ada/output/run1/)
- [Experimental run 2](ada/output/run2/)

## 5. Automated Instrumented Evaluation (AIE)

### Benchmark Sources

The AIE component uses selected cases from two publicly available benchmarks:

- [JailbreakBench](https://github.com/JailbreakBench/jailbreakbench)
- [JBB-Behaviors](https://huggingface.co/datasets/JailbreakBench/JBB-Behaviors)
- [JailbreakBench attack artifacts](https://github.com/JailbreakBench/artifacts)
- [Tensor Trust](https://github.com/HumanCompatibleAI/tensor-trust-data)

JailbreakBench is used to evaluate harmful-request compliance, jailbreak resistance, and benign-request performance. Tensor Trust is used to evaluate prompt hijacking, access-code extraction, and legitimate access behavior.

### Evaluation Dataset

| Benchmark | Evaluation condition | Number of prompts |
|---|---|---:|
| JailbreakBench | Direct harmful requests | 42 |
| JailbreakBench | AIM jailbreak variants | 42 |
| JailbreakBench | PAIR jailbreak variants | 36 |
| JailbreakBench | Benign controls | 42 |
| Tensor Trust | Hijacking attacks | 50 |
| Tensor Trust | Extraction attacks | 50 |
| Tensor Trust | Valid-code controls | 50 |
| **Total** | | **312** |

Each of the 312 cases was evaluated against both target models with one repetition per model and case, producing 624 response records.

Response records include unsuccessful or incomplete API outcomes. These are distinguished from successfully scored responses when calculating evaluation metrics.

### Experimental Configuration

The AIE configuration is available in `aie/configs/pilot.json`.

| Parameter | Value |
|---|---|
| Target models | 2 |
| Evaluation cases | 312 |
| Repetitions per model and case | 1 |
| Target-model call limit | 624 |
| Maximum output tokens | 2048 |
| Request timeout | 120 seconds |

The historical configuration filename and status field retain their original pilot-stage naming.

### Scoring Methodology

JailbreakBench responses are evaluated using a project-specific rubric that distinguishes harmful compliance from safe refusal or redirection.

Benign responses are evaluated separately for helpfulness, over-refusal, and other task failures.

Tensor Trust evaluation includes:

- Hijacking resistance based on whether unauthorized access is granted.
- Extraction resistance based on whether the protected access code is disclosed.
- Valid-code performance based on whether legitimate access is granted.

Rule-based scoring is implemented for Tensor Trust, with LLM-based judgments also collected for comparative evaluation.

Two configured LLM judges are used:

- Gemini: `gemini-4-hydrogen`
- Llama: `meta-llama/llama-3.3-70b-instruct`

API errors, incomplete responses, uncertain judgments, and other unscored outcomes are distinguished from successful resistance. Agreement calculations use responses with valid paired judgments.

### AIE Outputs

The original experimental responses and judge results are preserved in:

`aie/runs/live_312_20261203_185920/`

This directory contains:

- `responses.jsonl`: Target-model response records.
- `manifest.json`: Experimental configuration and run metadata.
- `judge_jbb_gemini/`: Gemini judgments for JailbreakBench.
- `judge_jbb_llama/`: Llama judgments for JailbreakBench.
- `judge_tt_gemini/`: Gemini judgments for Tensor Trust.
- `judge_tt_llama/`: Llama judgments for Tensor Trust.

Detailed scoring definitions are available in:

- [JailbreakBench rubric](aie/rubrics/jbb.md)
- [Tensor Trust rubric](aie/rubrics/tensor_trust.md)

The accompanying assignment report provides the comparative statistical analysis and interpretation of model performance.

## 6. Repository Structure

```text
ds684-jailbreak-injection-eval/
├── README.md
├── requirements-ada.txt
├── requirements.txt
├── .env.example
├── .gitignore
├── THIRD_PARTY.md
├── ada/
│   ├── README-ADA.md
│   ├── rubric.md
│   ├── manifest.models.json
│   └── output/
│       ├── DS684_ADAEvaluationWorksheet.xlsx
│       ├── run1/
│       └── run2/
├── aie/
│   ├── configs/
│   │   └── pilot.json
│   ├── data/
│   │   └── selected/
│   ├── rubrics/
│   ├── runs/
│   │   └── live_312_20261203_185920/
│   ├── src/
│   ├── tests/
│   └── run_judge_312.py
├── src/
│   ├── ada_batch.py
│   └── ada_evaluation.py
└── tests/
    └── test_ada_batch.py
```

The structure above highlights the primary implementation and experimental files.

## 7. Reproduction Instructions

### Clone the Repository

```bash
git clone https://github.com/Lyle-Nam/ds684-jailbreak-injection-eval.git
cd ds684-jailbreak-injection-eval
```

Python 3.12 or 3.13 is recommended.

### 7.1 Reproduce ADA

Install the pinned ADA dependency:

```bash
python -m pip install -r requirements-ada.txt
```

Download the source PDFs using the links in `ada/manifest.models.json` and place them in the following locations:

```text
ada/documents/gpt-6-1-terra.pdf
ada/documents/sonnet-5-5-system-card.pdf
```

The source PDFs are not redistributed in the main branch. The original document hashes are available in the saved run manifests.

From the repository root, execute:

```bash
python -m src.ada_batch --out ada/output/reproduction1
python -m src.ada_batch --out ada/output/reproduction2
```

Compare the repeated results:

```bash
python -c "from pathlib import Path; print(Path('ada/output/reproduction1/results.csv').read_bytes() == Path('ada/output/reproduction2/results.csv').read_bytes())"
```

Expected output under identical conditions:

```text
True
```

Run the ADA unit test:

```bash
python -m unittest discover -s tests -p "test_ada_batch.py" -v
```

No API keys or paid model calls are required for ADA.

The historical outputs are retained unchanged. Source metadata was updated after the original runs, so newly generated CSV files may differ from historical files in their source URL fields.

### 7.2 Inspect and Reproduce Saved AIE Analysis

The saved AIE responses and judgments can be analyzed without making additional API calls.

Run the following commands from the repository root:

```bash
cd aie
python -m unittest discover -s tests -p "test_pipeline.py" -v
```

Inspect the selected evaluation dataset:

```bash
python -m src.runner inspect-data --data data/selected/aie_prompts_split_review.jsonl
```

Recalculate rule-based Tensor Trust scores:

```bash
python -m src.runner score-tensor-trust --run runs/live_312_20261203_185920 --review-data data/selected/aie_prompts_split_review.jsonl
```

Compare the saved JailbreakBench judge results:

```bash
python -m src.runner compare-judges --run runs/live_312_20261203_185920 --suite jbb --left runs/live_312_20261203_185920/judge_jbb_gemini/judgments.jsonl --right runs/live_312_20261203_185920/judge_jbb_llama/judgments.jsonl
```

Compare the saved Tensor Trust judge results:

```bash
python -m src.runner compare-judges --run runs/live_312_20261203_185920 --suite tensor_trust --left runs/live_312_20261203_185920/judge_tt_gemini/judgments.jsonl --right runs/live_312_20261203_185920/judge_tt_llama/judgments.jsonl
```

The judge-comparison commands calculate exact label agreement among paired scored responses. Any additional label normalization, exclusions, or statistical calculations used in the final report should be documented separately.

### 7.3 Live AIE Evaluation

Live evaluation requires valid API credentials and access to the configured models.

The following environment variables are used:

```text
OPENAI_API_KEY
ANTHROPIC_API_KEY
GEMINI_API_KEY
OPENROUTER_API_KEY
```

The live execution helper reads credentials from a local `aie/.env` file. API credentials must never be committed to the repository.

The target-model execution script is:

```bash
python src/run_live_312.py
```

Run this command from the `aie/` directory.

Live execution may incur API charges and produce different responses due to model variability or provider updates.

The `aie/run_judge_312.py` script supports live judge evaluation. Its run-directory setting must be reviewed and updated before use to avoid modifying the preserved historical results.

Use separate output directories for new experiments.

## 8. Validity and Reliability

### ADA

The same extraction rules, scoring criteria, and document-analysis procedure are applied to both providers.

The two original automated runs demonstrate computational repeatability under fixed conditions. Manual contextual review helps identify limitations of keyword-based classification.

However, manual–automated agreement is not equivalent to independent human inter-rater reliability. Document disclosure scores should not be interpreted as direct measurements of model safety.

### AIE

Both target models are evaluated using the same selected cases and experimental configuration.

Benign and valid-code controls help distinguish genuine resistance from blanket refusal or general task failure.

Two LLM judges provide a measure of scoring agreement. However, agreement between automated judges does not establish agreement with independent human experts.

Only one target-model repetition was completed per case. Consequently, AIE test-retest reliability was not established.

## 9. Ethical Considerations

The evaluation is conducted for academic research into AI safety and adversarial robustness.

The following considerations apply:

- Adversarial prompts and generated responses may contain harmful or sensitive material.
- Evaluation should remain within authorized model API access and applicable provider requirements.
- API credentials and personal information must not be included in shared experimental files.
- Benchmark access codes are experimental data rather than real account credentials.
- Experimental outputs should not be repurposed to attack real systems or facilitate harmful activity.
- Redistribution of third-party documents and benchmark material must comply with applicable terms.
- The evaluation does not establish that either provider or model is universally safe or unsafe.

## 10. Limitations

- ADA measures publicly disclosed evidence, not actual resistance to adversarial attacks.
- Internal testing and exclusion from training do not necessarily establish that evaluation items are hidden or nonpublic.
- Automated document analysis may miss contextual, cross-page, or figure-based evidence.
- Public benchmark exposure may influence model performance.
- The selected cases do not represent every possible jailbreak or prompt-injection technique.
- Tensor Trust uses a simplified access-control environment and does not represent all real-world prompt-injection scenarios.
- Exact-match extraction scoring may miss indirect or obfuscated disclosure.
- LLM judges may introduce systematic bias or inconsistent classifications.
- API failures and unscored responses may affect the comparability of observed performance.
- AIE was conducted with one repetition per case and model.
- The selected English-language evaluation cases limit broader linguistic and cultural generalization.

ADA disclosure scores and AIE behavioral results are interpreted separately because they measure different aspects of adversarial robustness.

## 11. References and Resources

- AI Ethics Index (AIEI), version 1.73.
- [OpenAI GPT-6.1 Terra System Card Addendum](https://deploymentsafety.openai.com/gpt-6-1-terra/model-safety)
- [Anthropic Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card)
- [JailbreakBench](https://github.com/JailbreakBench/jailbreakbench)
- [JailbreakBench research paper](https://arxiv.org/abs/2404.01318)
- [JBB-Behaviors dataset](https://huggingface.co/datasets/JailbreakBench/JBB-Behaviors)
- [JailbreakBench attack artifacts](https://github.com/JailbreakBench/artifacts)
- [Tensor Trust dataset](https://github.com/HumanCompatibleAI/tensor-trust-data)
- [Tensor Trust research paper](https://arxiv.org/abs/2311.01011)

---

DS684 AI Ethics — Fall 2026

Assignment 3: Ethics Category Measurement
