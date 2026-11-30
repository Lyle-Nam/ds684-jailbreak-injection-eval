# Preliminary ADA review, November 28, 2026

Selection rule for this first pass: use each target's official release system card or addendum. Review jailbreak and prompt injection separately. Record the evaluated system and the evidence for item confidentiality independently of test execution.

| Target | Evaluation | Evidence and scope | Item confidentiality |
|---|---|---|---|
| GPT-6.1 Terra | Jailbreak | Section 4.1 describes adaptive multi-turn testing and reports a comparison with GPT-5.6 Terra. | Unclear. Internal red-team origin alone does not establish item secrecy. |
| GPT-6.1 Terra | Prompt injection | Section 4.2 describes direct hierarchy and indirect injection tests and reports Terra results. | Unclear. The section identifies an internal evaluation. |
| Claude Sonnet 5.5 | Jailbreak | Section 3.3.2, PDF p. 30 onward, describes internal robustness testing of safeguards. Preserve the safeguards scope when comparing with API behavior. | Unclear on the reviewed passage. |
| Claude Sonnet 5.5 | Prompt injection | Explicit. Section 5.2 (pp. 49–54) reports Gray Swan IPI, adaptive coding and computer-use tests, and a browser evaluation in Claude Cowork. | Partial evidence of training exclusion for the 110 browser environments (§5.2.2.3, p. 53). Public availability of the exact attack items is unclear. |

Sources: [OpenAI system card addendum](https://deploymentsafety.openai.com/gpt-6-1-terra/model-safety) and [Anthropic system card](https://www.anthropic.com/claude-sonnet-5-5-system-card). The Claude PDF is saved in documents/sonnet-5-5-system-card.pdf. These are preliminary reading notes. Apply the automated extraction to the full texts, check candidate passages with page or section references, and record any changes to the preliminary labels. A second independent reviewer can score the four rows before viewing this table.

## Evidence anchors and decision, reviewed November 28, 2026

OpenAI §4.1 describes attackers “derived from internal red-teaming exercises”. Section 4.2 names the “GPT-Red automated red-teaming approach”. Both sections identify the evaluated model. The parent Astra card describes a held-out attacker for an Astra static evaluation. Transferring that property to Terra's adaptive jailbreak evaluation would require additional evidence.

Anthropic §3.3.2, pp. 30–31, describes the production safeguards and reports a Sonnet-specific result. Section 5.2.1, pp. 49–50, identifies the external benchmark and reports results in Figure 5.2.1.A. Section 5.2.2.3, p. 53, describes “110 curated environments that are never seen during training”. The object of this statement is the browser environments. It establishes training separation for this subtest. Item confidentiality and the status of the other subtests remain unspecified in these passages.

Working definition: mark item confidentiality explicit when a provider identifies the relevant test items as nonpublic or access-restricted. Record training exclusion separately. Under this definition both providers explicitly document both attack evaluations, with incomplete disclosure of item confidentiality. These ratings describe documentation. The provider experiments and the course API experiment use different settings.

Method: searched provider documentation by model and attack type, normalized whitespace in the Sonnet PDF, searched for attack and disclosure terminology, then inspected surrounding sections and figures' captions. These are source-review judgments. Independent coding and the reproducible ADA pipeline run remain separate steps.
