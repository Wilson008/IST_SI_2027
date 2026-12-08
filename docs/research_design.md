# AI Coding Agents in Model-Driven Engineering: Adoption, Artifacts, and Tasks in Open-Source Projects

> 研究方案 v6 | 2026-12-08 | 补充采样完成；识别规则v1.1；手稿第4节结构确定，4.1已写入手稿

## 0. 本版主要变化（相对v5）

- 补充采样已完成（5.1）：1,710个新仓库，按"强证据/易重名"分组；研究语料8,752个仓库（按仓库ID核对无重叠）。
- Agent识别规则升级至v1.1（5.3）：新增Agent账号、扩充签名目录、commit层面证据；Copilot仅为共同作者时视为评审建议，不计入Agent PR。
- Pilot结果更新为v1.1（第6节），含基线与补充样本。
- 新增第11节：手稿第4节结构与写作进度。

## v5相对v4的变化

- 标题确定；RQ改为：采纳（RQ1）、制品（RQ2）、MDE任务（RQ3）；不再比较Agent与人类PR的结果（合并、处理时长），不再分析制品依赖。
- 新增与MSR注册报告（RR）的边界说明（第3节）。
- 新增数据集作为独立贡献。
- 补充采样改为：EMF工具生态（不主动搜Xtext/Langium）+ SysML v2；不再补搜Langium。
- RQ3采用"规则+LLM自动标注，人工抽样核验"。
- 写入阶段0 pilot结果（第6节）。

## 1. 目标期刊与特刊

- **Journal:** Information and Software Technology (IST)
- **Special issue:** Evaluation of Qualitative Aspects of Intelligent Software Assistants（VSI:EQUISA）
- **Submission deadline:** 2027-01-13

**特刊契合点：**
- RQ1 → 智能助手的应用领域全景；工业采纳。
- RQ2 → 准确率以外的质量方面：智能助手在MDE中的能力边界（文本vs序列化/图形制品）。
- RQ3 → 系统演化与长期可维护性（演化、现代化、迁移类MDE任务）。
- 方法 → 利用开源仓库数据；用LLM辅助软件工程研究（自动标注+人工核验）。

## 2. 标题

**AI Coding Agents in Model-Driven Engineering: Adoption, Artifacts, and Tasks in Open-Source Projects**

不使用 "Large-Scale"，除非补充采样后的数据量足以支撑。

## 3. 与MSR注册报告的关系与边界

相关研究：*AI Coding Agents in Textual DSLs: A Study of Pull Request Validation Failures and Revisions*（MSR'27 Registered Report，审稿中；通过后Stage 2投EMSE）。RR研究Xtext/Langium仓库中改动MDE源制品的PR，比较Agent与人类PR的一致性失败（H1）、合并前修订（H2）、跨制品共同修改（RQ3），并声明结果盲（未读diff、评审、CI结果，未按类别统计结果）。

**本文不做（留给RR）：**
- 比较Agent与人类PR的结果：合并、关闭、修订、处理时长、一致性/构建失败。
- 跨制品共同修改、依赖扇出、生成产物是否过时、Agent是否手改生成代码。
- 阅读PR diff、评审评论、CI结果。

**本文做：**
- 仓库层面的采纳分析；PR的组成信息（改了哪些类型的文件）；PR标题和描述中的任务信息。
- 与人类PR的比较只涉及组成信息（改动的制品类型），不涉及结果。

**数据发布：** 对RR范围内（Xtext/Langium）仓库，发布的数据集在RR数据冻结（2027-05-31）前不包含PR结果字段（state、merged_at、closed_at），或与RR作者商定发布方式。

**写作：** 引用RR，说明两者互补：RR回答"Agent改DSL时质量是否不同"，本文回答"MDE社区如何采纳Agent、Agent改什么、做什么任务"。研究缺口不再声称"首次比较Agent与人类在MDE仓库中的贡献"。

**沟通：** 投稿前与RR合作者对齐本文范围。

## 4. 研究问题

| RQ | English research question | 分析重点 |
|---|---|---|
| RQ1 — Adoption | Which MDE projects adopt AI coding agents, and which agents do they use? | 仓库层面：可识别Agent痕迹的比例、时间趋势、Agent分布；按技术栈、项目类型（工业/学术/个人/课程）、单人维护vs团队分层；与GitHub整体采纳研究对比 |
| RQ2 — Artifacts | Which MDE artifacts do AI coding agents change? | 两个维度：表示形式（文本 vs XMI/序列化 vs 图形表示）与元模型层次（元模型/语法、模型实例、转换与生成器、普通代码）；以同仓库人类PR的组成为对照 |
| RQ3 — MDE tasks | Which MDE engineering tasks do AI coding agents perform? | MDE专属任务分类（见5.6）；重点关注演化、现代化与迁移类任务 |

**可证伪的预期（不预设结论）：**
- RQ1：MDE项目的Agent采纳与GitHub整体水平（Robbes et al., "Agentic Much?"）不同；采纳集中于少数Agent与单人维护项目。
- RQ2：实验室研究显示LLM难以直接生成合法XMI模型；预期在真实项目中，Agent PR改动XMI/图形制品的比例低于同仓库人类PR，改动文本制品的比例则不低于人类PR。
- RQ3：Agent在MDE项目中的工作以工具链和非MDE工作为主，直接的语言定义与模型编辑任务占比较低。

## 5. 研究方法

回顾性、观察性MSR研究。研究单位：仓库、PR及PR涉及的文件。

### 5.1 数据来源

**基线（阶段0，已完成）：**

| 来源 | 原始记录数 | 纳入数 |
|---|---:|---:|
| ModelGraph raw dataset（organize.db，2026-12-05下载） | 7,937 | 7,361 |
| 作者此前EMSE研究的Xtext-based DSL仓库集 | 1,002 | 721 |
| 合并去重后 | — | **7,654** |

- ModelGraph：有文件记录 → 按full_name合并重命名 → 排除仅含辅助文件（maven、ant、eclipse-launcher、xtend、mwe2）者。论文报告的7,436无法由导出数据精确复现，使用自定义口径并公开规则。
- Xtext集：Xtext文件存在（722），去除Unrelated（1）；不要求同时存在Ecore。
- 只从两个数据集取仓库标识；所有仓库、PR、文件信息通过GitHub API重新获取。现有MDE数据集均未标注AI Agent参与情况。

**补充采样（已完成，2026-12-07至08）：**

| 来源 | 识别特征 | 理由 |
|---|---|---|
| EMF工具生态 | `.ecore` `.genmodel` `.xcore` `.atl` `.eol` `.etl` `.evl` `.egl` `.egx` `.ecl` `.odesign` `.aird` `.ocl` `.qvto` `.henshin` `.mtl` | 覆盖快照之后新建或重新活跃的仓库；覆盖语言工作台以外的MDE生态 |
| SysML v2 | `.sysml` | 文本式系统建模，代表"使用语言写模型"而非"开发语言" |

- 不主动搜索 `.xtext` 与 `.langium`（RR的范围）；因其他扩展名被搜到且同时含Xtext/Langium的仓库照常纳入，仅用于RQ1/RQ2的组成分析。
- GitHub code search单查询上限1,000条且只覆盖默认分支：按文件大小切分查询；只保留观察窗口内有push的仓库；与基线按仓库ID去重。
- 记录 `search_log.csv`：查询式、日期、返回数、是否截断、新增仓库数。
- 补充部分为按近期活跃度筛选的有目的采样；RQ1按来源分层报告，不合并为单一采纳率。
- 搜索词（代码搜索要求至少一个普通搜索词）：每种扩展名配一个该类文件通常包含的词，如 `.ecore`→`EPackage`、`.sysml`→`package`；记录于查询日志。
- 结果：1,026次查询，3个子查询在单一文件大小上仍超上限被截断（两个 `.ecore`、一个 `.mtl`）。排除fork与基线已有仓库后共1,710个（EMF 1,177；SysML v2 523；两者皆命中10）；均可访问；窗口内有push 1,291。
- **强证据/易重名分组：** 至少命中一个不重名扩展名（`.ecore` `.genmodel` `.xcore` `.odesign` `.aird` `.henshin` `.qvto` `.sysml`）的1,200个为强证据仓库（窗口内有push 969）；其余510个只命中易重名扩展名（`.mtl`、`.ecl` 等，窗口内有push 322），主分析不使用。抽查确认 `.mtl` 假阳性（3D材质文件：游戏项目、智能家居项目）。
- **研究语料：** 7,552（基线）+ 1,200（补充强证据）= **8,752个仓库**；按GitHub仓库ID核对，两部分无重叠。
- 手稿4.1节不提RR；只写"Xtext在基线中已有两个来源覆盖，故补搜未检索Xtext语法文件"。Langium的缺口与RR放在Threats to Validity中说明。

### 5.2 仓库核验与MDE相关性

1. GitHub API核验：稳定ID、可访问性、fork、归档、观察窗口内活动；按ID去重。
2. 仓库层人工核查（对含Agent PR的仓库）：是否为真实的MDE开发或建模项目；排除或标记 vendored副本、fork/翻译版本、与MDE无关的仓库（如仅偶然含MDE文件）；课程作业仓库单独标记。记录理由。
3. 观察窗口：2025-01-01 至 2026-11-30（UTC）。

### 5.3 Agent识别

- 规则版本化（当前 **v1.1-2026-12-08**）。四类证据：
  - **Agent账号**（`agent_direct`，高置信度）：Copilot、Devin、Jules、Cursor、Claude、OpenHands、Sweep、Codegen、Amazon Q；v1新增 genspark-ai-developer、arena-ai-coding-agent、dpyc-agentic-desk（来自补充样本的bot列表，待核验）。
  - **PR描述签名**（`agent_assisted`，高置信度）：Claude Code（`Generated with Claude Code`、`claude.ai/code`、`claude.com/claude-code`、带 `noreply@anthropic.com` 的 `Co-Authored-By`）、Codex、Copilot、Devin、Cursor、Jules、Aider、Amp、OpenCode、Gemini CLI、Windsurf、Junie、Kiro。只匹配工具生成的字符串，提及工具名不算。
  - **commit证据**（`agent_assisted`，高置信度，单独统计）：对无Agent证据或仅有低置信度证据的PR，检查前100个commit的信息与作者；作者账号为Agent，或commit信息含上述签名。
  - **分支前缀**（`agent_assisted`，低置信度）：`codex/`、`cursor/`、`copilot/`、`claude/`、`devin/`、`jules/`。
  - 其余：`bot_other`（Dependabot、Renovate等）、`human_no_evidence`、`unknown`。
- **Copilot特殊规则（v1.1）：** Copilot仅当作为commit的git作者时才算Agent证据；仅作为共同作者，通常是人类采纳了Copilot代码评审的修改建议，不计入Agent PR，单独记录（`copilot_suggestion_prs.csv`，补充样本中1,284个PR）。GitHub列出的commit作者第一个为git作者。
- **规则演变：** v0（账号、描述签名、分支前缀）→ v1（新增账号与签名、commit证据；Claude共同作者须带anthropic.com邮箱以免误判名叫Claude的人）→ v1.1（修正Copilot评审建议造成的高估：补充样本中v1的Copilot从2,821个PR降为1,535个）。
- **抽查（非正式）：** 补充样本随机10个commit证据PR，4个在GitHub页面上直接确认（Claude commit、Devin会话），6个在保存的PDF中只能看到头像，无反例。`commit-author:claude` 只在commit作者为Claude应用或 `noreply@anthropic.com` 时由GitHub关联，误判可能性低。正式准确率待4.4节抽样核验。
- 主分析用高置信度；低置信度用于敏感性分析。
- 局限：只看PR；直接push到主分支的Agent提交不计入，RQ1可能低估。与Robbes等人对比时说明口径差异（其方法还使用配置文件等痕迹）；视时间可补充配置文件痕迹（如 `AGENTS.md`、`CLAUDE.md`、`.github/copilot-instructions.md`）。
- 大仓库：历史PR数 > 2,000 的仓库在PR步骤中跳过（`prs_skipped_large.csv`），人工判断是否为MDE项目；MDE项目以定向搜索补查Agent PR。

### 5.4 MDE制品识别

- 通用MDE扩展名表（Ecore、Xtext、OCL、ATL、Epsilon、Henshin、Acceleo、JET、Sirius、GMF、XMI、Langium、SysML等）。`.cs`（EMFText）因与C#冲突排除。
- 每个仓库的DSL实例扩展名：从 `.mwe2`、`plugin.xml`、`langium-config.json` 自动提取（`dsl_extensions.csv`），过滤过于通用的扩展名；人工修正记录于 `dsl_extensions_manual.csv`（含理由与核实日期）。
- 生成目录（`src-gen`、`xtend-gen`、`gen`、名称含 `generated` 的目录）中的文件单独计数，不算作手工MDE改动。
- PR级分类：`mde_only`、`mixed`、`indirect`、`no_mde`。

### 5.5 RQ1与RQ2分析

**RQ1：**
- 仓库层：有Agent痕迹的仓库数及比例，分母分两种口径（窗口内有PR的仓库；窗口内有push的仓库）；按来源分层。
- 分层维度：技术栈；项目类型（Xtext集已有人工分类，其余人工标注）；单人维护vs团队（窗口内活跃人类贡献者数）。
- 与GitHub整体采纳研究对比，说明口径差异。
- 时间趋势：按月统计首次出现Agent痕迹的仓库。

**RQ2：**
- 对Agent PR与同仓库人类PR，统计改动文件按表示形式与元模型层次的分布。
  - 表示形式：文本（语法、DSL实例、Emfatic、OCL、ATL、Epsilon、SysML v2等）；序列化（XMI、`.ecore`、`.genmodel`）；图形表示（`.aird`、`.odesign`、GMF）。
  - 元模型层次：元模型/语法（M2）；模型实例（M1）；转换与生成器；语言服务与普通代码。
- 以"仓库中实际存在的制品类型"为分母，避免把"没有该类制品"误读为"回避"。
- 比较只涉及组成信息；以仓库为聚类单位（混合模型或按仓库加权），报告去除头部仓库（如kalafatic/evolution）后的敏感性分析。
- 需补抓同仓库人类PR的文件列表。

### 5.6 RQ3：MDE任务分类

**主维度：MDE活动**（初始框架，经校准修订）
1. 语言定义：新建或扩展语法/元模型
2. 元模型与语法的演化：重命名、重构、废弃语言元素
3. 模型编辑：创建或修改模型实例（DSL模型、XMI模型、SysML v2模型）
4. 模型转换开发：M2M与M2T
5. 代码生成器开发：生成器逻辑与模板
6. 语言服务：校验、作用域、格式化、IDE/LSP支持
7. MDE工具链与基础设施：生成器构建、Tycho/Maven、Eclipse目标平台、技术迁移（Xtend→Java、Eclipse插件→LSP/VS Code、Xtext→Langium等）
8. MDE项目中的非MDE工作：文档、CI、应用代码等（对照类别）

**辅助维度：变更性质**——新功能；演化与现代化；维护与修复；机械性全仓库改动（换行符、许可证头、批量格式化、依赖升级等）。

**初始框架依据：** 作者EMSE论文中的Xtext开发场景分类及MDE语言工程生命周期文献；通用分类（如Conventional Commits）仅在讨论中作参照。

**自动标注：**
1. 规则层：依据PR改动的文件类型给出候选类别（如仅改 `.xtext`/`.ecore` → 语言定义或演化；`.atl`/`.eol` → 模型转换；DSL实例 → 模型编辑；`.mtl`/模板 → 生成器）。
2. LLM层：读取PR标题与描述，按编码手册输出结构化结果（JSON），温度0；公开模型名称与版本、提示词。
3. 合并：规则与LLM不一致者标记，供人工重点检查。

**人工核验：**
1. 校准：两位作者独立编码约50–80个PR，修订编码手册。
2. 核验：分层抽样约150–200个PR，人工在不看自动结果的情况下编码；报告Cohen's κ及各类别精确率、召回率。
3. 阈值：κ ≥ 0.6；不达标则只在校准集上修订手册后重跑，不在核验集上调参。
4. kalafatic/evolution等头部仓库抽样处理，避免主导分类结果。

**边界：** 只读文件列表、PR标题与描述；不读diff、评审与CI；"演化"类只记录PR声称的意图，不评估是否完整同步了相关制品。

## 6. Pilot结果（规则v1.1，2026-12-08）

| | 基线 | 补充样本 |
|---|---:|---:|
| 候选仓库 | 7,654 | 1,710（强证据1,200） |
| 可访问且唯一 | 7,552 | 1,710 |
| 窗口内有push | 1,227 | 1,291（强证据969） |
| 跳过的大仓库（历史PR>2,000） | 17 | 8 |
| 窗口内有PR | 581 | 563 |
| 有Agent候选PR | 122（v0：91） | — |
| 改动MDE制品的高置信度Agent PR | 408 / 39个仓库（v0：322 / 24） | 1,129 / 149（强证据936 / 133；易重名193 / 16） |
| 去除最大贡献者后 | 321 / 38（去除kalafatic/evolution） | 1,129 / 149（最大贡献者privacyfence无MDE PR） |

**主分析集合（排除kalafatic/evolution与补充样本中易重名仓库）：约1,257个改动MDE制品的高置信度Agent PR，分布于约171个仓库**（仓库层人工核查前）。

**基线v1.1：** 窗口内PR human_no_evidence 15,181；bot_other 6,900；agent_assisted 3,166；agent_direct 165。Agent：Jules 1,813/2；Claude 1,199/85；Copilot 196/34；Codex低76/17；Cursor 24/9；Codex高18/5。证据：描述2,181/60；commit作者903/71；账号165/31；分支（低）80/17。改动DSL实例文件194个。集中度：kalafatic/evolution 87（Agent PR共1,777）、tinyscript 79、osate2 50、model.atlas 19、4dt903 19。

**补充样本v1.1：** Claude占绝对主导（约7.5k PR / 160个仓库）；Copilot 1,535/61；Cursor 357/18；Devin 301/12；Codex 154/8。证据：描述8,024/196；账号1,795/71；commit作者1,302/158；分支（低）265/43。MDE相关PR以 `.sysml` 为主，其次 `.ecore`。前列：MemNet 86、LionDriver 62、subsetpark/ecl 61（易重名，假阳性）、DE4SDV 50、emf.services 44。

**观察：** commit检查在基线中作用明显（Claude仓库52→85，MDE相关仓库24→39），说明不少开发者用Claude Code写代码、自己开PR，签名只留在commit里。

### 6.1 阶段0 Pilot结果（2026-12-05至07，规则v0，存档）

**仓库：** 候选7,654；不可访问98；按ID重复4；可访问且唯一7,552（fork 22，归档365）；窗口内有push 1,227；因历史PR>2,000跳过17；窗口内有PR 581；有Agent候选PR **91**（占有PR活动仓库15.7%，占有push仓库7.4%）。MontiCore/EmbeddedMontiArc的PR列表未抓全。

**窗口内PR（25,413）：** human_no_evidence 16,062；bot_other 6,902；agent_assisted 2,283；agent_direct 165；unknown 1。

**Agent（PR数/仓库数）：** Jules 1,261/2；Claude（高）896/52；Copilot（高）154/30；Codex低置信度77/17；Claude低置信度27/6；Codex（高）18/5；Cursor 14/2；Copilot低置信度1/1。

**MDE涉及（高置信度Agent PR）：** mde_only 12（7个仓库）；mixed 310（23）；indirect 73（9）；no_mde 1,948（80）。直接改动MDE制品 **322个PR / 24个仓库**，其中157个改动DSL实例文件；去除kalafatic/evolution（1,225个Agent PR）后为257个 / 23个仓库。集中度：tinyscript 79、kalafatic/evolution 65、osate2 45、4dt903 19、rune-dsl 16。

**方法观察：**
- 加入DSL实例扩展名使MDE相关PR从214增至313；再加入plugin.xml仅增至322——结果对扩展名来源稳健。
- 改动MDE文件≠MDE任务：如dsl-devkit"统一换行符"类机械改动，需RQ3任务编码区分。
- 待人工核查的仓库：vendored副本（mjpensa/GitHub-CDM-Research）、fork/翻译版（ghidra-hello、ghidra-chinese）、巨型仓库中的附带DSL（acl2）、课程仓库（4dt903）、非MDE仓库（pygments、dotnet/dotnet等）。

## 7. 贡献

1. **数据集：** 在PR级别标注AI Agent参与情况的MDE仓库数据集——Agent识别（证据与置信度）、MDE制品分类、每个仓库的DSL扩展名目录（自动提取+人工修正记录）、仓库层人工核查结果；由基线与补充采样两部分组成，附可重新运行的采集脚本与查询日志。（"首个"需经系统文献检索确认。）
2. **采纳全景（RQ1）：** MDE生态中Agent采纳的实证描述，与GitHub整体采纳的对比，及与采纳相关的项目特征。
3. **制品层面的发现（RQ2）：** Agent是否以及如何改动不同表示形式、不同元模型层次的MDE制品；以真实项目数据检验实验室中关于LLM处理XMI困难的发现。
4. **MDE任务分类（RQ3）：** MDE项目中Agent任务的MDE专属分类体系，及其对MDE工具可持续演化的启示；附经核验的自动标注方法。

## 8. 有效性威胁

- **Construct：** Agent识别只基于公开痕迹，隐性AI使用无法识别；只看PR，直接push的Agent提交未计入。按扩展名识别MDE制品可能漏掉未声明扩展名的DSL或误判同名文件；DSL扩展名取自当前默认分支，窗口内的变更可能造成偏差。改动MDE文件不等于执行MDE任务。LLM自动标注存在误差，以人工核验量化。
- **Internal：** 不作因果推断；RQ2的人类对照仅比较组成，任务分配不随机。
- **External：** 基线偏向EMF/Xtext与较老项目；补充部分为按活跃度筛选的有目的采样，无法穷尽；仅公开GitHub仓库；不含MPS等投影式工作台及闭源工业项目。
- **Conclusion：** Agent PR高度集中于少数仓库（kalafatic/evolution约占一半）；以仓库为单位分析并报告去除头部仓库的敏感性分析。
- **Temporal / Reproducibility：** GitHub code search结果随时间变化且有上限；发布查询日志与最终仓库清单；记录所有API采集日期。
- **Ethics：** 仅用公开数据；不报告个人层面结果；发布数据时尽量减少个人信息；对RR范围内仓库延后发布结果字段。

## 9. 时间计划

| 时间 | 工作 |
|---|---|
| 12月8–10日 | 补充采样（EMF工具生态、SysML v2）并对新仓库运行完整流程；系统文献检索（ACM DL、IEEE Xplore、Scopus、arXiv） |
| 12月10–12日 | 仓库层人工核查（核查标准先行）；大仓库处理；RQ3编码手册初稿与校准 |
| 12月13–15日 | 补抓同仓库人类PR文件列表（RQ2）；项目类型与单人/团队标注（RQ1）；数据冻结 |
| 12月16–20日 | RQ3自动标注脚本与人工核验；RQ1、RQ2分析 |
| 12月21–28日 | 敏感性分析、图表、与通用领域研究的对比 |
| 12月29日–1月7日 | 论文初稿与复现包 |
| 1月8–12日 | 合作者审阅（含与RR合作者确认边界）、修订、投稿准备 |
| 1月13日 | 特刊截止 |

## 10. 当前状态

- 已完成：基线候选清单（7,654）与补充样本（1,710）；仓库核验、PR采集、Agent识别（v1.1）、DSL扩展名提取、MDE制品分类；初步文献检索；手稿4.1节与仓库收集流程图。
- 下一步：仓库层人工核查（核查标准与核查表）；大仓库处理；RQ2人类PR文件列表；RQ3编码手册。
- 待确认：与RR合作者对齐范围；系统文献检索确认数据集与RQ2/RQ3的新颖性；仓库被GitHub搜索截断的影响。

## 11. 手稿第4节结构与写作进度

| 小节 | 内容 | 状态 |
|---|---|---|
| 4.1 Repository Collection and Filtering | 基线两来源、补充采样、自动筛选（辅助文件、不可访问、fork、易重名扩展名）、观察窗口、研究语料8,752；图1为仓库收集流程图（`repository_collection.pdf`，`repo_flow.py`生成） | 已写入手稿（英文） |
| 4.2 Pull Request Collection and Agent Identification | PR采集（窗口、补充样本只采窗口内有push的仓库、大仓库跳过、描述补取）；v1.1四类证据与置信度；Copilot规则；规则演变 | 待写：准确率需等4.4；若核验后规则升级需同步修改 |
| 4.3 MDE Artifact Identification | 通用扩展名表、DSL扩展名提取与人工修正、生成目录、PR四类 | 可写 |
| 4.4 Manual Validation | 仓库层人工核查；Agent识别与制品分类的抽样核验 | 待执行 |
| 4.5 Analysis | 各RQ分析方法 | RQ1/RQ2框架已定，RQ3编码手册待定 |

**手稿写作约定：**
- 4.1中不提RR；Threats to Validity说明Langium缺口并引用RR。
- CAS模板中图的位置参数写作 `\begin{figure}[pos=htbp]`。
- 作者：Weixing Zhang, Bowen Jiang, Yuhong Fu, Regina Hebig, Daniel Strüber, Anne Koziolek。

## 参考（初步检索，待系统检索补充）

- Robbes et al., *Agentic Much? Adoption of Coding Agents on GitHub*, arXiv:2601.18341, 2026.
- Robbes et al., *Promises, Perils, and (Timely) Heuristics for Mining Coding Agent Activity*, MSR 2026.
- Li et al., *AIDev: Studying AI Coding Agents on GitHub*, arXiv:2602.09185.
- Watanabe et al., *On the Use of Agentic Coding: An Empirical Study of Pull Requests on GitHub*, TOSEM.
- *Investigating Autonomous Agent Contributions in the Wild*, MSR 2026, arXiv:2604.00917.
- *LLM-enabled Instance Model Generation*, arXiv:2503.22587（LLM难以直接生成合法XMI）。
- Sánchez Cuadrado, *Connecting the Models: A Global Mega-model of MDE Projects on GitHub*, arXiv:2606.29606.
- Zhang, Strüber, Hebig, *Development and evolution of Xtext-based DSLs on GitHub*, EMSE 2026.
- Fu et al., *AI Coding Agents in Textual DSLs: A Study of Pull Request Validation Failures and Revisions*, MSR'27 Registered Report（审稿中）。
