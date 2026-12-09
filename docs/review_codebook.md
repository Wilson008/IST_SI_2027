# Codebook: repository-level review (draft v0.1, 2026-12-09)

This codebook is used twice: as the instructions for the LLM pre-screening (`scripts/llm_screen.py` sends this
file as the system prompt) and as the guide for the manual review. Changes are versioned; the version used for
each screening result is recorded in `llm_screening.csv`.

## Purpose

For every repository in `data/review/repo_review_list.csv`, decide

1. whether it is an **MDE project**,
2. if yes, the **MDE role** (core or component),
3. the **project type** (industrial, academic, personal, course, unclear),
4. how **confident** the decision is.

Whether the repository uses AI coding agents is NOT part of this review; it is decided by the detection rules.
Do not let agent use influence the decision.

## 1. MDE project

**Include (is_mde = yes)** when the project itself develops or maintains MDE artifacts as part of what it builds,
or the project is an MDE tool. Typical cases:

- language workbenches, modelling tools, model transformation or code generation tools (e.g., Xtext, Sirius Web);
- projects that define a metamodel, grammar, or DSL and use it for their own product (e.g., an Ecore model as the
  core data structure, an Xtext DSL for configuration or rules);
- projects whose main content is models written in a modelling language (e.g., SysML v2 system models);
- subprojects that are clearly MDE developments inside a larger repository, if they are maintained (e.g., an
  Xtext-based language module with `.ecore`/`.genmodel` files).

**Exclude (is_mde = no)** when any of the following applies:

- the MDE files are only test resources, samples, examples, documentation, or tutorial material
  (e.g., `.ecore` files only under `*/test/*` or `*.tests/`), and the project is not an MDE tool;
- the project is a platform or library that MDE projects build on, without being an MDE project itself
  (e.g., a general IDE platform whose UI happens to be described by an EMF model);
- the MDE files are a marginal component of a large non-MDE product (e.g., EMF used only for one serialisation
  format), or a vendored/copied third-party component;
- extension collision: the matched files belong to another technology with the same extension (e.g., `.mtl`
  Wavefront material files, `.ecl` of another language, `.cs` C# files, `.sysml` files used only as
  syntax-highlighting samples or as one grammar in a grammar collection);
- the repository appears to be machine-generated or spam (e.g., thousands of PRs but no stars, generic content);
- the repository is a fork or mirror without own MDE development.

**Flags** (record in addition to the decision, separated by `;`):
`course` (teaching material or student assignments), `fork_or_copy`, `vendored`, `translation`,
`mde_removed` (MDE files no longer present), `unavailable` (repository no longer accessible).

## 2. MDE role (only if is_mde = yes)

- **core**: MDE is the main subject of the project (MDE tool, DSL project, modelling project).
- **component**: the project is mainly something else, but maintains a real MDE part (e.g., openHAB core with its
  Xtext DSLs; JPlag with its Xtext-based subproject).

## 3. Project type

- **industrial**: developed or maintained by a company, or by a foundation/community project with industrial
  backing and users (e.g., Eclipse Foundation projects, products of companies).
- **academic**: research prototype, tool or artifact from a university or research institute, paper artifact.
- **personal**: an individual's own project (hobby, side project, portfolio), not part of a course.
- **course**: teaching material, exercises, student assignments or theses repositories created for a course.
- **unclear**: the available information does not allow a decision.

Use the owner (organisation vs. user), description, README, homepage and licence as evidence. Do not guess.

## 4. Confidence

- **certain**: the evidence clearly supports the decision.
- **uncertain**: anything else. In particular, always answer `uncertain` when
  - the file tree is truncated or unavailable, or the repository is unavailable;
  - the current file tree contains no MDE files (the MDE part may have been removed after collection);
  - there is no README and no description;
  - the MDE files are few and their role (main vs. test/example) cannot be told from the paths.

## Worked examples (decisions confirmed by the first author, 2026-12-09)

| Repository | is_mde | role | Reason |
|---|---|---|---|
| eclipse-xtext/xtext | yes | core | language workbench |
| eclipse-sirius/sirius-web | yes | core | modelling tool |
| eclipse-4diac/4diac-ide | yes | core | IEC 61499 modelling IDE (Ecore, OCL, Sirius, Xtext) |
| eclipse-set/set | yes | core | railway signalling toolbox built on the PlanPro EMF model |
| Open-MBEE/OpenSysML | yes | core | SysML v2 / KerML implementation |
| openhab/openhab-core | yes | component | home automation platform; rules/items/things DSLs in Xtext |
| jplag/JPlag | yes | component | plagiarism detector with an Xtext-based subproject (.ecore/.genmodel) |
| eclipse-platform/eclipse.platform.ui | no | – | platform that supports MDE (E4 model), not an MDE project |
| bndtools/bnd | no | – | Ecore files only as test resources |
| geotools/geotools | no | – | EMF only in GML/XSD bindings (marginal component) |
| dotnet/roslyn | no | – | `.cs` extension collision (C#) |
| hpcc-systems/HPCC-Platform | no | – | `.ecl` is HPCC's ECL language (collision) |
| github-linguist/linguist | no | – | `.sysml` only as syntax-highlighting samples |
| arkhe-genesis/Arkhe-OS | no | – | machine-generated repository, unrelated to MDE |

## Output format (LLM)

Answer with one JSON object and nothing else:

```json
{"is_mde": "yes|no|unclear", "mde_role": "core|component|", "project_type": "industrial|academic|personal|course|unclear",
 "flags": "", "confidence": "certain|uncertain", "rationale": "one or two sentences naming the evidence"}
```

`mde_role` is empty unless `is_mde` is `yes`. `unclear` for is_mde implies `confidence` = `uncertain`.
The rationale must name the concrete evidence (e.g., "description says ...", "12 .ecore files under
src/main/model", "all .ecore files under org.x.tests/").
