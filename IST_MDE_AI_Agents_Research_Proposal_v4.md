# AI Coding Agents in Model-Driven Engineering: A Large-Scale Empirical Study

> 研究方案（修订版 v4） | 2026-12-05 | Pilot-first design，分阶段补充采样；阶段0候选清单已生成

## 1. 目标期刊与特刊

- **Journal:** Information and Software Technology (IST)
- **Special issue:** Evaluation of Qualitative Aspects of Intelligent Software Assistants (EQUISA)
- **Submission deadline:** 2027-01-13
- **Article type:** Full empirical research paper; 投稿系统选择 VSI:EQUISA（提交前复核）。
- [官方征稿列表](https://www.sciencedirect.com/journal/information-and-software-technology/about/call-for-papers)

本文通过真实开发活动中的贡献范围、PR结果及MDE特有挑战，评估智能软件助手在特定技术生态中的表现。PR结果是过程质量的代理指标，而非模型语义正确性或软件质量的直接测量。

## 2. 拟定标题

**AI Coding Agents in Model-Driven Engineering: A Large-Scale Empirical Study**

标题暂不限定具体Agent或MDE技术；若pilot显示样本主要来自EMF/Xtext生态，应在最终标题、摘要和结论中明确范围。若样本不足以支撑大规模分析，则删除 Large-Scale。

## 3. 研究动机与缺口

AI coding agents正在参与真实开源项目的开发，通过提交PR完成代码修改、缺陷修复和其他任务。现有通用软件工程研究已开始利用GitHub数据分析这些贡献，但其发现能否推广到MDE项目仍需验证。

MDE开发不仅涉及通用编程语言，还涉及模型、元模型、DSL语法、模型转换、约束及代码生成等制品。制品之间可能存在conformance、引用和生成依赖；局部修改可能要求其他制品同步演化。部分DSL及专用工具链的公开训练材料也可能较少。这些特征是否影响Agent的贡献范围和开发结果，是待检验的问题，而不是预设结论。

初步研究缺口是：缺少针对真实MDE开源项目中AI coding agents的采纳、贡献及表现的跨技术生态、大规模仓库挖掘证据。该缺口目前属于工作假设，尚未通过完整文献检索确认。正式写作前应检索 ACM DL、IEEE Xplore、Scopus/Google Scholar及arXiv，组合关键词（agentic coding、coding agent、pull request、repository mining）与（MDE、MDD、EMF、Xtext、Langium、DSL、metamodel、model transformation、SysML v2），记录检索日期、查询式及最接近的工作；不得未经核实宣称首篇研究。

## 4. 研究目标与候选研究问题

目标是建立MDE生态中可观察的Agent贡献证据，并分析通用Agent在MDE任务中的适用性及局限，为MDE专用智能助手的评估和改进提供依据。

| RQ | English research question | 分析重点 |
|---|---|---|
| RQ1 — Adoption | To what extent are AI coding agents adopted in MDE projects? | 可识别Agent贡献的仓库比例、时间趋势、Agent类型、技术生态分布 |
| RQ2 — Contributions | What types of contributions do AI coding agents make in MDE projects? | MDE与非MDE贡献、制品类型、任务类别及贡献规模 |
| RQ3 — Performance | How do pull request outcomes differ between AI coding agents and human developers when modifying MDE artifacts? | 合并、关闭、处理时长等结果；控制项目和任务差异 |
| RQ4 — MDE-specific challenges | How are MDE artifact characteristics and dependencies associated with AI coding agent outcomes? | 制品类型、依赖复杂度与PR结果的关联；探索MDE特有困难 |

RQ均为候选，不预设方向性结果。RQ4仅在能够可靠恢复PR发生前的依赖关系且样本充分时保留。RQ1的adoption操作化为可识别的Agent贡献，而非所有AI工具使用。

## 5. 研究方法：Mining Software Repositories (MSR)

采用回顾性、探索性、观察性MSR研究。研究单位包括仓库、PR和PR涉及的制品。先整合基线仓库总体并开展pilot；若基线样本不足，再按预定顺序分阶段补充采样；随后冻结正式分析方案并收集完整数据。研究不要求开发新Agent，也不依赖访谈或问卷。

本研究追求具有代表性的足量样本，而非穷尽GitHub上所有MDE项目。

### 5.1 基线数据集（阶段0）

| 来源 | 原始记录数 | 纳入数 | 纳入规则 |
|---|---:|---:|---|
| ModelGraph raw dataset（`organize.db`，2026-12-05下载） | 7,937 | 7,361 | 见下文 |
| 作者此前EMSE研究的Xtext-based DSL仓库集 | 1,002 | 721 | 人工标注含Xtext文件（722），去除分类为Unrelated者（1） |
| 合并去重后（阶段0候选） | — | **7,654** | 两源重叠428；仅ModelGraph 6,933；仅Xtext集 293 |

ModelGraph参考：Jesús Sánchez Cuadrado, *Connecting the Models: A Global Mega-model of MDE Projects on GitHub*， [论文](https://arxiv.org/abs/2606.29606)，[数据集](https://models-lab.inf.um.es/files/modelgraph-dataset/)。Xtext数据集正式稿补充准确的论文及复现包引用。

**ModelGraph纳入规则：** `projects`表7,937条 → 在`files`表中有文件记录的7,538条 → 按`repo_info.full_name`（大小写不敏感）合并重命名/转移造成的重复路径，得7,415个 → 排除仅含辅助文件类型（maven、ant、eclipse-launcher、xtend、mwe2）而无核心MDE制品的54个，得7,361个。论文报告的7,436个无法由导出数据精确复现，本研究使用上述自定义口径并在复现包中公开规则。

**Xtext数据集纳入规则：** 不要求同时存在Ecore文件，因为Xtext可由语法推导元模型并生成至`src-gen`，许多项目不提交生成的`.ecore`；仅以Ecore存在为条件会系统性排除典型Xtext用法。原研究的人工分类（Language、Experimental/Personal、Training/Examples、Infrastructure）保留为`xtext_emse_type`，用于敏感性分析；Training/Examples是否排除在pilot后决定。

**去重：** 阶段0以规范化`owner/name`（ModelGraph以`full_name`为准，并匹配其历史`project_path`）去重；pilot第一步通过GitHub API获取稳定repository ID后再次去重。ModelGraph中225个项目的`project_path`与`full_name`不一致（15个仅大小写不同，210个为转移或重命名），123组`full_name`重复。

两个数据集仅用于收集候选仓库标识及记录来源，不直接使用其中的历史活跃度、PR统计、制品路径或依赖图作为分析数据。正式研究所需的仓库、PR及制品信息统一通过 GitHub REST/GraphQL API 重新采集，并记录采集时间、观察窗口及原始响应快照。

阶段0候选仓库的技术标签分布（多选，按仓库计；ModelGraph依`files.type`，仅Xtext集来源者标为xtext）：

| 技术 | 仓库数 | 技术 | 仓库数 |
|---|---:|---|---:|
| Ecore | 6,097 | Emfatic | 443 |
| Xtext | 3,308 | GMF | 411 |
| Acceleo | 660 | OCL | 361 |
| Sirius | 643 | JET | 312 |
| Epsilon | 564 | QVTo | 268 |
| ATL | 541 | Xcore | 226 |
| EMFText | 126 | Henshin | 112 |
| MPS | 47 | Spoofax | 9 |

技术标签仅作候选筛选及分层提示，正式的MDE制品识别基于GitHub API重新获取的文件信息。ModelGraph中少量MPS和Spoofax仓库随基线保留，但不作为独立技术生态分析。基线研究范围是这些数据集覆盖的MDE生态，不声称代表所有MDE项目。

### 5.2 分阶段补充采样（条件触发）

**动机：** 基线清单为历史快照，可能遗漏快照之后新建或重新活跃的项目；而研究瓶颈是观察窗口内直接修改MDE制品的Agent PR数量，而非仓库总数。补充采样针对2025–2026年仍活跃的仓库。

**触发条件（启发式，非统计功效要求）：** 基线pilot中直接涉及MDE制品的高置信度Agent PR少于约200条，或这些PR集中于过少独立仓库（如单一仓库占比过高，具体阈值在pilot前确定并记录）时，进入下一阶段。每完成一个阶段即重新评估，满足条件后停止，不再继续扩展。

**补充顺序：**

| 阶段 | 来源 | 识别特征（候选，pilot中校准） | 理由 |
|---|---|---|---|
| 1 | Langium项目 | `langium-config.json`、`*.langium` | 新兴、活跃的TypeScript语言工作台；Agent在TS生态中使用较多；与Xtext形成同类工具对照 |
| 2 | EMF/Xtext文件特征补搜 | `*.ecore`、`*.genmodel`、`*.xtext`、`*.mwe2` | 覆盖ModelGraph快照之后新建或重新活跃的EMF/Xtext仓库 |
| 3 | SysML v2文本建模项目 | `*.sysml` | 2024年后活跃的文本式建模生态，具有工业相关性 |

**检索方法：**

1. 使用GitHub code search按文件扩展名或标志文件检索候选仓库；不使用自由关键字搜索，以减少与基线的无效重叠及误报。
2. 通过仓库元数据筛选观察窗口内仍有push或PR活动的仓库（如 `pushed_at ≥ 2025-01-01`）。
3. Code search单查询结果有上限且仅覆盖默认分支，需按文件大小等条件切分查询；记录每个查询式、查询日期、返回数及是否截断。
4. 与已有候选仓库按GitHub repository ID去重，保留全部来源标记（同一仓库可属多个来源）。
5. 对补充仓库执行与基线相同的MDE制品复核（5.3步骤4）。

**明确排除：**

- JetBrains MPS：开源仓库较少且投影式存储格式特殊，本轮暂不纳入；可在讨论或未来工作中提及。
- 普通UML仓库（如Lindholmen数据集）：清单较旧，UML多以图片或文档形式存在且多在项目早期创建，不等同于MDE开发链路，不纳入。

### 5.3 仓库整合与筛选

1. 提取基线及已触发补充来源的仓库标识和来源（技术标签仅作候选筛选提示）；保留来源及采样阶段标记。
2. 通过GitHub稳定repository ID及规范化owner/name去重，处理重命名和转移。
3. 记录不可访问、删除、私有化、归档及fork状态；对fork按独立开发活动判断是否纳入，并做排除fork的敏感性分析。
4. 复核MDE制品是否仍存在，区分真实开发制品与仅有示例、生成文件或第三方复制品的项目；保留排除原因。
5. 建议观察窗口为2025-01-01至2026-11-30，统一UTC。保留全体可访问且符合MDE定义的仓库及窗口内有PR活动的子集，分别作为RQ1分母。历史数据集并非该窗口起点的完整总体，因此不将比例解释为全GitHub MDE生态的普及率。

### 5.4 Agent识别与PR收集

通过GitHub REST/GraphQL API重新采集观察窗口内的PR。AIDev可选用于辅助发现Agent身份及交叉验证，但正式分析的PR记录均由GitHub API重新获取。记录查询日期、Agent范围及检测覆盖率。

建立版本化Agent身份与证据规则，覆盖可验证的GitHub Copilot coding agent、Devin、Codex、Claude等实际出现的Agent。区分直接由Agent创建的PR、具有明确Agent协作证据的PR、未观察到Agent证据的人类账号PR及无法判断的PR。不能仅凭普通bot标记或模糊关键词判定Agent，也不能把未标记PR认定为完全无AI参与。主分析使用高置信度直接Agent贡献，其他类别用于敏感性分析。

收集PR ID、仓库ID、作者、创建/关闭/合并时间、状态、标题及描述、变更文件和规模；按RQ需要再收集review、CI及提交历史。分页、重试、缓存、限流、缺失原因和数据截断均需记录。PR按仓库ID与PR编号去重。

### 5.5 数据结构与MDE贡献识别

建立两种粒度的数据表：

- **Repository × Month Panel：** 仓库ID、来源及采样阶段、月份、PR总数、可识别Agent PR数、未观察到Agent证据的人类账号PR数、不确定PR数、直接涉及MDE制品的Agent PR数、活跃贡献者数及技术类别。对已完整观测的无活动月份记录零值，未完整观测的月份标记缺失；不为仓库创建前的月份填零。
- **PR-level Dataset：** 每条PR一行，保存仓库来源、作者类别、时间、状态、变更文件、MDE制品类型及变更规模；按最终RQ补充review、CI及其他字段。以仓库ID和PR编号关联两张表。

月度Panel用于采纳与趋势分析，PR级数据用于贡献及表现比较。Pilot结束后再确定正式字段与统计模型，不预设DiD或PSM。

区分MDE-related repository与MDE-related PR。Agent在Xtext项目中修改README不等于执行MDE任务。

根据重新获取的制品信息、扩展名、路径和必要的内容验证，识别直接修改MDE制品的PR（制品扩展名表随纳入来源扩展，如 `.langium`、`.sysml`）；进一步区分仅MDE、MDE与普通代码混合、未直接修改MDE制品三类。构建脚本、生成器实现等间接MDE任务单独标注，避免将未修改模型文件等同于与MDE无关。对分类结果分层人工抽检，报告误分类及不确定类别。

### 5.6 正式分析

**来源处理原则：** 基线来自既有数据集，补充来源为有目的采样（purposive sampling），二者的抽样机制不同。

**RQ1：** 按来源分层报告可识别Agent贡献仓库数及比例、月度趋势、Agent与技术生态分布；不将各来源合并为单一"MDE生态采纳率"。补充来源因按近期活跃度筛选，其采纳比例预期偏高，仅作分层描述。按仓库活跃度分层，并区分无Agent证据与无法检查。

**RQ2：** 统计Agent PR的制品类别、MDE直接贡献比例、混合贡献、变更规模及任务类型。任务分类可采用规则或LLM辅助编码，但需人工验证；技术标签允许多选，明确分母。必要时与同仓库人类账号PR进行描述性比较。可合并各来源，并以来源作为分层或协变量。

**RQ3：** 比较MDE PR的合并概率、关闭未合并比例及处理时长；开放PR作为未完成或右删失观测处理，不当作失败。以同仓库、相近时间和可比较任务为优先对照，控制项目活跃度、任务类型、变更规模及来源等可观测差异。样本充分时使用仓库聚类稳健标准误或分层模型，报告效应量及置信区间；稀疏时仅做描述性分析。可补充Agent身份与MDE贡献类型的交互分析，判断差异是否具有MDE特异性。变更规模可能是Agent作用的中介，调整与不调整结果应区分解释。报告仅基线样本与基线加补充样本两套结果作为敏感性分析。不作因果推断。

**RQ4：** 基于GitHub API重新获取的制品内容与版本信息，探索制品类型、依赖数量、跨技术依赖与Agent PR结果的关系。优先恢复PR base commit时的依赖图，不使用ModelGraph历史依赖图或未来快照解释过去PR；无法可靠恢复时缩小RQ4至可验证的制品特征，或删除RQ4。对少量代表性失败或修改案例检查是否存在可观察的MDE特有问题（如元模型与语法、转换或生成代码之间的协同演化不一致）；不将所有未合并PR归因为技术失败。

## 6. Pilot：数据可行性调查

### 6.1 目的

在投入完整数据收集前确认：基线候选仓库中有多少可识别的AI coding agent贡献，其中多少直接涉及MDE制品，样本是否分散在足够多的项目与技术生态中；以及是否需要、需要到哪一阶段的补充采样。

### 6.2 执行步骤（建议3–4天）

Pilot仅采集判断可行性所需的最小字段；正式采集及完整Panel构建在pilot后进行。

**阶段0：基线**

1. ~~下载ModelGraph Raw Database，导入Xtext仓库清单，生成去重后的候选仓库表。~~ 已完成（2026-12-05）：`repositories.csv`，7,654个候选仓库。下一步通过GitHub API获取稳定repository ID、可访问性、fork及归档状态，并按ID再次去重。
2. 可选：匹配AIDev记录以辅助发现Agent身份，记录覆盖边界；所有纳入统计的PR均通过GitHub API重新获取或核验。
3. 对候选仓库执行轻量GitHub查询，检查可访问性、窗口内PR活动和高置信度Agent身份痕迹；若无法全量完成，按技术及活跃度分层抽样并报告覆盖率，不将未查询仓库记为零。
4. 对已发现的Agent PR优先获取变更文件清单，识别MDE制品；暂不全面收集diff、CI日志及review全文。
5. 统计直接涉及MDE制品的Agent PR数及其仓库分布，对照5.2触发条件判断是否进入阶段1。

**阶段1–3：条件补充（按5.2顺序逐阶段执行）**

6. 执行该阶段的文件特征检索与活跃度筛选，记录查询式、日期、返回数及截断情况。
7. 去重后对新增仓库重复步骤3–4，报告该阶段带来的新增仓库数、新增Agent PR数及新增MDE Agent PR数。
8. 重新评估触发条件；满足则停止，否则进入下一阶段。

**收尾**

9. 分层人工核查Agent识别及MDE制品分类，例如各抽取约50条正例与候选负例（不足则全查），记录误判及不确定情况。若资源允许，由第二研究者复核部分样本并解决分歧。
10. 输出统计表和技术分布，检查是否由单一仓库、Agent或来源主导，决定正式研究范围及RQ。

### 6.3 Pilot交付物

- `repositories.csv`：当前字段为`full_name`、`owner`、`name`、`source`（modelgraph / xtext_emse / both）、`stage`、`tech_tags`、`support_tags`、`xtext_emse_type`、`mg_paths`、`xtext_emse_path`；pilot中补充仓库ID、可访问性、fork、归档、活动状态及查询状态。
- `excluded_support_only.csv`：因仅含辅助文件类型而排除的ModelGraph项目及其类型，供复核。
- `agent_prs.csv`：PR ID、仓库来源、Agent标签、证据来源、置信度、时间、状态、MDE贡献类别及制品类型。
- `search_log.csv`：补充阶段的查询式、执行日期、返回数、是否截断及去重后新增仓库数。
- `pilot_summary.md`：原始及去重仓库数、数据源交集、有效仓库数、有PR活动仓库数、可识别Agent贡献仓库数、Agent PR总数、MDE Agent PR数、各阶段增量、技术及Agent分布、项目集中度、缺失和抽检结果。
- `detection_rules`：身份识别规则、制品分类规则（含各来源扩展名表）、版本及人工验证记录。

### 6.4 决策规则

以下仅为项目管理启发式阈值，不是统计功效要求，基于基线加已执行补充阶段后的累计样本：直接涉及MDE制品的Agent PR少于50条时，优先考虑采纳与贡献范围的探索性研究，RQ4转为定性案例分析；50–200条时，考虑描述性分析和案例分析；超过200条且分布于多个独立项目时，评估比较模型的可行性；超过500条且分布充分时，进一步评估跨技术分析。实际决定还应考虑人类对照数量、事件数、独立仓库数、集中度、缺失及估计精度。低采纳率只有在检测覆盖充分且分母明确时才可解释。三个补充阶段全部执行后仍不足时，接受较小样本并相应收缩RQ，而不再扩展来源。

## 7. 有效性威胁与研究边界

- **Construct validity:** Agent身份、MDE任务和PR结果均为操作化指标；合并不等于语义正确，未合并不等于失败。基于文件扩展名的制品识别可能产生误报（如示例或生成文件），需人工抽检。
- **Internal validity:** 项目政策、任务选择、Agent类型及时间可能造成混杂；观察性关联不能解释为因果。
- **External validity:** 基线数据集偏向EMF/Xtext及公开GitHub项目；补充来源为有目的采样且偏向近期活跃项目，不代表任何生态的总体。研究追求足量、可解释的代表性样本，而非穷尽；合并多个来源不保证消除采样偏差。MPS等投影式工作台及闭源工业项目不在范围内。
- **Conclusion validity:** 稀疏样本、仓库内相关性、重复比较和缺失可能影响估计；报告不确定性并限制结论。
- **Temporal validity:** 重新采集可提高观测数据时效性，但历史仓库清单可能遗漏新建项目，补充采样部分缓解此问题；记录采样框架版本、检索日期、API采集时间和观察窗口，避免未来信息泄漏。
- **Reproducibility:** GitHub code search结果随时间变化且有返回上限；发布查询日志及最终仓库清单，而非仅发布查询式。
- **Research ethics:** 使用公开开发数据，遵守平台条款；发布复现材料时尽量减少个人信息。

## 8. 时间计划

| 时间 | 工作 |
|---|---|
| 12月5–7日 | 基线数据整合与pilot（阶段0），并行检索相关工作 |
| 12月8–10日 | 按需执行补充阶段1–3；人工抽检 |
| 12月11–12日 | 根据pilot确定范围、RQ及分析计划 |
| 12月13–21日 | GitHub API正式数据收集、清洗、验证及Panel构建 |
| 12月22–29日 | 统计分析、敏感性分析、必要案例检查 |
| 12月30日–1月7日 | 完成论文初稿及复现材料 |
| 1月8–12日 | 合作者审阅、修订、投稿准备 |
| 1月13日 | 特刊截止（以官网最终信息为准） |

时间表为建议，尚未考虑API配额、数据下载耗时和合作者可用性。若pilot发现数据不足，应及时缩小范围，而不是为了截止日期强行保留全部RQ。

## 9. 当前状态

已完成：两个基线仓库清单的获取、筛选与合并，生成阶段0候选清单`repositories.csv`（7,654个仓库）。尚未开始GitHub API采集，不包含任何Agent PR结果。

下一步：通过GitHub API核验仓库（ID、可访问性、fork、归档、窗口内活动）；制定并版本化Agent识别规则与MDE制品扩展名表；运行阶段0 pilot，并根据结果决定是否触发补充阶段。研究缺口仍需系统检索验证。
