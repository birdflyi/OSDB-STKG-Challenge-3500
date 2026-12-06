# OSDB-STKG 2023 Challenge-3500 · 复现来源与引用

## 先取得哪份数据

| 复现材料 | 获取位置 | 用法 |
|---|---|---|
| 2023 年底层数据 v1.0 | [Zenodo 版本 DOI](https://doi.org/10.5281/zenodo.18817348) · [记录及文件](https://zenodo.org/records/18817348) · [元数据 API](https://zenodo.org/api/records/18817348) | 引用 *GitHub OSDB Social-Technical Network Reference Relationship Dataset 2023*。本次复现应固定这个版本；[全版本 DOI](https://doi.org/10.5281/zenodo.18817347) 可用于查找后续版本。 |
| 原始压缩包 | [下载 github_osdb_data-GH_CoRE-2.3.0-Pub-Alpha.tar.gz](https://zenodo.org/api/records/18817348/files/github_osdb_data-GH_CoRE-2.3.0-Pub-Alpha.tar.gz/content) | Zenodo 登记大小 1,122,222,951 字节，MD5 为 e5ce03f910678190db61e1b96ba03c0d，原数据许可为 CC BY 4.0。解压后用题面包内 graph_sources.jsonl 核对所需源文件的 SHA-256。 |
| 关系抽取及跨仓库组网背景 | [GH_CoRE 项目](https://github.com/birdflyi/GitHub_Collaboration_Relation_Extraction) · [第五章 RefQ 分析结果](https://github.com/birdflyi/OSDB_RefQ/tree/ch5-refq-repository-identity-correction-v1/data/github_osdb_data/analysis_results) | 前者解释 EventAction 和 Reference 的来源；后者说明跨仓库候选结构。实际评测使用冻结快照。 |
| 本次 3,500 题挑战集 | [项目发布页](https://github.com/birdflyi/OSDB-STKG-Challenge-3500/releases/tag/v1.0.0) 的题面、评分和参考关系层三个压缩包 | 挑战集的独立 DOI 待发布。底层数据 DOI 只标识源数据。 |

题面包内由 questions.jsonl 的 graph 定位图，schema_sha256 定位 schemas.json 中本题用的模式。评分包内由同一 id 定位参考查询、参数和目标结果。执行需要按关联的源文件和投影方式建图，尤其要保留原始记录节点及跨仓库来源标识。建图命令与可执行示例见[本目录的建图指南](README.md)。

## Cypher-RI

| 材料 | 原始来源及本次采用方式 |
|---|---|
| 论文 | Su 等，*Cypher-RI: Reinforcement Learning for Integrating Schema Selection into Cypher Generation*，NeurIPS 2025。[会议论文页](https://papers.neurips.cc/paper_files/paper/2025/hash/906727703322b2e33b37c855fc15e8b7-Abstract-Conference.html) · [论文 PDF，§3 和附录 B](https://papers.nips.cc/paper_files/paper/2025/file/906727703322b2e33b37c855fc15e8b7-Paper-Conference.pdf) |
| 作者指定的训练后权重 | [模型主页](https://huggingface.co/Anonymous234/cypher-model) · [本实验使用的固定版本，可浏览并下载文件](https://huggingface.co/Anonymous234/cypher-model/tree/9cddff46203737c647302081145a9dccfc35cd03)。论文所述底座为 [Qwen2.5-Coder-7B](https://huggingface.co/Qwen/Qwen2.5-Coder-7B)。正式成绩使用前述作者权重。 |
| 推理与测评代码 | 推理与测评脚本由作者直接提供，入口为 infer_vllm_rl.sh 和 infer_vllm_rl.py。复现该方法时可按论文联系作者索取。使用挑战题、建图和运行参考查询均无需该脚本。 |
| 原实验数据库 | 作者邮件确认通过 [megagonlabs/neo4j-with-loader](https://hub.docker.com/r/megagonlabs/neo4j-with-loader) 部署 Neo4j。[CypherBench 项目与评测工具](https://github.com/megagonlabs/cypherbench)。表 1 使用各基准共同的执行环境，具体题目按各自冻结快照评分。 |
| 本文采用的流程 | 使用 vLLM 0.8.2、Transformers 4.48.2、正式上下文 4,192。先选择 schema，再将所选模式送入第二阶段生成查询。论文原始结果与本项目跨库结果分别报告。 |

## 表 1 其余方法与基准

| 条目 | 公开依据及本项目的实现范围 |
|---|---|
| Direct、Enhanced Direct、Direct-feedback | Direct 直接生成查询，Enhanced Direct 在原生首稿上应用公开检查，Direct-feedback 在符合条件的报错后最多纠错一次。★ 成绩采用移除显式拒答条款的 OSDB 提示。[同条件评测口径](evaluation/star-2026-12-05/README.md) |
| Ours 与 Pure Dual-Layer | 建集时参与七法投票的 Ours 使用当时的纯双层配置。★ 主表中的 Ours 指增强双层（意图笔记、查询生成及确定性检查）。Pure Dual-Layer★ 是同一查询首稿在增强检查前的消融。工程入口为 [OSDB_CSTKG_Text2Cypher](https://github.com/birdflyi/OSDB_CSTKG_Text2Cypher)。 |
| Adaptive Text2GQL | [论文](https://aclanthology.org/2026.acl-long.804/) · [作者代码的固定提交](https://github.com/nf202/Text2Graph/tree/90bad253a40594777015fd49ab2214ededefa1b9)。本文采用公开批处理配置，关闭演化示例池。 |
| Dynamic ICL | [ZOGRASCOPE 论文](https://aclanthology.org/2025.findings-emnlp.227/) · [作者项目](https://github.com/interact-erc/ZOGRASCOPE) · [检索编码器](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)。跨域 5-shot 是本文配置，示例取自独立的 CypherBench 训练池。 |
| Schema Filtering | [论文及 Exact-Match 示意](https://ceur-ws.org/Vol-4020/Paper_ID_5.pdf)。本文根据公开论文重实现，并使用共同生成底座。 |
| CypherBench | [原项目、数据获取与评分入口](https://github.com/megagonlabs/cypherbench) |
| Text2GQL（Cypher 子集） | [基准项目及数据、驱动入口](https://github.com/ldbc/Text2GraphQuery-DataGen/blob/master/README.md) |
| MindTheQuery | [作者项目](https://github.com/endeavorXx/Mind-the-Query) · [数据集](https://huggingface.co/datasets/endeavorXx/Mind-the-Query) |
| ZOGRASCOPE | [作者仓库，包括题库、图和 schema](https://github.com/interact-erc/ZOGRASCOPE) |
