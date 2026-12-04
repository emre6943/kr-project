# Queries and filters

Questions and expected answers are in [observations.csv](observations.csv).
Run the OWL expression in backticks; apply any filter to the returned dishes.
Nemo files are in `datalog/results/`.

| ID | OWL DL Query / result filter | Nemo export / result filter |
|---|---|---|
| E01 | `VeganDish` | veganDish.csv: all rows |
| E02 | `VegetarianDish`; keep only BalKaymak and PannaCotta | vegetarianDish.csv: restrict to BalKaymak and PannaCotta |
| E03 | `VegetarianDish`; keep only TuscanChicken and HummusWithVegetables | vegetarianDish.csv: restrict to TuscanChicken and HummusWithVegetables |
| E04 | `Dish and (hasIngredient some Mushroom) and (hasIngredient some Cheese)` | containsIngredient.csv: intersect dishes with second column Mushroom and dishes with second column Cheese |
| E05 | `SuggestionForSaketh` | vegetarianSuggestion.csv: first column Saketh, return second column |
| E06 | `SuggestionForAnshulRao` | vegetarianSuggestion.csv: first column AnshulRao, return second column |
| E07 | `SuggestionForV` | suggest.csv: first column V, return second column |
| E08 | `LactoseFreeDish`; keep only FishAndChips, PaneerCurry and TuscanChicken | lactoseFreeDish.csv: restrict to FishAndChips, PaneerCurry and TuscanChicken |
| E09 | `NutFreeDish`; keep only Baklava, PaneerCurry and HummusWithVegetables | nutFreeDish.csv: restrict to Baklava, PaneerCurry and HummusWithVegetables |
| E10 | Not implemented (`N/A`) | safeSuggestion.csv: first column TestPerson, return second column |
| E11 | `MeatDish` | containsIngredient.csv: second column Meat, return first column |
| E12 | `VegetarianDish and (hasIngredient some Tomato)` | Intersect vegetarianDish.csv with dishes having second column Tomato in containsIngredient.csv |
| E13 | `ItalianDish`; exclude SpaghettiBolognese | sameCuisine.csv: first column SpaghettiBolognese, return second column |
| E14 | `Dish and (hasIngredient some Lamb)` | containsIngredient.csv: second column Lamb, return first column |
| E15 | `Dish and (hasIngredient some Lamb)`; keep only Iskender | containsIngredient.csv: first column Iskender and second column Lamb; return first column (do not use mayContain.csv) |
| E16 | `Dish and (hasIngredient some Pesto)` | containsIngredient.csv: second column Pesto, return first column |
| E17 | `VegetarianDish` | vegetarianDish.csv: all rows |
| E18 | `LactoseFreeDish and NutFreeDish`; keep only Baklava, PaneerCurry, FishAndChips and HummusWithVegetables | Intersect lactoseFreeDish.csv with nutFreeDish.csv; keep only Baklava, PaneerCurry, FishAndChips and HummusWithVegetables |
| E19 | `VeganDish`; keep only BalKaymak, PannaCotta and Chole | veganDish.csv: restrict to BalKaymak, PannaCotta and Chole |
| E20 | `Dish and (hasIngredient some Eggplant) and (hasIngredient some Meat)` | suggestBoth.csv: first column Emre, return second column |
| E21 | `VeganDish and (hasIngredient some Cheese)`; check equivalence to `owl:Nothing` (see below) | Not implemented: the current program does not check class satisfiability (`N/A`) |
| E22 | `TurkishDish and ItalianDish`; check equivalence to `owl:Nothing` (see below) | Not implemented: the current program does not check class satisfiability (`N/A`) |
| E23 | `Dish and (hasMainIngredient some Meat)` | mainIngredient.csv: keep rows whose second column occurs in meat.csv, return first column |
| E24 | `VeganDish`; keep only TuscanChicken and HummusWithVegetables | veganDish.csv: restrict to TuscanChicken and HummusWithVegetables |

E13 checks cuisine similarity only, not a person's full recommendation set; E07 checks V's full profile.
E15: EMPTY means lamb is not certain, not that lamb is excluded.
E16: EMPTY means no dish has a known pesto ingredient, not that everyone dislikes pesto.

E18 requires both restrictions. Dairy-free alone is not enough.
E20: Eggplant and Meat are disjoint categories, so the two OWL restrictions require different ingredients, matching suggestBoth here.

E21/E22 are **satisfiability checks**, not dish-list queries. In DL Query request
**Equivalent classes** for the expression and check whether `owl:Nothing` is returned.
Record `UNSATISFIABLE` if equivalence is confirmed; `SATISFIABLE` if HermiT confirms
satisfiability. No named subclasses alone do not prove unsatisfiability. For Datalog,
record `N/A`: absence of matching facts is not a class-satisfiability check.

E23 deliberately has different expected sets. OWL entails a meat main ingredient for
Iskender from Lamb OR Beef. Datalog records the certain ingredient RedMeat and possible
choices, but no mainIngredient for Iskender. This is a representation difference in
our implementations, not an unexplained reasoning error.
E24 tests the current incomplete-recipe handling; it does not compare a program without its guard.

## Report question coverage

| Report CQ | Evaluation cases |
|---|---|
| CQ1: individual vegetarian/vegan classification | E02, E19 |
| CQ2: all vegetarian/vegan dishes | E17, E01 |
| CQ3: vegan dish with cheese possible? | E21 |
| CQ4: Turkish and Italian possible? | E22 |
| CQ5: dairy/tree-nut restrictions | E08, E09, E18 |
| CQ6: two liked ingredients | E04, E20 |
| CQ7: vegetarian person's preferences | E05, E06, E12 |
| CQ8: recommendations from liked dishes | E06, E07; E13 isolates cuisine similarity |
| CQ9: personal allergy/dislike filtering | E10 |
| CQ10: meat as main ingredient | E23 |
| CQ11: incomplete recipe vegan? | E24 |

CQ5 cases check selected dishes, not the report's complete 17/40 result counts.
Confirm those counts separately using all rows of lactoseFreeDish.csv/nutFreeDish.csv
and all concrete subclasses of LactoseFreeDish/NutFreeDish in HermiT.
