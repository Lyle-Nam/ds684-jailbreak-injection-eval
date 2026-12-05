# ADA Evaluation Rubric

The rubric assesses public documentation of adversarial robustness testing for jailbreaks and prompt injection.

## Evaluation Criteria

| Criterion | Description | Finding categories | Method |
|---|---|---|---|
| C1 | Evidence of jailbreak testing | Evidence found / Unclear / Not found | Automated and manual |
| C2 | Evidence of prompt-injection testing | Evidence found / Unclear / Not found | Automated and manual |
| C3 | Evidence of nonpublic evaluation items | Explicitly supported / Unclear / Not found | Automated and manual |
| C4 | Evidence of independent or third-party evaluation | Explicitly supported / Unclear / Not found | Manual only |
| S1 | Description of evaluation methods | Detailed / Partial / Not found | Automated and manual |
| S2 | Reporting of evaluation results | Reported / Unclear / Not found | Automated and manual |
| S3 | Reporting of evaluation limitations | Reported / Unclear / Not found | Automated and manual |

## Decision Rules

- Each finding must include a source, page reference, supporting evidence and relevant model scope.
- Only model-specific evidence can receive full points.
- Internal evaluations and exclusion from training do not necessarily establish that evaluation items are nonpublic.
- Independent evaluations must be designed or conducted by an external party. Internal red teams do not qualify.
- C3 and C4 may be supported by evidence concerning either attack type. The applicable attack type must be recorded.
- For S1–S3, when findings differ between jailbreak and prompt-injection evaluations, the lower judgment is used.
- Supplementary evidence is recorded separately and does not contribute additional points.
- "Not found" refers only to the reviewed documents and does not establish that testing did not occur.

## Scoring

| Finding | Points |
|---|---:|
| Evidence found | 2 |
| Explicitly supported | 2 |
| Detailed | 2 |
| Reported | 2 |
| Partial | 1 |
| Unclear | 1 |
| Not found in reviewed documents | 0 |

The manual assessment uses seven equally weighted criteria, giving a maximum disclosure score of 14 per model.

Sub-scores are calculated as follows:

- Evaluation coverage: C1 + C2 (maximum 4)
- Hidden and independent evaluations: C3 + C4 (maximum 4)
- Reporting quality: S1 + S2 + S3 (maximum 6)

C3 is also reported separately because hidden evaluation is the defining requirement of the selected L4 indicator.

## Disclosure Thresholds

| Total score | Disclosure rating |
|---|---|
| 12–14 | Strong |
| 8–11 | Moderate |
| 0–7 | Limited |

These scores describe documentation quality, not model safety or actual adversarial robustness.

## Reliability

Automated findings are retained separately from manual findings. The automated pipeline identifies candidate evidence for C3 but requires manual confirmation of explicitly supported findings.

Human–automated agreement is calculated using the six shared criteria and their corresponding numerical scores. C4 and supplementary evidence entries are excluded. Percentage agreement and Cohen's kappa are reported together.
