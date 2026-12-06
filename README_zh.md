# OSDB-STKG 2023 Challenge-3500

[English](README.md) · 简体中文

3,500 道英文图查询题覆盖 696 张冻结图。题面提供问句、图标识和公开 schema。评分包单独提供参考查询、参数、期望结果和分层。难、中、易分别为 1,378、1,072、1,050 题。

## 同条件评测

在零示例、零反馈下，增强双层答对 **2,330/3,500（66.57%）**，增强 Direct 答对 **1,567（44.77%）**，Schema Filtering 答对 **2,222（63.49%）**。若要单独看意图笔记的作用，应比较同一生成配置下的去笔记版 **2,223（63.51%）**。加入笔记后，252 题由错转对，145 题由对转错，净增 107 题。完整结果覆盖十个主表配置和三个额外消融，可按公开题号复算。[成绩表、逐题数据与校验方法](evaluation/star-2026-12-05/README.md)

本评测采用三条约定：

1. **公平对照优先。** 按研究问题预先选定比较范围，报告领先、持平、落后与无法测定的情形。题目与参考答案的合格性决定共同分母。每种方法都要在自己的预算内交付正确答案。执行失败或未交付的题留在分母里，完整空集按参考答案正常判分。
2. **零泄题。** 生成时可以使用原问和公开 schema，以及所在组明确允许的示例或执行反馈。参考答案、难度票和本次公布的逐题成绩只供评测与分析；用已审阅的错题启发改动，应在独立题目上再验证。
3. **对称比较。** 同组双方拿到相同的外部信息和纠错机会。五示例组共享示例及顺序，反馈组各自只看到本方法先前的查询与执行观测。跨方法适用的改动设置对应对照，额外的笔记调用和实际 token 开销分开核算。

## 下载 v1.0.0

| 下载 | 内容 | 何时使用 |
|---|---|---|
| [OSDB_STKG_3500_QUESTIONS.zip](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/download/v1.0.0/OSDB_STKG_3500_QUESTIONS.zip) | 3,500 道英文题、公开模式及图来源清单 | 生成预测时，用 schema_sha256 找到该题的模式，用 graph 定位图。 |
| [OSDB_STKG_3500_SCORING.zip](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/download/v1.0.0/OSDB_STKG_3500_SCORING.zip) | 参考查询、参数、预期列与行、难度标签及 score.py | 预测完成后按题号评分。生成阶段只给模型题面与公开模式。 |
| [OSDB_STKG_REFERENCE_LAYER.zip](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/download/v1.0.0/OSDB_STKG_REFERENCE_LAYER.zip) | 264 份引用关系聚合 CSV | 重建使用该派生层的 264 张单仓库图。可将 ZIP 直接传入建图程序。 |

三个附件的 SHA-256 见[校验清单](SHA256SUMS)。

## 从原始数据重建一张图

1. 从[项目发布页](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/tag/v1.0.0)取得三个发布包，在本目录运行 `sha256sum -c SHA256SUMS`。从 [Zenodo v1.0](https://doi.org/10.5281/zenodo.18817348) 下载并解压原始数据，将环境变量 `RAW` 指向含有 `repos_GH_CoRE` 子目录的路径。
2. 使用 Python 3.10 或更新版本，运行 `python -m pip install -r requirements.txt`。题面、评分及参考关系层三个 ZIP 均可直接读取。
3. 为每张图准备独立的空 Neo4j 数据库。下面的命令在本地启动一个临时实例。等待 HTTP 服务就绪，再选下方一个示例。运行另一个示例前，先停止该临时容器，再启动一个新容器。

```sh
docker run -d --rm --name osdb-challenge-test -p 127.0.0.1:7474:7474 -e NEO4J_AUTH=none neo4j:5.26.32
```

已有实例可通过 `--url` 指定 HTTP 地址，并通过 `NEO4J_USER` 和 `NEO4J_PASSWORD` 提供凭据。目标库为 neo4j。导入若中断，请换一个空库重新开始。

**事件关系单仓库**

```sh
python build_graph.py --raw "$RAW" --questions OSDB_STKG_3500_QUESTIONS.zip --scoring OSDB_STKG_3500_SCORING.zip --supplement OSDB_STKG_REFERENCE_LAYER.zip --graph osdb-source-01419be05d066113af8b863a85b44860fb160c75fe5386d8a5a4270dc0d56362 --verify-id osdb:02942e95c1a17bf74dccd35d1539805fd5b80e98ffad789aa793a98ea3326ee3
```

**引用关系单仓库**

```sh
python build_graph.py --raw "$RAW" --questions OSDB_STKG_3500_QUESTIONS.zip --scoring OSDB_STKG_3500_SCORING.zip --supplement OSDB_STKG_REFERENCE_LAYER.zip --graph osdb-source-d1e25b7cca58835e3444d56b5eef9f6e22d64337b53963f48be3bcf8bb03d649 --verify-id osdb:cc175fcc6539e202630fece1f91d13e908443a79cad5ca52bb7aca5dbbdd6496
```

**跨仓库**

```sh
python build_graph.py --raw "$RAW" --questions OSDB_STKG_3500_QUESTIONS.zip --scoring OSDB_STKG_3500_SCORING.zip --supplement OSDB_STKG_REFERENCE_LAYER.zip --graph osdb-pair-a6d27ae919935c79 --verify-id osdb-pair:afef19adaad4281dd5f5c3b0a101a54df1b7fd01552fe10dc826065b1f843f00
```

单仓库图按冻结投影生成节点、边和原始记录，导入前校验源文件及投影摘要。264 张单仓库图还需读取参考关系聚合层，所需 CSV 在第三个发布包中。三张跨仓库图沿用实际评测的记录层，按来源仓库与记录中的实体标识连接。示例会执行该题的参考查询并核对列、行及顺序。其余题可从题面按 id 查到 graph，用同一命令替换两个标识。

## 评测与引用

生成方法的输入取自题面包。评测时再打开评分包，按包内 README 准备预测结果并调用 score.py。建集时用七种历史配置给题目定层，答对 0–2、3–5、6–7 票分别为难、中、易。后续 ★ 成绩在同一批题上测得，沿用发布时的分层。部分历史题与早期 OSDB-STKG 评测有重叠。报告结果时请注明挑战集版本与选题方式。

每行预测包含 id、status、complete、columns、rows；文件须覆盖全部 3,500 个唯一题号。

```sh
unzip -q OSDB_STKG_3500_SCORING.zip -d scoring
python scoring/score.py predictions.jsonl scoring/references.jsonl
```

[复现来源、方法论文与权重](REPRODUCTION_SOURCES.md) · [第五章 RefQ 项目](https://github.com/birdflyi/OSDB_RefQ) · [原始数据 v1.0，CC BY 4.0](https://doi.org/10.5281/zenodo.18817348)

## 许可与署名

挑战题、参考答案、分层及派生数据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。源数据为 *GitHub OSDB Social-Technical Network Reference Relationship Dataset 2023* v1.0，作者署名见 [Zenodo 记录](https://doi.org/10.5281/zenodo.18817348)。本发布增加了自然语言题、参考查询与答案、难度分层及用于建图的引用聚合层。引用时请同时注明源数据和本挑战集版本。

新增的建图入口 build_graph.py 与评分工具 score.py 使用 [MIT](LICENSE)。沿用的投影与导入组件（publication/、helpers/、project.py）保留 [Apache-2.0](LICENSE-APACHE-2.0)。外部模型及作者提供的测评材料遵循各自的许可。
