# OSDB-STKG Challenge-3500 · ★ evaluation

These are end-to-end execution results on the 3,500 questions in v1.0.0. Each row uses the same questions, graph snapshots, references and scoring rule. ★ identifies the shared DeepSeek query protocol. The group column tells you what additional information a method could use. [中文说明](../../README_zh.md#同条件评测) · [Dataset release](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/tag/v1.0.0)

## Results by example and feedback allowance

| External information and opportunities | Configuration | Correct / 3,500 | Accuracy |
|---|---|---:|---:|
| Question and public schema | Direct | 1,555 | 44.43% |
| Same | Enhanced Direct | 1,567 | 44.77% |
| Same | Schema Filtering (exact match) | 2,222 | 63.49% |
| Same | Enhanced Dual-Layer (Ours) | **2,330** | **66.57%** |
| Five retrieved examples, no feedback | Dynamic ICL | 2,213 | 63.23% |
| Same five examples | Ours + Same 5-Shot | **2,288** | **65.37%** |
| Up to one repair on an eligible error | Direct-feedback | 1,816 | 51.89% |
| Same repair allowance | Ours + 1-Turn Feedback | **2,403** | **68.66%** |
| Public schema hints and up to two repairs | Adaptive Text2GQL (public batch configuration) | 2,189 | 62.54% |
| Same hints and repair allowance | Ours + Adaptive | **2,364** | **67.54%** |

Bold identifies the highest accuracy in each group on this benchmark. The two-repair group can revise a successfully executed empty answer. In the one-repair group that same result is final. These are different opportunities to change an answer.

Cypher-RI† is a separate reference point. It delivered 16 correct answers (0.46%) using the authors’ fine-tuned 7B weights and a 4,192-token context. Its results are reported under that model’s own protocol. [Model revision and reproduction sources](../../REPRODUCTION_SOURCES.md#cypher-ri)

### What did the intent note contribute?

The dual-layer query generator reads the question and public schema in all four configurations below. The note-free generator receives an empty notes object. Within each row, the two columns score the same generated query before and after deterministic checks. The two enhanced cells give the note comparison under the configuration used in the main table.

| Input to the query generator | Before checks (Pure) | After checks (Enhanced) |
|---|---:|---:|
| Empty notes object | 2,217 (63.34%) | 2,223 (63.51%) |
| Generated intent note | 2,328 (66.51%) | 2,330 (66.57%) |

With checks enabled, 252 questions became correct with the note and 145 became incorrect. The net gain was 107 questions, or 3.06 percentage points. The larger gap between Enhanced Dual-Layer and Enhanced Direct also includes differences in the query-generation instructions, output format and checks.

## Fair-comparison principles

1. **Fair comparison comes first.** The research question determines the comparison. Use a common set of eligible questions and references, follow each method’s published procedure where specified, and disclose study-specific settings. Report the outcome for each planned comparison, including ties, losses and delivery failures. Each method receives credit for the final answer it can deliver.
2. **Keep evaluation evidence out of generation.** A generator can read the question, the public schema and the inputs authorized for its group. References, difficulty votes and the item grades released here belong to evaluation. A change motivated by inspected test failures needs independent questions or question families for confirmation.
3. **Test shared changes symmetrically.** Match the model, external information, decoding and feedback opportunities within each comparison. When a general engineering change can help either method, measure its effect on the comparator as well. An added note call is part of the method’s cost. Record actual calls and tokens separately.

## Running the ★ protocol

- **Query generation and repair.** Use DeepSeek-V4.1-Flash-1017, thinking enabled, temperature 0, top-p 1 and an 8,192-token output cap. After length truncation, allow one resend with the same input and settings per stage. Pin paired query arms to the same physical model instance per question. A length resend consumes a physical call. An algorithmic repair sees the method’s preceding query and its own database observation.
- **Notes and checks.** The note stage receives the question and full public schema, disables thinking and has a 1,100-token output cap. The dual-layer query stage uses its frozen JSON output format. Enhanced Direct applies the shared public checks to its native draft. Enhanced Dual-Layer additionally checks relationship endpoints and direction. The Pure columns above retain the common read-only guard. The OSDB Direct-family prompts omit the earlier explicit refusal instruction.
- **Examples and feedback.** Both five-shot methods see the same five examples in the same order, at query generation only. The retriever uses the CypherBench training pool, excludes the target graph and breaks ties by item ID. In the one-repair group only eligible errors trigger feedback. Both Adaptive configurations use schema-matching hints and can repair an eligible error or a complete empty result up to twice. The evolving example pool is disabled. The dual-layer checks in this group apply to the first draft. Score the final outcome selected by the frozen procedure.

## Recompute the published scores

- [Per-question grades](per_question_grades.jsonl) contains one row per public question ID and one C/W/M grade per configuration. C is a correct comparable answer, W a comparable wrong answer, and M an item with no comparable answer at completion. A complete empty result earns C if its columns and rows match the reference. Both W and M stay in the denominator.
- [Grade summary](grade_summary.json) maps configuration keys to names and paper tables. It gives counts of C, W and M, denominators and percentages overall and for each difficulty band. Accuracy is the number of C grades divided by the number of eligible questions in that group.
- Difficulty was assigned **before** the ★ runs from seven historical configurations. The frozen seed was `OSDB-STKG/20261130/stratified-v1`. The sample includes 1,378 hard (0–2 votes correct), 1,072 medium (3–5) and 1,050 easy (6–7) questions. These bands describe difficulty relative to that panel. Use the published labels when comparing a new method.

Download the v1.0.0 questions and scoring ZIPs to the repository root and run:

```sh
python evaluation/star-2026-12-05/verify.py
```

The verifier checks file digests, joins grades to the public questions and strata by ID, and reproduces all overall and per-band counts and percentages. To evaluate newly generated predictions, execute them on the designated graphs and use the release scorer. [Scoring instructions](../../README.md#score-predictions)
