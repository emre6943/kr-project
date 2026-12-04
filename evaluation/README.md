# Evaluation

Check whether OWL and Datalog return the expected answers, and how they answer each question.

## Automatic run

From the repository root:

```sh
python evaluation/evaluate.py
```

It runs every case in both formalisms: the DL queries below in HermiT, using the Java, OWL API
and HermiT bundled with Protégé (no JDK needed), and the Nemo filters on a fresh
`datalog/test_nemo.py` run. It fills in the `actual` column of `observations.csv`, writes
[summary.md](summary.md) (match table plus the CQ5 totals) and exits non-zero if any case
differs from `expected`. If Protégé is not in its default location, pass
`--protege PATH` (the folder holding `bundles/` and `plugins/`; on macOS
`Protégé.app/Contents`). After editing `tools/owl/DLQuery.java`, run once with `--rebuild`
(needs a JDK 11+).

## Manual check

1. Open [observations.csv](observations.csv). Each question has two rows: OWL and Datalog.
   Review `expected` against the recipes before checking results.
2. Find the query or CSV filter for its ID (E01-E24) in [cases.md](cases.md).
3. **OWL:** open `ontology/food.omn` in Protege, start HermiT, then use **DL Query**.
   Select **Subclasses**, disable **Direct** and execute the query.
   Exception: E21/E22 check class satisfiability; follow their instructions in `cases.md`.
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
| `expected` | Expected dish names, or `UNSATISFIABLE` for E21/E22 |
| `mode` | General query/rule, person-specific manual profile, satisfiability check, or outside implementation |
| `actual` | Returned names; `EMPTY` = no dishes; `UNSATISFIABLE`/`SATISFIABLE` for E21/E22; `N/A` = not implemented; blank = not checked |

E10 is not implemented in OWL; E21/E22 are not implemented in Datalog.
Use `N/A`, not a wrong or empty answer. Expected results describe the target answer;
`N/A` records missing implementation. E23 has different expected sets by design (see `cases.md`).
An empty result for an incomplete recipe means its diet is unknown, not disproved.

E10 uses an allergy to Cream specifically, not all dairy, and a dislike of Cheese.
Modes describe the current implementation; matching answers do not prove equal modelling effort.
