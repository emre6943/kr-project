# AI use log

The course requires every use of generative AI to be recorded and disclosed in the report.
One row per use.

| Date | Tool | Use                                                                                   |
|---|---|---------------------------------------------------------------------------------------|
| 2026-11-06 | Claude | Set up the repository; copied the assignment text from Canvas                         |
| 2026-11-09 | Claude | Surveyed data sources and drafted a vocabulary for the earlier diseases domain (since removed) |
| 2026-11-14 | Claude | Refreshed the assignment copy; removed the diseases material                          |
| 2026-11-14 | Claude | Wrote the OWL ontology `ontology/food.omn` (ingredients, dishes, defined classes) and checked it with HermiT |
| 2026-11-14 | Claude | Wrote `ontology/README.md` and parts of `README.md`                                   |
| 2026-11-15 | Claude | Added the people layer to the ontology; tidied the docs                               |
| 2026-11-15 | Claude | Added the sub-property `hasMainIngredient` (⊑ `hasIngredient`), main ingredients for 11 dishes, and the defined classes `LambDish` and `VegetableBasedDish` |
| 2026-11-16 | Codex | Checking compatibility of added food preferences to the rest of code schema           |
| 2026-11-16 | Codex | Reorganized food classes without changing their axioms, added manual DL queries with expected results |
| 2026-11-16 | AI Overleaf | Used assistant only to show format for Springer LNCS                                  |
| 2026-11-28 | GitHub Copilot | Added AnshulRao's Indian food preferences, detailed vegetarian dish recipes, IndianCuisine, and the SuggestionForAnshulRao OWL profile; updated project documentation and queries |
| 2026-11-28 | GitHub Copilot | Added a qualified minimum-cardinality OWL construct and updated ontology verification metrics/checklist documentation for live Protégé testing |
| 2026-11-28 | GitHub Copilot | Started the second formalism by creating a Nemo Datalog knowledge base and documentation for dishes, diets and recommendations |
| 2026-11-29 | GitHub Copilot | Expanded the Nemo knowledge base to more OWL dishes, added dish-family/shared-ingredient/main-ingredient rules, partial-dish handling and an automated pass/fail test script |
| 2026-11-29 | GitHub Copilot | Added Nemo allergy/dislike safety predicates and JSON evidence generation for reproducible report results |
| 2026-11-30 | Codex | Made the Nemo test runner portable across Windows, macOS and Linux. configurable paths|
| 2026-11-30 | Codex | Aligned Datalog recipes and preferences with OWL, preserved Iskender uncertainty, fixed family/category recommendations and partial-recipe safety |
| 2026-11-30 | Claude | Reviewed the OWL and Nemo knowledge bases with HermiT and Nemo; added a Spice category and vegetable disjointness, narrowed SuggestionForAnshulRao to main ingredients, removed shared-ingredient similarity from the Nemo rules, and recorded observed results in the docs |
| 2026-11-30 | Claude | Made `hasCuisine` functional (fifth construct beyond ALC) and replaced the flat Datalog category facts with an `isA` hierarchy and a recursive `subsumedBy` rule; checked with HermiT and Nemo |
| 2026-11-30 | Claude | Added the Nut category, Baklava, and the LactoseFreeDish / NutFreeDish classes to OWL and Datalog; added the liked-family cuisine rule and the suggestBoth rule; checked that HermiT and Nemo agree |
| 2026-12-01 | Claude | Reviewed both knowledge bases again with HermiT and Nemo. OWL: Paneer under Cheese, basil in the Margherita, Kokorec's main ingredient, an inverse-property axiom on BurgerBun, Turkish cuisine in SuggestionForEmre. Datalog: one general containsIngredient rule over the full hierarchy, plant hierarchy facts, vegan defined positively, safeSuggestion respects the diet, removed the extra tomato from AdanaKebab. Added salt and water (Mineral), sugar and vegetable oil to both knowledge bases and to the recipes they define; added honey and gelatine (OtherAnimalProduct), caviar, turmeric and the dishes BalKaymak and PannaCotta, with test assertions. Updated the docs with the observed results |
