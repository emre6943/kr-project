# Evaluation results

| Measure | OWL / HermiT | Datalog / Nemo |
|---|---:|---:|
| Total cases | 24 | 24 |
| Supported and checked | 23 | 22 |
| Exact matches with implementation-specific expectations | 23/23 | 22/22 |
| Not implemented | 1 (E10) | 2 (E21, E22) |

| Cross-implementation comparison | Result |
|---|---|
| Cases supported by both | 21 |
| Identical answers | 20/21 |
| Different answers | E23: OWL returns 8 dishes; Datalog returns 7 (Iskender absent) |

