# Food knowledge base (Datalog)

`food.rls` contains dishes, ingredients, preferences and rules for diet classification
and food recommendations. Nemo runs the rules and exports CSV files to `results/`.

## Requirements

- Python 3 (no additional Python packages).
- [Nemo 0.10.1](https://github.com/knowsys/nemo/releases/tag/v0.10.1) for your OS and CPU.
  Extract the release into `tools/nemo/` at the repository root, keeping its folder name.

## Run

From the repository root:

```sh
python datalog/test_nemo.py
```

Use `python3` if that is your Python command. The script finds Nemo automatically,
regenerates `results/` and runs the checks. Success ends with `PASS: Nemo Datalog tests completed`.
You can also run this file directly in PyCharm.

If Nemo is installed elsewhere, provide its executable path:

```sh
python datalog/test_nemo.py --nemo "path/to/nmo.exe"
```

On macOS/Linux the executable is named `nmo`.

## CSV columns

Files have no header. Each row is one fact; columns follow the order below.

| File in `results/` | Columns, in order |
|---|---|
| `Dish.csv` | dish |
| `ingredient.csv`, `containsIngredient.csv` | dish, ingredient |
| `mainIngredient.csv` | dish, main ingredient |
| `cuisine.csv` | dish, cuisine |
| `family.csv` | family (e.g. Pizza), dish |
| `meat.csv`, `seafood.csv`, `dairy.csv`, `egg.csv`, `mushroom.csv` | ingredient in that category, derived from `isA` |
| `subsumedBy.csv` | ingredient or category, every category above it (recursive closure of `isA`) |
| `kindOf.csv` | like `subsumedBy`, plus every ingredient paired with itself |
| `partialDish.csv` | dish with an incomplete recipe |
| `containsIngredient.csv` also lists | dish, every category above each ingredient |
| `mayContain.csv` | dish, ingredient or category it might contain (Iskender: lamb or beef) |
| `vegetarianDish.csv`, `veganDish.csv` | dish classified under that diet |
| `vegetarianPerson.csv` | vegetarian person |
| `likes.csv` | person, liked ingredient or dish |
| `allergicTo.csv`, `dislikes.csv` | person, ingredient |
| `allergyViolation.csv`, `dislikeViolation.csv` | person, dish containing (or possibly containing) a conflicting ingredient |
| `dietViolation.csv` | vegetarian person, dish not known to be vegetarian |
| `suggest.csv` | person, recommended dish |
| `vegetarianSuggestion.csv` | vegetarian person, recommended vegetarian dish |
| `safeSuggestion.csv` | person, recommended dish with no diet, allergy or dislike conflict |
| `vegetarianSafeSuggestion.csv` | vegetarian person, recommended vegetarian dish with no known conflict |
| `sameCuisine.csv`, `sameFamily.csv`, `sameMainIngredient.csv` | dish 1, dish 2 sharing the feature named in the filename |

For example, `AnshulRao,AlooGobi` in `vegetarianSuggestion.csv` means that
AlooGobi is a vegetarian recommendation for AnshulRao. Incomplete recipes are
excluded from vegetarian/vegan classification and from safe recommendations.
For Iskender, `RedMeat` records the certain category; the choice of lamb or beef is unknown.

`evidence.py` creates `evidence.json`, a summary of selected CSV results:

```sh
python datalog/evidence.py
```

## Recursive rule

Ingredient categories are not flat facts. `isA(Sub, Super)` mirrors the OWL subclass axioms
(`LambIntestine` → `Lamb` → `RedMeat` → `Meat`), and the recursive rule

```text
subsumedBy(?Sub,?Top) :- isA(?Sub,?Super), subsumedBy(?Super,?Top).
```

computes its transitive closure. `meat`, `seafood`, `dairy`, `egg` and `mushroom` are derived
from it, so Kokorec is classified as a meat dish without any `meat(LambIntestine)` fact.

## Restrictions and "X and Y" questions

- `lactoseFreeDish` and `nutFreeDish` mirror the OWL classes `LactoseFreeDish` and
  `NutFreeDish`, and return the same dishes.
- `suggestBoth(Person, Dish)`: the dish contains two different things the person likes, e.g.
  Emre (eggplant, meat) gets Karniyarik. A person liking mushrooms and cheese gets MushroomPizza
  and MushroomRisotto.
- A liked family also suggests dishes of its members' cuisine: V likes Spaghetti, so she gets
  the Italian dishes, the same six HermiT puts under `SuggestionForV`.
