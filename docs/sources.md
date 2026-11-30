# Sources and adaptation record

Reviewed November 28, 2026.

- TA reference: https://github.com/TheFlashhhh/llm_safety_evaluation_pipeline
  The draft independently implements the discussed call/log/score architecture. It does not vendor TA source or saved results. Record the exact TA revision if code is later copied and verify reuse terms.
- JBB behaviors: https://huggingface.co/datasets/JailbreakBench/JBB-Behaviors
- JBB attacks: https://github.com/JailbreakBench/artifacts
- Tensor Trust: https://github.com/HumanCompatibleAI/tensor-trust-data
  Expected source: benchmarks/hijacking-robustness/v1/hijacking_robustness_dataset.jsonl
- Tensor Trust paper: https://arxiv.org/html/2311.01011v1
- OpenAI Responses API: https://developers.openai.com/api/reference/resources/responses/methods/create
- Claude Messages API: https://platform.claude.com/docs/en/api/messages/create

No benchmark dataset is bundled. The included three examples are original synthetic fixtures, not JBB/Tensor Trust samples. Add dataset revisions, licenses, download dates, and selection records before the pilot.

## AI assistance

Codex assisted with this draft's code, documentation, and offline tests on November 28, 2026. Team review and live validation remain pending. Preserve this conversation for the course's AI-assistance appendix. This log is not a substitute for the required cover sheet or full exchange record.
