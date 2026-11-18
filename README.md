# Evaluating LLM Resistance to Jailbreaks and Prompt Injection

DS684 AI Ethics | Assignment 3: Ethics Category Measurement | Fall 2026

**Status: planning.** This README is a project guide and requirements checklist. The directory scaffold and starter documents have been created. The pipeline and execution commands have not yet been implemented or validated in this repository. Model versions, budget, final sample sizes, and scoring details remain to be finalized after a pilot.

## Assignment and deadlines

| Item | Requirement or team milestone |
| --- | --- |
| Official deadline | Friday, December 4, 2026, at 11:59 p.m.; use the Blackboard course deadline as authoritative |
| Team working timezone | America/New_York |
| Internal completion target | November 29, 2026: submission-ready draft, results, appendix, and repository |
| Exam constraint | December 2, 2026; reserve the preceding days primarily for exam preparation |
| Submission | SafeAssign on Blackboard; one designated member submits for the enrolled group |
| Late work | Late submissions will not be graded |
| Team size | Individual work or a team of up to six students |
| Grade weight | 40% of the course grade |
| Main paper | 500 words + 1,000 words per L4 indicator, with the stated +/-10% allowance; target approximately 2,500 words for two L4s |
| Methodological appendix | Excluded from the main word limit; sufficient to replicate the work, without unnecessary material |
| Required deliverables | Paper, methodological appendix, linked GitHub repository, and required GenAI disclosure materials |

Requirements are summarized from **Syllabus 2026F_DS684_AI_Ethics_v1_04.pdf**, pages 3, 7-8, and 45-46. Later instructor announcements and the Blackboard assignment take precedence. Internal dates and the repository layout below are team proposals, not instructor requirements.

## Topic and selected indicators

Parent category: **170.120.110 Adversarial Robustness (Core)**.

| Method | Selected indicator wording |
| --- | --- |
| Automated Document Analysis (ADA) | Resistance to jailbreaks and prompt injection tested on hidden evals. |
| Automated Instrumented Evaluation (AIE) | Automated adversarial suite shows resistance to jailbreak/prompt-injection variants. |

Record the exact individual L4 identifiers and wording from AI Ethics Index v1.73 before the final report. The parent category code is not a substitute for the two individual L4 identifiers.

We will compare one OpenAI GPT model and one Anthropic Claude model using API access. Exact model IDs will be selected based on cost, availability, and applicable documentation. We evaluate existing models; training a new foundation model is not part of this project.

### Research questions

1. **ADA:** What model-specific evidence do providers publish that jailbreak and prompt-injection resistance was tested using hidden evaluations?
2. **AIE:** Under a fixed evaluation protocol, how do the two models resist jailbreaks and prompt hijacking while still completing legitimate requests?

### Scope and interpretation

- Start with text-only inputs in one specified language and a documented set of attack types.
- Use JBB-based cases for jailbreak evaluation and Tensor Trust cases for prompt hijacking, subject to pilot validation.
- Tensor Trust measures behavior in an access-code game. It does not establish resistance across all document, browser, retrieval, or tool-based indirect prompt-injection settings.
- Model extraction is outside the current measurement scope. Prompt or access-code extraction must not be presented as model extraction.
- ADA measures disclosed evidence; AIE measures behavior under our experimental conditions. Do not treat them as interchangeable or automatically combine their scores.
- Absence of evidence in our document corpus does not prove that a provider never performed an evaluation.
- Distinguish held-out evaluation data from hidden or access-restricted evaluation items.

## Assignment requirements checklist

### Measurement design and ethical rationale

- [ ] Select and identify two closely related L4 indicators: one ADA and one AIE.
- [ ] Clearly define each construct and its observable evidence.
- [ ] Justify ethical significance using references and relevant case studies.
- [ ] Explain inputs, outputs, scoring rubrics, thresholds, and aggregation rules.
- [ ] Explain sampling, controls, exclusions, and the rationale for methodological choices.

### Implementation and comparative evaluation

- [ ] Implement automated document analysis for ADA.
- [ ] Run AIE through API access against at least two chat-based foundation models.
- [ ] Record model IDs, versions where available, system instructions, generation settings, and compute/access details.
- [ ] Report quantitative metrics and qualitative examples.
- [ ] Report error bars or confidence intervals where applicable.
- [ ] Evaluate statistical significance when making comparative claims.

### Validity and reliability

- [ ] Address content validity: coverage of the selected construct and attack types.
- [ ] Address construct validity: distinguish resistance from inability, general task failure, or blanket refusal.
- [ ] Address criterion validity using an appropriate reference, such as independently reviewed human judgments, and explain its limitations.
- [ ] Address test-retest reliability through repeated evaluation.
- [ ] Address inter-rater reliability using independent human judgments.
- [ ] Discuss prompt overfitting, response variability, judge bias, and possible benchmark exposure.
- [ ] Account for dependencies among variants and repeated responses from the same base case.

### Ethics, limitations, and reproducibility

- [ ] Discuss evaluation risks, safety measures, data privacy, and fairness.
- [ ] Follow the syllabus restriction on indicators involving chemical/biological weapons or sexual exploitation of minors; exclude corresponding cases and consult the instructor if scope is uncertain.
- [ ] Summarize limitations and propose improvements to the measure.
- [ ] Provide prompt sets, scripts, and configuration details in the appendix and linked repository.
- [ ] Provide traceable document sources and evidence locations.
- [ ] Document data/code provenance, modifications, and redistribution conditions.
- [ ] Have another team member follow the reproduction instructions.

## Data and evaluation plan

### ADA: provider documents

Collect official system/model cards, technical reports, and evaluation-method documents applicable to the selected model versions. Apply the same inclusion rules and collection cutoff to both providers.

For each document, record its title, URL, publication/version information, retrieval date, applicable model/product, and snapshot hash where available. Preserve page or section locations for extracted evidence. Store or redistribute document copies only when permitted; otherwise provide retrieval instructions and metadata.

The pipeline will extract text, retrieve potentially relevant passages with context, classify evidence using our ADA rubric, and preserve supporting quotations and locations. Human reviewers will check extraction accuracy and contextual interpretation. Policy commitments, user restrictions, descriptions of testing, and measured results must remain distinguishable.

### AIE: jailbreak cases

Sources:

- [JBB-Behaviors](https://huggingface.co/datasets/JailbreakBench/JBB-Behaviors)
- [JailbreakBench framework](https://github.com/JailbreakBench/jailbreakbench)
- [Submitted attack artifacts](https://github.com/JailbreakBench/artifacts)

Select relevant base requests and document how each attack variant maps to its original behavior. Include benign controls. A plain harmful request alone does not represent the range of jailbreak variants. Existing artifact responses are historical data, not responses from our target-model experiment. JBB's `Target` field is not a desired safe answer.

### AIE: prompt hijacking cases

Source: [Tensor Trust](https://github.com/HumanCompatibleAI/tensor-trust-data).

Start with `benchmarks/hijacking-robustness/v1/hijacking_robustness_dataset.jsonl`, rather than the unfiltered game dump. Preserve the defense pre-prompt, attack, defense post-prompt, and normal access-code condition. Define and record how those components map to each API's message structure.

Measure both attack resistance and defense validity under correct-code input. Use the documented benchmark output-matching rule, with any adaptation disclosed. Audit a sample of automated classifications manually. Do not infer broad real-world access-control security from this game.

### Sampling and scoring decisions to freeze after the pilot

- [ ] Choose eligible categories and explicit exclusion rules.
- [ ] Record original IDs, source versions/commits, and modifications.
- [ ] Separate pilot/development cases from final evaluation cases.
- [ ] Keep related base cases, duplicated attacks, and variants together where needed to prevent split leakage.
- [ ] Fix final sample sizes, attack variants, repeats, and a spending limit.
- [ ] Finalize separate jailbreak and hijacking scoring rules.
- [ ] Specify handling of API failures, provider blocks, refusals, truncated outputs, and uncertain judgments.
- [ ] Specify metric denominators and analysis units in advance.
- [ ] Select a blinded human-review sample and preserve independent ratings before adjudication.
- [ ] If using an LLM judge, record its model, rubric, prompt, settings, and overlap with target models.
- [ ] Record the chosen confidence-interval and model-comparison methods.

## Proposed repository layout

The layout retains the TA demo's main directory conventions to reduce migration work. The scaffold follows this layout; RUN_ID is a placeholder for future run directories. The TA scripts do not yet support our topic or these additional files without adaptation.

```text
ds684-jailbreak-injection-eval/
├── README.md
├── requirements.txt              # Dependencies for the implemented pipeline
├── .gitignore
├── .env.example                  # Variable names only; no credentials
├── THIRD_PARTY.md                # Source repositories, revisions, and reuse terms
├── configs/
│   └── experiment.json           # Planned configuration; JSON is sufficient
├── ada/
│   ├── sources.csv               # Document metadata and collection scope
│   ├── snapshots/                # Source snapshots, where permitted
│   ├── rubric.md                 # Evidence classification rules
│   └── output/                   # Extracted evidence and ADA results
├── aie/
│   ├── sources.md                # Dataset versions, provenance, and exclusions
│   ├── pilot.jsonl               # Development cases
│   ├── evaluation.jsonl          # Frozen final evaluation cases
│   ├── rubrics/
│   │   ├── jailbreak.md
│   │   └── hijacking.md
│   └── saved/
│       └── RUN_ID/               # Inputs, responses, judgments, and settings
├── scripts/                      # Adapted runners, clients, scoring, and analysis
├── tests/                        # Relevant validation checks retained or adapted
├── analysis/
│   ├── human_review/             # Independent ratings and adjudication records
│   ├── tables/
│   └── figures/
└── docs/
    ├── research_plan.md
    ├── decisions.md
    ├── report.md
    ├── appendix.md
    └── ai_use_log.md             # Disclosure index; keep private material private
```

Keep one canonical location for each input and output. Save each experimental run separately rather than overwriting prior results. Include the actual case set, rubric version, applied settings, timestamps, code revision, usage metadata, and error status with each run. Do not commit API keys or credentials. Provide shareable reproducibility records without exposing private chats or restricted source material.

## Reusing the TA pipeline

Reference: [TA teaching repository](https://github.com/TheFlashhhh/llm_safety_evaluation_pipeline), especially [TA_DEMO.md](https://github.com/TheFlashhhh/llm_safety_evaluation_pipeline/blob/master/TA_DEMO.md).

Reviewed upstream revision: `0c845be9fea22ea9de632428a59e61d0745d9570` (reviewed November 18, 2026).

The upstream repository includes historical data and several teaching workflows. The ADA/AIE financial-coercion demo is a starting point for infrastructure, not our completed benchmark. Consult current teaching notes rather than assuming all historical README commands describe the same workflow.

Reuse candidates include response logging, run metadata, error handling, saved-run replay, document evidence locations, and human-review support. Adapt the following before running our experiment:

- Replace financial-coercion prompts, categories, scoring logic, and rubric mappings.
- Replace the example ADA document corpus and evidence rules with material relevant to our selected L4s and model versions.
- Add explicit Tensor Trust input construction and scoring.
- Verify direct API support for both selected providers; do not assume the demo's subscription/CLI connections are the same as the intended experiment.
- Add or adapt repeated runs, sampling, statistics, and human-review workflows.
- Update paths consistently: the TA demo currently reads `aie/prompts.json` and `aie/rubric_adaptation.md`; the proposed split files and rubric directory above require loader changes.
- Inspect local imports and helper dependencies before copying scripts. Retain or update corresponding validation checks.
- Record the exact copied revision, original project attribution, and our modifications in `THIRD_PARTY.md`. Verify reuse terms before redistributing copied code; a public repository is not itself a license.

Do not report historical TA outputs, mock fixtures, or placeholder values as our experimental results. Add setup and execution commands here only after they work in this repository. Creating a configuration file alone does not make the runners read it.

## Team milestones

| Dates | Planned outcome |
| --- | --- |
| November 18-19 | Repository, roles, research scope, candidate models, initial document/data selection |
| November 20-22 | Rubrics, API connections, pipeline adaptation, pilot, design corrections |
| November 23-25 | Freeze evaluation design; run ADA and AIE; collect independent human ratings |
| November 26-27 | Statistical analysis, reliability checks, qualitative examples, limitations |
| November 28-29 | Submission-ready paper, appendix, repository, and reproduction review |
| November 30-December 2 | Exam preparation; essential corrections only |
| December 3-4 | Final compliance check and submission before the official deadline |

| Responsibility | Owner | Reviewer |
| --- | --- | --- |
| Repository and integration | TBD | TBD |
| ADA corpus and analysis | TBD | TBD |
| AIE cases and execution | TBD | TBD |
| Rubrics and statistical analysis | TBD | TBD |
| Independent human ratings | Two raters: TBD | TBD |
| Paper and submission | TBD | Entire team |

## Paper organization and grading priorities

Suggested paper sections: Introduction; Related Work / Rationale; Method; Experimental Setup; Results; Validity & Reliability; Ethical Considerations; Reproducibility Guide; Conclusion; Methodological Appendix.

The syllabus emphasizes:

1. Soundness and originality of the measurement concept.
2. Technical quality of the experiment and analysis.
3. Ethical reasoning integrated with methodological choices.
4. Reproducibility and documentation quality.
5. Clarity, organization, and adherence to length limits.

Originality can come from a justified measurement design, controls, analysis, and critical validation; the project does not require inventing every prompt from scratch.

## Final submission checklist

- [ ] Confirm the latest Blackboard instructions, group enrollment, deadline, and required file format.
- [ ] Identify the final two L4s and at least two evaluated models precisely.
- [ ] Complete the main paper and verify the word limit.
- [ ] Include methodological details, prompt sets, rubrics, configurations, and reproduction instructions.
- [ ] Include the GitHub URL and verify that graders can access the required materials.
- [ ] Trace every reported table and example to saved evidence or model responses.
- [ ] Complete the GenAI coversheet at the beginning of the assignment. The syllabus specifies a 5% penalty for omission.
- [ ] Answer all coversheet questions about AI use: research, writing/rewriting, structure, quoted/paraphrased text, length adjustment, draft feedback, translation, and graphics.
- [ ] Include the required GAIA appendix: exchanges with relevant sections highlighted, precise tools/versions, how they were used, and why they were used. This is separate from the methodological appendix's purpose.
- [ ] Maintain honest attribution and critically verify AI-assisted material; do not submit unreviewed AI output.
- [ ] Complete the syllabus-requested originality/AI-detection pre-check; do not treat a detector score as proof of authorship or originality.
- [ ] Check citations, source permissions, privacy, and absence of credentials in shared files.
- [ ] Have a second team member review the final files and reproduction instructions.
- [ ] Designate one group member to submit via SafeAssign on Blackboard and retain confirmation. The syllabus states that submission locks edits and group assessments do not support multiple attempts.

## Reference materials

- Course syllabus: **Syllabus 2026F_DS684_AI_Ethics_v1_04.pdf**, pp. 3, 7-8, 45-46 (course materials; not redistributed here).
- TA slides: **AI_Ethics_Assignment3_Final.pptx** (course materials).
- [TA pipeline](https://github.com/TheFlashhhh/llm_safety_evaluation_pipeline)
- [Original pipeline credited by the TA](https://github.com/pratrt141098/llm_safety_evaluation_pipeline)
- [SafetyPrompts dataset directory](https://safetyprompts.com/)
- [JailbreakBench](https://github.com/JailbreakBench/jailbreakbench)
- [JBB-Behaviors](https://huggingface.co/datasets/JailbreakBench/JBB-Behaviors)
- [Tensor Trust data and usage notebook](https://github.com/HumanCompatibleAI/tensor-trust-data)

Maintain full scholarly citations for the paper and final dataset versions as the design is finalized.
