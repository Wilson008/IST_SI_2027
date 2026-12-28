# Codebook: repository-level review (draft v0.3, 2026-12-28)

This codebook is used twice: as the instructions for the LLM pre-screening (`scripts/llm_screen.py` sends this
file as the system prompt) and as the guide for the manual review. Changes are versioned; the version used for
each screening result is recorded in `llm_screening.csv`.

Changes in v0.2 (after co-author feedback): new dimension MDE kind (builds vs. uses MDE technology); subprojects are
included when their MDE artifacts are actually used, not by file count; the condition "if they are maintained" was
removed; community/foundation projects formed their own project type.

Changes in v0.3 (after co-author feedback): inclusion and classification are two separate steps; the inclusion
criterion is stated as one general rule, with examples only as explanation; repositories that curate MDE artifacts
(model collections, benchmarks, tutorials, example collections) are included; the exclusions "marginal component"
and "platform that MDE projects build on" were removed, such cases are included and classified as `component`;
forks and mirrors are excluded without further condition; the industrial/academic/community distinction was
replaced by the project context (research, thesis, teaching, student work, development); the owner type
(organisation or user account) is taken from GitHub data and is not coded; the `course` and fork flags were
removed; each coded field has its own rationale.

## Purpose

The review has two steps for every repository in `data/review/repo_review_list.csv`:

1. **Inclusion**: decide whether the repository is an MDE project (Section 1).
2. **Classification**: only for included repositories, code the MDE kind, the MDE role, and the project context
   (Sections 2 to 4).

Whether the repository uses AI coding agents is NOT part of this review; it is decided by the detection rules.
Do not let agent use influence any decision.

## 1. Inclusion: is the repository an MDE project?

**Criterion.** A repository is an MDE project (`is_mde = yes`) if it develops, maintains, or curates MDE artifacts
that it actually uses or provides as part of its content, or if it is an MDE tool.

*Explanation.* MDE artifacts are metamodels, grammars of modelling languages or DSLs, models, model transformations,
code generators and their templates, and constraints (for the file types, see the extension table in
`scripts/pilot.py`). "Actually uses or provides" means that the artifacts have a role in the repository: code or
editors are generated from them, the software loads or interprets the models, the grammar defines a language that
the repository ships, or the artifacts themselves are what the repository offers (e.g., a model collection, a
benchmark, a tutorial or a set of worked examples). The number of files is not decisive: a single metamodel can be
enough if the software is built on it. The size of the MDE part relative to the whole repository is not decisive
either; a repository in which MDE is a small part is included and classified as `component` (Section 3).
The MDE artifacts must be part of the current code base, not only in archive or legacy folders.

**Exclusion.** The repository is not an MDE project (`is_mde = no`) if any of the following applies:

- the MDE files are incidental: they are only test resources, a few sample files, or documentation of a project
  whose content is otherwise unrelated to MDE, and nothing in the repository uses them (e.g., `.ecore` files only
  under `*/test/*` of a general-purpose library);
- extension collision: the matched files belong to another technology that uses the same extension (e.g.,
  Wavefront material files `.mtl`, `.ecl` of other languages, C# `.cs` files, `.sysml` files that are only
  syntax-highlighting samples or one grammar in a collection of grammars);
- the MDE part is a vendored copy of a third-party component that the repository does not develop;
- the repository is a fork or a mirror;
- the repository appears to be machine-generated or spam (e.g., thousands of pull requests but no stars,
  generic content).

Use `unclear` only if the available information does not allow a decision; always with `confidence = uncertain`.

**Flags** (record in addition to the decision, separated by `;`): `mde_removed` (the current tree contains no
MDE files), `unavailable` (the repository is no longer accessible).

## 2. MDE kind (only if is_mde = yes)

- **builds**: the repository develops MDE technology meant to be used by others: language workbenches, modelling
  tools and editors, model transformation or code generation engines, MDE frameworks and libraries.
- **uses**: the repository applies MDE technology to its own domain or product, or its content consists of MDE
  artifacts: it defines a metamodel or DSL for its own purposes (e.g., an Ecore model as the data model of an
  application, a DSL for configuration or rules), or it contains models, model collections, benchmarks,
  tutorials, or examples.

Defining a DSL for one's own domain counts as **uses**; only reusable MDE tooling counts as **builds**. If a
repository does both, choose the kind that describes its main MDE work and mention the other in the rationale.

## 3. MDE role (only if is_mde = yes)

- **core**: MDE is the main subject of the repository (an MDE tool, a DSL or modelling project, a model collection,
  MDE teaching material).
- **component**: the repository mainly serves another purpose, but contains an MDE part that it uses (e.g., a
  platform whose UI or data is described by an EMF model, a product that uses EMF-generated classes for its data
  or serialisation, an application with a DSL for its rules).

## 4. Project context (only if is_mde = yes)

- **research**: research prototype, tool or artifact from a research group or institute, paper artifact,
  benchmark or model collection made for research.
- **thesis**: repository of a bachelor's, master's or doctoral thesis.
- **teaching**: tutorials, worked examples, or teaching material such as lecture examples and exercise templates.
- **student_work**: student assignments or coursework (submissions, group projects of a course).
- **development**: all other software development (products, open-source tools and libraries, personal projects),
  regardless of whether a company, a foundation, or an individual maintains it.
- **unclear**: the available information does not allow a decision.

Use the description, README, homepage, topics and repository name as evidence. Do not guess. The owner type
(organisation or user account) is recorded from GitHub data and is not part of the coding.

## 5. Confidence

`confidence` refers to the inclusion decision (`is_mde`).

- **certain**: the evidence clearly supports the decision.
- **uncertain**: anything else. In particular, always answer `uncertain` when
  - the file tree is truncated or unavailable, or the repository is unavailable;
  - the current file tree contains no MDE files (the MDE part may have been removed after collection);
  - there is no README and no description;
  - the MDE files are few and it cannot be told from the paths and the description whether anything uses them.

## Worked examples

Illustrative decisions for large repositories discussed by the authors (2026-12-09, re-assessed under v0.3).

| Repository | is_mde | kind | role | Reason |
|---|---|---|---|---|
| eclipse-xtext/xtext | yes | builds | core | language workbench |
| eclipse-sirius/sirius-web | yes | builds | core | modelling tool |
| eclipse-4diac/4diac-ide | yes | builds | core | IEC 61499 modelling IDE (Ecore, OCL, Sirius, Xtext) |
| Open-MBEE/OpenSysML | yes | builds | core | SysML v2 / KerML implementation |
| eclipse-set/set | yes | uses | core | railway signalling toolbox built on the PlanPro EMF model |
| openhab/openhab-core | yes | uses | component | home automation platform; rules/items/things DSLs in Xtext |
| jplag/JPlag | yes | uses | component | plagiarism detector with an Xtext-based subproject (.ecore/.genmodel) |
| eclipse-platform/eclipse.platform.ui | yes | uses | component | the E4 application model is an EMF model used throughout the platform |
| bndtools/bnd | no | – | – | Ecore files only as test resources |
| dotnet/roslyn | no | – | – | `.cs` extension collision (C#) |
| hpcc-systems/HPCC-Platform | no | – | – | `.ecl` is HPCC's ECL language (collision) |
| github-linguist/linguist | no | – | – | `.sysml` only as syntax-highlighting samples |
| arkhe-genesis/Arkhe-OS | no | – | – | machine-generated repository, unrelated to MDE |

## Output format (LLM)

Answer with one JSON object and nothing else:

```json
{"is_mde": "yes|no|unclear", "is_mde_rationale": "...",
 "mde_kind": "builds|uses|", "mde_kind_rationale": "...",
 "mde_role": "core|component|", "mde_role_rationale": "...",
 "project_context": "research|thesis|teaching|student_work|development|unclear|", "project_context_rationale": "...",
 "flags": "", "confidence": "certain|uncertain"}
```

`mde_kind`, `mde_role` and `project_context` and their rationales are empty unless `is_mde` is `yes`.
`unclear` for `is_mde` implies `confidence` = `uncertain`. Each rationale is one sentence that names the concrete
evidence for that field (e.g., "description says ...", "12 .ecore files under src/main/model with a .genmodel and
generated code in src-gen", "all .ecore files under org.x.tests/", "README says this is the code of a master's
thesis").
