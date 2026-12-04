# Report assets

Every measured value in the final report is regenerated from the two knowledge bases:

```sh
python report/generate_assets.py
```

It runs HermiT (through Protégé's bundled Java, see `tools/owl/`) and Nemo, and writes
`report/generated/`:

| File | Used in the report for |
|---|---|
| `numbers.tex` | counts, CQ results, timings and the suggestion bar-chart coordinates (`\nDishes`, `\tHermit`, `\owlSuggestCoords`, ...) |
| `matrix.tex` | the rows of the appendix table "Classification of All Dishes" |

To check an existing report before submission, point it at the report's `numbers.tex`; the
appendix table is compared too when `appendix.tex` sits next to it:

```sh
python report/generate_assets.py --check path/to/report/numbers.tex
```

It lists every value that differs and exits non-zero if a count or table row is stale.
Timings are listed but never fail the check, since they vary per run and machine.
Prose macros (`\likedByResult`, `\suggestionFinding`, `\nemoPartialResult`) describe
experiments and stay hand-written. The per-case evaluation table is produced by
`evaluation/evaluate.py`.

Counting convention: an ingredient category is a class with subclasses under `Ingredient`,
except Bread, Cheese, Lamb and Rice, which recipes use directly and which the report
therefore counts as ingredients.
