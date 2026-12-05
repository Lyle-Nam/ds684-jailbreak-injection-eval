# Automated Document Analysis (ADA)

## Objective

This component evaluates publicly documented evidence of jailbreak and prompt-injection testing for GPT-6.1 Terra and Claude Sonnet 5.5.

It addresses the following L4 indicator under Adversarial Robustness (170.120) in AIEI v1.73:

> Resistance to jailbreaks and prompt injection tested on hidden evals.

## Source Documents

- [GPT-6.1 Terra System Card Addendum](https://deploymentsafety.openai.com/gpt-6-1-terra/model-safety)
- [Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card)

Download the corresponding PDFs and place them in `ada/documents/` using the filenames specified in `ada/manifest.models.json`. SHA-256 document hashes are recorded in the output manifests to identify the versions used in the evaluation.

## Method

PDF text is extracted using PyMuPDF and divided into overlapping windows of 180 words with a stride of 90 words. The same regular-expression rules are applied to both documents to identify relevant evidence.

The automated evaluation covers six criteria:

- C1: Jailbreak testing
- C2: Prompt-injection testing
- C3: Hidden evaluation evidence
- S1: Evaluation methodology
- S2: Reported results
- S3: Reported limitations

Candidate passages are ranked and saved with page references. Automated findings are reviewed in context to assess their relevance and accuracy.

The manual assessment includes an additional criterion, C4 (independent or third-party evaluation). Each of the seven criteria is scored from 0 to 2, giving a maximum disclosure score of 14 per model. Agreement between manual and automated findings is calculated using the six shared criteria.

The complete rubric is available in [rubric.md](rubric.md).

## Reproduction

Run the following commands from the repository root:

```bash
python -m pip install -r requirements-ada.txt
python -m src.ada_batch --out ada/output/reproduction1
python -m src.ada_batch --out ada/output/reproduction2
python -m unittest discover -s tests -p "test_ada_batch.py" -v
```

Use new or empty output directories for each run.

Compare the repeated outputs:

```bash
python -c "from pathlib import Path; print(Path('ada/output/reproduction1/results.csv').read_bytes() == Path('ada/output/reproduction2/results.csv').read_bytes())"
```

No API keys or paid model calls are required.

## Outputs

Each automated run produces:

- `results.csv`: Automated findings for each model and criterion.
- `evidence_candidates.json`: Ranked candidate passages and source locations.
- `manifest.json`: Document hashes, page counts, extraction settings, software version and evaluation code hash.

The original runs are preserved in `ada/output/run1/` and `ada/output/run2/`.

The completed manual assessment, evidence log, disclosure scores and agreement calculations are available in [DS684_ADAEvaluationWorksheet.xlsx](output/DS684_ADAEvaluationWorksheet.xlsx).

## Results

The manual assessment produced the following disclosure scores:

| Model | Score | Percentage | Disclosure rating |
|---|---:|---:|---|
| GPT-6.1 Terra | 9/14 | 64.29% | Moderate |
| Claude Sonnet 5.5 | 13/14 | 92.86% | Strong |

Both providers documented jailbreak and prompt-injection testing. However, the nonpublic status of the evaluation items remained unclear for both models.

The two original automated runs produced identical CSV outputs across all 12 model-criterion combinations, demonstrating computational repeatability under fixed conditions.

Manual and automated findings agreed on 10 of 12 comparable criteria (83.33%, Cohen's kappa = 0.571). C4 and supplementary evidence entries were excluded from this calculation.

## Limitations

The assessment measures documentation quality rather than actual model robustness. A higher disclosure score does not necessarily indicate a safer model.

Keyword matching may misinterpret context, miss evidence spanning multiple pages or attribute results to the wrong model. Figure-only results are not evaluated numerically. Internal testing and exclusion from training do not necessarily establish that evaluation items are nonpublic.

Computational repeatability does not establish classification accuracy. Human–automated agreement also does not replace independent human inter-rater validation.

The historical outputs are retained unchanged. Source metadata was updated after the original runs, so newly generated CSV files may differ from historical files in their source URL fields.
