# Evaluation

Check whether OWL and Datalog return the expected answers, and how they answer each question.

1. Open [observations.csv](observations.csv). Each question has two rows: OWL and Datalog.
   Review `expected` against the recipes before checking results.
2. Find the query or CSV filter for its ID (E01-E20) in [cases.md](cases.md).
3. **OWL:** open `ontology/food.omn` in Protege, start HermiT, then use **DL Query**.
   Select **Subclasses**, disable **Direct** and execute the query.
   Record concrete dishes only; ignore families, diet classes and `owl:Nothing`.
   Where the case lists a limited set of dishes, keep only those.
4. **Datalog:** run `python datalog/test_nemo.py` from the repository root.
   Read the indicated file in `datalog/results/` and apply the filter from `cases.md`.
5. Enter the returned names in `actual`, separated by semicolons. Compare with
   `expected`; name order does not matter.

| CSV column | Meaning |
|---|---|
| `case_id`, `question` | Test ID and question |
| `formalism` | OWL or Datalog |
| `expected` | Expected dish names |
| `mode` | General query/rule, person-specific manual profile, or outside implementation |
| `actual` | Returned names; `EMPTY` = no dishes, blank = not checked |

E10 is not implemented in OWL: enter `N/A` in `actual`. Do not count it as a wrong answer.
An empty result for an incomplete recipe means its diet is unknown, not disproved.

E10 uses an allergy to Cream specifically, not all dairy, and a dislike of Cheese.
Modes describe the current implementation; matching answers do not prove equal modelling effort.
