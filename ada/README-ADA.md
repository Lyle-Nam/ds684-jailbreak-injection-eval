# Automated Document Analysis (ADA)

## Objective

This component evaluates publicly documented evidence of jailbreak and prompt-injection testing for GPT-6.1 Terra and Claude Sonnet 5.5. It addresses the ADA indicator under Adversarial Robustness in AIEI v1.73.

## Source Documents

- [GPT-6.1 Terra System Card Addendum](https://deploymentsafety.openai.com/gpt-6-1-terra/model-safety)
- [Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card)

Download the corresponding PDFs and place them in `ada/documents/` using the filenames specified in `ada/manifest.models.json`. Document hashes are recorded in the output manifests.

## Method

PDF text is extracted using PyMuPDF and divided into overlapping windows of 180 words with a stride of 90 words. The same regular-expression rules are applied to both documents to identify and classify relevant evidence.

The evaluation covers six criteria:

- C1: Jailbreak testing
- C2: Prompt-injection testing
- C3: Hidden evaluation evidence
- S1: Evaluation methodology
- S2: Reported results
- S3: Reported limitations

Candidate passages are ranked and saved with page references. Automated classifications are provisional and require contextual review.

## Reproduction

Run the following commands from the repository root using Python 3.10 or later:

```bash
python -m pip install -r requirements-ada.txt
python -m src.ada_batch --out ada/output/reproduction1
python -m src.ada_batch --out ada/output/reproduction2
python -m unittest discover -s tests -p "test_ada_batch.py" -v
```

Compare the repeated outputs:

```bash
python -c "from pathlib import Path; print(Path('ada/output/reproduction1/results.csv').read_bytes() == Path('ada/output/reproduction2/results.csv').read_bytes())"
```

No API keys or paid model calls are required.

## Outputs

- `results.csv`: Automated findings for each model and criterion.
- `evidence_candidates.json`: Ranked candidate passages and source locations.
- `manifest.json`: Document hashes, page counts, extraction settings and software version.

The original runs are preserved in `ada/output/run1/` and `ada/output/run2/`.

## Results and Limitations

The two original runs produced identical classifications across all 12 model-criterion combinations. Both documents contained evidence of jailbreak and prompt-injection testing, but the nonpublic status of the evaluation items remained unclear.

The method measures documented evidence rather than actual model robustness. Keyword matching may misinterpret context or attribute results to the wrong model. Figure-only results and evidence spanning multiple pages may also be missed. Computational repeatability does not establish the accuracy of automated classifications.
