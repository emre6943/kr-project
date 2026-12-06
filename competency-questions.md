# Competency questions

Domain: **food**: ingredients and their categories, dishes made from them, and what people like.
The knowledge base should answer what a person might enjoy.

## Purpose and scope

Competency questions are the questions the knowledge base must be able to answer. They fix what
we model (so we do not add terms nobody needs) and give us something concrete to test both
formalisms against. The questions below drive the ontology (`ontology/food.omn`), the Datalog
program (`datalog/food.rls`) and the evaluation cases (`evaluation/cases.md`).

Every question must be answerable by **logical reasoning**: no ratings, scores, calories or
"similar taste" measures, because the spec rules out probabilistic, fuzzy and numeric domains.

**Terminology.** *Known to be X* means X is derivable from the recipes. A dish with an
**incomplete recipe** (not all of its ingredients are listed) is never classified as vegetarian,
vegan or safe, because an unlisted ingredient might break the restriction. An empty answer for
such a dish therefore means "unknown", not "disproved". In OWL this comes from closure axioms
(`hasIngredient only ...`); in Datalog from the `partialDish` facts.

## Diets

1. Is dish X vegan? Is it vegetarian?
2. Which dishes are vegan? Which are vegetarian?

*Why:* diet classification is the basic filter for everything else. It needs category
reasoning: a dish is vegetarian only if none of its ingredients falls under `Meat` or
`Seafood`, even when the ingredient is a sub-category (lamb intestine → lamb → red meat → meat).
*Example:* Chole is vegan; BalKaymak (honey and cream) and PannaCotta (gelatine and cream) are
not.

## Suggestions from liked ingredients

3. A likes ingredients X and Y. Which dishes could A enjoy?
4. A is vegetarian and likes X. Which dishes could A enjoy?

*Why:* the core recommendation task. Question 3 asks for dishes that contain two different
liked ingredients together; question 4 combines a liked ingredient with the person's diet.
*Example:* a person who likes mushrooms and cheese gets MushroomPizza and MushroomRisotto;
a person who likes eggplant and meat gets Karniyarik.

## Suggestions from liked dishes

5. A likes dish X. Which other dishes could A enjoy?
   "Similar" has to be a logical notion, for example sharing a main ingredient or belonging to
   the same family (kebab, börek) or cuisine. A similarity score is out of scope.

*Why:* people often name a dish they like rather than an ingredient, so the system has to
generalise from the dish to related ones using only explicit structure.
*Example:* a person who likes Spaghetti is suggested the Italian dishes.

## Dietary restrictions

6. Which dishes are safe for someone with lactose intolerance? With a tree-nut allergy?
7. Which dishes are safe for a person allergic to or disliking ingredient X?

*Why:* restrictions are exclusion rules, the counterpart of the suggestion questions: a
dish must be left out if it contains, or might contain, the ingredient. Question 6 is about
a type of restriction (all dishes); question 7 is about one person's allergies and dislikes.
*Example:* PaneerCurry is not lactose-free; FishAndChips is both lactose-free and nut-free.

## Additional checks used in the evaluation

These are not separate user-facing questions. They test reasoning the main questions depend
on, and they appear as evaluation cases (see the table below).

- Which dishes contain meat, or lamb specifically? (category and ingredient lookup)
- Which dishes have meat as their main ingredient?
- Can a vegan dish contain cheese? Can a dish be both Turkish and Italian? These are
  **satisfiability** checks: the answer is "no" if the model's axioms make the combination
  contradictory.

## Which evaluation cases cover which question

| Question | Evaluation cases (see [`evaluation/cases.md`](evaluation/cases.md)) |
|---|---|
| 1 | E02, E03, E19, E24 |
| 2 | E01, E17 |
| 3 | E04, E20 |
| 4 | E05, E06, E12 |
| 5 | E07, E13 |
| 6 | E08, E09, E18 |
| 7 | E10 |
| Additional checks | E11, E14, E15, E16, E21, E22, E23 |

## Feasibility notes

How each question is answered in the two formalisms.

- 1–2 work in OWL directly (closure axioms plus defined classes `VegetarianDish`, `VeganDish`).
- 3 ("X and Y" together) is a DL query in OWL (`Dish and (hasIngredient some X) and
  (hasIngredient some Y)`) and one general rule in Datalog (`suggestBoth`). For a specific
  person, OWL needs one manually defined "profile" class per person (e.g. `SuggestionForV`);
  Datalog needs no per-person work.
- 4 works in OWL as a DL query (`VegetarianDish and (hasIngredient some X)`) or through the
  person's profile class, and as one general rule in Datalog (`vegetarianSuggestion`).
- 5 is awkward in OWL: dishes are classes, so OWL cannot go from a liked dish to its
  ingredients and on to other dishes. It is handled through the person's profile class and is
  natural in Datalog (`sameCuisine`, `sameFamily`, `sameMainIngredient`).
- 6 works in both (`LactoseFreeDish`, `NutFreeDish`; `lactoseFreeDish`, `nutFreeDish`), with
  the same closure-axiom caveat as for vegetarian.
- 7 is per person, so it is Datalog only (`safeSuggestion`).
- The satisfiability checks (can a vegan dish contain cheese?) are OWL only: Datalog has no
  notion of class satisfiability, and the absence of matching facts does not prove one.

## Later

- Halal is deliberately excluded: it depends on slaughter and certification, not on
  ingredients, so it cannot be inferred from this model.
