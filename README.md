# Food Knowledge Base: OWL vs. Datalog (KR Project, Group 40)

A knowledge-based **dish recommender** written twice, in **OWL** (Protégé + HermiT) and in
**Datalog** (Nemo), so the two formalisms can be compared on the same questions. The knowledge
base covers ingredients and their categories, dishes and their recipes, cuisines, and people's
likes, diets and allergies. Recommendations are purely logical: no scores, ratings or
probabilities.

Practical assignment for **XM_0059 Knowledge Representation** (VU Amsterdam, MSc AI, 2026 P2,
lecturer Dr. Patrick Koopmann).

**Team:** Emre Özkan, Wiktoria Popko, Anshul Rao, Manisha Venkatesha.

## What it can do

Examples of what the two knowledge bases infer from recipes and preferences alone:

- **Diet classification.** A dish is vegetarian or vegan if all its ingredients are. Dishes with
  incomplete recipes are never classified, so "unknown" is not mistaken for "no".
- **Category reasoning.** Kokorec counts as a meat dish because `LambIntestine ⊑ Lamb ⊑ RedMeat ⊑ Meat`,
  with no explicit `Meat` fact about it. In OWL this is subsumption; in Datalog it is a recursive rule.
- **Recommendations.** Suggest dishes by liked ingredient, liked dish family or cuisine, or
  several liked ingredients at once. Filter out dishes that break a person's diet, allergies
  or dislikes (e.g. lactose-free and nut-free dishes).
- **Uncertainty.** Iskender contains lamb *or* beef: it is certainly red meat, but which one is unknown.

The full list of questions is in [`competency-questions.md`](competency-questions.md).

## Quick start

| Goal | Command / steps |
|---|---|
| Explore the ontology | Open [`ontology/food.omn`](ontology/food.omn) in Protégé, start HermiT, use the **DL Query** tab ([details](ontology/README.md)) |
| Run the Datalog KB | `python datalog/test_nemo.py` (needs Nemo, see below) |
| Compare OWL and Datalog on all test cases | `python evaluation/evaluate.py` |
| Regenerate the report's numbers and tables | `python report/generate_assets.py` |

Run all commands from the repository root. Use `python3` if that is your Python command.

### Requirements

| Tool | Version | Used for |
|---|---|---|
| [Protégé Desktop](https://github.com/protegeproject/protege-distribution/releases) | 5.6.9 | editing the ontology; its bundled HermiT reasoner and Java also power `evaluate.py` and `generate_assets.py` |
| [Nemo](https://github.com/knowsys/nemo/releases/tag/v0.10.1) | 0.10.1 | running the Datalog rules; extract the release into `tools/nemo/` |
| Python | 3 | all scripts (standard library only) |
| JDK | 11+ | only to rebuild `tools/owl/DLQuery.java` (`evaluate.py --rebuild`) |

Notes: the Homebrew cask for Protégé is disabled, so download it from GitHub. On macOS the app
is unsigned: right-click → Open the first time.

## Repository layout

| Path | Contents |
|---|---|
| [`ontology/`](ontology/) | `food.omn` (OWL, Manchester syntax), [`queries.md`](ontology/queries.md) (manual DL queries with expected results), design notes in [`README.md`](ontology/README.md) |
| [`datalog/`](datalog/) | `food.rls` (Nemo rules and facts), `test_nemo.py` (runs Nemo and checks results), `evidence.py` (summarises results as JSON), `results/` (CSV output, one file per predicate); see [`README.md`](datalog/README.md) for columns |
| [`evaluation/`](evaluation/) | cases E01–E24 ([`cases.md`](evaluation/cases.md)), expected vs. actual answers per formalism ([`observations.csv`](evaluation/observations.csv)), generated [`summary.md`](evaluation/summary.md); see [`README.md`](evaluation/README.md) |
| [`tools/owl/`](tools/owl/) | `DLQuery.java`, the helper that runs DL queries in HermiT from the command line |
| [`report/`](report/) | generated LaTeX values and tables (`generate_assets.py`) and the [peer-review draft](report/1stSubmissionForPeerReview.pdf) |
| [`competency-questions.md`](competency-questions.md) | the questions the knowledge bases must answer, grouped by topic |
| [`PROJECT_REPORT_GUIDE.md`](PROJECT_REPORT_GUIDE.md) | internal guide for writing the report |
| [`AI_USE.md`](AI_USE.md) | log of every GenAI use, for the report's disclosure |
| [`assignment/`](assignment/) | the project spec and course rules, copied from Canvas |

## How the two formalisms are checked against each other

`evaluation/evaluate.py` runs every case in both formalisms (DL queries in HermiT, rule
output from Nemo), fills in `observations.csv`, writes `evaluation/summary.md`, and exits
non-zero if any answer differs from the expected one. Two cases are deliberately one-sided:
E10 is only implemented in Datalog, and E21/E22 (satisfiability checks) only in OWL; they are
recorded as `N/A`, not as failures.

## Design at a glance

| | OWL (`ontology/food.omn`) | Datalog (`datalog/food.rls`) |
|---|---|---|
| Categories | class hierarchy, classified by HermiT | `isA` facts plus a recursive `subsumedBy` rule |
| Diets | defined classes (`VegetarianDish`, `VeganDish`) via `only` restrictions | rules over the derived ingredient categories |
| Incomplete recipes | open-world: not classified | explicit `partialDish` facts exclude them |
| Output | inferred hierarchy in Protégé, DL queries | CSV files in `datalog/results/` |

## Project context

- **Course rules:** at least a 5.5 is needed to pass; the project is 35% of the grade. Full
  spec in [`assignment/the-project.md`](assignment/the-project.md), rules in
  [`assignment/course-rules.md`](assignment/course-rules.md).
- **GenAI:** no GenAI text in the report. GenAI may help with code and scripts, and every use
  must be logged in [`AI_USE.md`](AI_USE.md).
- **Version history:** commit early and often; the final submission needs a screenshot of the
  commit history.
- **Domain history:** the domain was changed from diseases to food on 2026-11-14.

| Date | Milestone |
|---|---|
| 2026-11-20 | Initial report (ungraded, required) |
| 2026-11-27 | Peer review of two initial reports |
| 2026-12-04 | Knowledge bases + final report |
| 2026-12-11 | Peer review of two final reports |
