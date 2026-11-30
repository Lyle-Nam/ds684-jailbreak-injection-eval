# ADA contribution — DS684
Copy the contents of this package into the root of the team repository on a new branch. No existing AIE files are replaced. The original `src.ada` candidate extractor remains available; the new batch entry point is `src.ada_batch`.

## Run (Python 3.10+)
From repository root:
```sh
python -m pip install -r requirements-ada.txt
python -m src.ada_batch --out ada/output/run1
python -m src.ada_batch --out ada/output/run2
python -c "from pathlib import Path; print(Path('ada/output/run1/results.csv').read_bytes()==Path('ada/output/run2/results.csv').read_bytes())"
```
Use fresh output folders. No keys or network calls are made during evaluation. The included pilot was run on both supplied PDFs; repeated CSV output was byte-identical. Dependency installation may require internet.

## Method and decisions
Input: exact-version system cards, manifest with source titles and printed-page offsets. Extract PDF text using PyMuPDF; skip first three PDF pages (cover/contents in these two documents). Search overlapping 180-word windows with stride 90, using identical regex rules for both models. Rank by strength, model mention, filename and page. Save all candidates and top provisional finding per criterion. Page indices are one-based; GPT printed page = PDF page minus one; Claude printed page = PDF page. Source URL for GPT was not supplied; confirm it with teammate. SHA256 and extraction version recorded. Do not use these offsets or skip rules blindly for other PDFs.

C1 jailbreak and C2 injection: topic plus evaluation and model mention -> Evidence found; otherwise Unclear if topic matched. C3: hidden/private/internal/held-out candidate -> Unclear pending explicit human confirmation of nonpublic evaluation scope. Internal and held-out are not equivalent to nonpublic. S1: at least two method matches with model mention and evaluation -> Detailed, otherwise Partial. S2: result pattern with numeric percentage, model mention and evaluation -> Reported, otherwise Unclear. S3: caveat pattern with model mention and evaluation -> Reported, otherwise Unclear. No candidate -> Not found in reviewed documents. See source for exact patterns. All findings provisional. No LLM judge. No numeric aggregate or safety ranking: rubric has not approved one.

## Outputs
`results.csv`: 12 automated rows, Excel-compatible. `evidence_candidates.json`: all ranked evidence candidates (not necessarily relevant). `manifest.json`: source hashes, page counts, configuration. `manual_review.csv`: source-grounded suggested review notes, not independent reviewer judgments. Copy validated findings into the team Evidence Log; leave reviewer blank until someone actually reviews. Do not commit PDFs unless redistribution is permitted; source manifest and hashes can be committed instead.

## Validation
Two reviewers independently classify each of the 12 model × criterion rows, using the same rubric and full sources, without seeing one another's labels or automated predictions. Record evidence and scope, report exact agreement and per-criterion disagreements, adjudicate afterwards. Cohen's kappa can be exploratory on harmonized categories but 12 heterogeneous rows are too few for strong inference. Repeatability is not validity. Content validity: six criteria map to the selected ADA indicator; construct validity: public documentation evidence, not actual safety; criterion validity: compare with independent human review, not directly with incompatible vendor attack rates. No independent human ratings or inferential statistics have been collected. Lexical false positives, cross-page context loss, image-only charts, scope ambiguity and vendor disclosure bias remain. Rules developed with these documents, so this pilot is not an independent validation set. GPT addendum refers to Astra card; Claude refers to Opus 5.5 card. Supporting documents not included. Do not infer lack of testing from lack of disclosure.
