# OSDB-STKG 2023 Challenge-3500

English · [简体中文](README_zh.md)

Challenge-3500 is a Text-to-Cypher benchmark for querying activity and references across open-source software repositories. Each of its 3,500 English questions identifies a frozen graph and a public schema. A prediction is scored by executing its query and comparing the returned answer with the frozen reference.

## ★ Results on Challenge-3500

Each percentage below is the share of the same 3,500 questions answered correctly. Compare methods within a row, where they have the same access to examples and execution feedback.

| Examples and feedback available | Comparison method | Enhanced Dual-Layer |
|---|---|---:|
| No examples or feedback | Enhanced Direct 44.77%, Schema Filtering 63.49% | **66.57%** |
| Same five retrieved examples | Dynamic ICL 63.23% | **65.37%** |
| One repair after an eligible error | Direct-feedback 51.89% | **68.66%** |
| Same public schema hints and up to two repairs | Adaptive Text2GQL 62.54% | **67.54%** |

Enabling the intent note in the enhanced pipeline raised its score from 2,223 to 2,330 correct answers. On the same questions, 252 changed from incorrect to correct and 145 changed from correct to incorrect. [All ten ★ configurations, three additional ablations and per-question grades](evaluation/star-2026-12-05/README.md)

### Fair-comparison principles

1. **Use a common denominator.** Fix the questions, graph snapshots and references before comparison. Count every eligible question, including execution failures. A complete empty result earns credit when it matches the reference. Report wins, ties, losses and gaps in coverage.
2. **Keep evaluation evidence out of generation.** Reserve reference answers, historical difficulty votes and per-question grades for evaluation. Test changes inspired by inspected errors on independent questions or question families.
3. **Match external information and opportunities.** Both methods receive the same ordered examples or the same feedback allowance. Each sees its own execution result. Test shared engineering changes on both sides and report the actual calls and tokens each method uses.

## Downloads

| Download | Contents | When to use it |
|---|---|---|
| [OSDB_STKG_3500_QUESTIONS.zip](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/download/v1.0.0/OSDB_STKG_3500_QUESTIONS.zip) | 3,500 English questions, schemas and graph source manifests | Generate predictions. Join each question to its public schema by `schema_sha256` and to its graph by `graph`. |
| [OSDB_STKG_3500_SCORING.zip](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/download/v1.0.0/OSDB_STKG_3500_SCORING.zip) | Reference queries, parameters, expected columns and rows, difficulty labels, and `score.py` | Evaluate completed predictions by question `id`. Keep this archive outside the model input. |
| [OSDB_STKG_REFERENCE_LAYER.zip](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/download/v1.0.0/OSDB_STKG_REFERENCE_LAYER.zip) | 264 CSV files of aggregated reference relationships | Rebuild the 264 single-repository graphs that use this derived layer. Supply the ZIP directly to the importer. |

Download the three archives into the repository directory. Verify them with `sha256sum -c SHA256SUMS`. Graph reconstruction also uses the [2023 source data on Zenodo](https://doi.org/10.5281/zenodo.18817348).

## Rebuild a graph and check a reference answer

1. Extract the Zenodo archive and set `RAW` to the directory containing `repos_GH_CoRE`.
2. With Python 3.10 or later, run `python -m pip install -r requirements.txt`.
3. Start an empty Neo4j database using the command below. Wait for its HTTP service, then run one of the three examples. Each example checks the column names and ordered result rows against one reference answer.

```sh
docker run -d --rm --name osdb-challenge-test -p 127.0.0.1:7474:7474 -e NEO4J_AUTH=none neo4j:5.26.32
```

**Single repository with event relationships**

```sh
python build_graph.py --raw "$RAW" --questions OSDB_STKG_3500_QUESTIONS.zip --scoring OSDB_STKG_3500_SCORING.zip --supplement OSDB_STKG_REFERENCE_LAYER.zip --graph osdb-source-01419be05d066113af8b863a85b44860fb160c75fe5386d8a5a4270dc0d56362 --verify-id osdb:02942e95c1a17bf74dccd35d1539805fd5b80e98ffad789aa793a98ea3326ee3
```

**Single repository with aggregated reference relationships**

```sh
python build_graph.py --raw "$RAW" --questions OSDB_STKG_3500_QUESTIONS.zip --scoring OSDB_STKG_3500_SCORING.zip --supplement OSDB_STKG_REFERENCE_LAYER.zip --graph osdb-source-d1e25b7cca58835e3444d56b5eef9f6e22d64337b53963f48be3bcf8bb03d649 --verify-id osdb:cc175fcc6539e202630fece1f91d13e908443a79cad5ca52bb7aca5dbbdd6496
```

**Cross-repository graph**

```sh
python build_graph.py --raw "$RAW" --questions OSDB_STKG_3500_QUESTIONS.zip --scoring OSDB_STKG_3500_SCORING.zip --supplement OSDB_STKG_REFERENCE_LAYER.zip --graph osdb-pair-a6d27ae919935c79 --verify-id osdb-pair:afef19adaad4281dd5f5c3b0a101a54df1b7fd01552fe10dc826065b1f843f00
```

Each graph needs a fresh database. To switch examples, run `docker stop osdb-challenge-test` and repeat the Docker command. To use an existing empty instance, specify its HTTP address with `--url` and supply credentials through `NEO4J_USER` and `NEO4J_PASSWORD`. The importer targets the `neo4j` database.

The benchmark covers 696 graphs and 586 distinct public schemas. Single-repository graphs include typed graph elements and source records. The three cross-repository graphs link source records through repository and entity identifiers. To verify another question, replace both `--graph` and `--verify-id` with the corresponding values from `questions.jsonl`.

## Score predictions

Write one JSON object per question in `predictions.jsonl`, with `id`, `status`, `complete`, `columns` and `rows`. The scorer requires all 3,500 unique question IDs. A complete execution earns one point when both its columns and ordered rows match the reference. All other outcomes contribute zero.

```sh
unzip -q OSDB_STKG_3500_SCORING.zip -d scoring
python scoring/score.py predictions.jsonl scoring/references.jsonl
```

## Sampling and interpretation

Difficulty is empirical. At dataset construction, seven historical method configurations voted through their end-to-end outcomes. Totals of 0–2, 3–5 and 6–7 correct votes define the hard, medium and easy bands. The frozen sample contains 1,378 hard, 1,072 medium and 1,050 easy questions. The ★ results are subsequent measurements on that sample. Reuse the published bands for new runs. Report these proportions when comparing methods that contributed to the strata. Some historical questions overlap with the earlier OSDB-STKG evaluation.

## Attribution and licenses

When citing the benchmark, include [Challenge-3500 v1.0.0](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/tag/v1.0.0) and its source, [*GitHub OSDB Social-Technical Network Reference Relationship Dataset 2023*, v1.0](https://doi.org/10.5281/zenodo.18817348). This release adds questions, reference queries and results, difficulty strata, and the derived reference layer. The benchmark data use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The new importer and scorer use the [MIT License](LICENSE). The reused projection and import components retain [Apache-2.0](LICENSE-APACHE-2.0).

[Reproduction sources and method references (Chinese)](REPRODUCTION_SOURCES.md) · [Companion RefQ project](https://github.com/birdflyi/OSDB_RefQ)
