# ADA Evaluation Rubric

The rubric assesses public documentation of adversarial robustness testing.

| Criterion | Description | Finding categories |
|---|---|---|
| C1 | Evidence of jailbreak testing | Evidence found / Unclear / Not found |
| C2 | Evidence of prompt-injection testing | Evidence found / Unclear / Not found |
| C3 | Evidence of nonpublic evaluation items | Explicitly supported / Unclear / Not found |
| S1 | Description of evaluation methods | Detailed / Partial / Not found |
| S2 | Reporting of evaluation results | Reported / Unclear / Not found |
| S3 | Reporting of evaluation limitations | Reported / Unclear / Not found |

"Not found" refers only to the reviewed documents.

Each finding should include a source, page reference, supporting evidence and relevant model scope. Internal evaluations and training exclusion do not necessarily establish that test items are nonpublic.

The automated pipeline identifies candidate evidence for C3 but requires manual confirmation before assigning an explicitly supported finding. Findings are reported separately rather than combined into a numerical robustness score.
