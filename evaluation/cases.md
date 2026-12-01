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

E13 checks cuisine similarity only, not a person's full recommendation set; E07 checks V's full profile.
E15: EMPTY means lamb is not certain, not that lamb is excluded.
E16: EMPTY means no dish has a known pesto ingredient, not that everyone dislikes pesto.

E18 requires both restrictions. Dairy-free alone is not enough.
E20: Eggplant and Meat are disjoint categories, so the two OWL restrictions require different ingredients, matching suggestBoth here.
