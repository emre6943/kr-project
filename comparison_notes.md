# Comparing OWL and Datalog on the food knowledge base

The same domain (dishes, ingredients, cuisines, people's likes, diets and allergies) is modelled
twice: in OWL ([`ontology/food.omn`](../ontology/food.omn), checked with HermiT in Protégé) and
in Datalog ([`datalog/food.rls`](../datalog/food.rls), run with Nemo). Both are tested against the
same cases, E01-E24 ([`evaluation/cases.md`](../evaluation/cases.md)). This page collects what
that comparison showed. The measured numbers come from
[`report/generated/numbers.tex`](../report/generated/numbers.tex), so re-run
`python report/generate_assets.py` if the knowledge bases change.

## At a glance

| Aspect | OWL (HermiT) | Datalog (Nemo) |
|---|---|---|
| World assumption | Open world: what is not stated is unknown | Closed world: what is not derivable is false (negation as failure, `~`) |
| Ingredient categories | Subclass axioms; HermiT classifies | `isA` facts plus the recursive rule `subsumedBy` |
| Does a dish contain meat? | `MeatDish ≡ Dish and (hasIngredient some Meat)` | `containsIngredient(?Dish,?Category)` over `kindOf` |
| Vegetarian dishes | `Dish and (hasIngredient only (not (Meat or Seafood or Gelatine)))` | Complete recipe, and no meat, seafood or gelatine, `~partialDish` |
| Vegan dishes | `hasIngredient only (PlantIngredient or Mushroom or Mineral)` | `veganIngredient` defined positively; `~nonVeganDish` |
| Incomplete recipes | Never classified: no closure axiom, so unknown | Explicit `partialDish` facts exclude the dish |
| Disjunction (Iskender: lamb or beef) | `hasMainIngredient some (Lamb or Beef)`, entailed | `possibleIngredient` facts; only the common category is certain |
| Per-person suggestions | One hand-written profile class per person (`SuggestionForV`) | General rules `suggest`, `safeSuggestion`, no per-person work |
| Allergies and dislikes | Not modelled per person | `allergyViolation`, `dislikeViolation` |
| Satisfiability checks | Yes (E21, E22) | Not applicable |
| Output | Inferred hierarchy and DL Query in Protégé | CSV files in `datalog/results/` |

## How incomplete recipes are handled

This is the clearest difference between the two.

- **OWL.** `VegetarianDish` is a defined class with an `only` restriction. A dish is classified
  only if its recipe carries a closure axiom (`hasIngredient only (...)`). Without one, the open
  world assumption says an unlisted ingredient might be meat, so HermiT cannot conclude
  vegetarian. No extra work is needed: the reasoner's semantics do it.
- **Datalog.** Negation as failure would happily conclude "no meat is derivable, so
  vegetarian" for any recipe with missing ingredients. To stop this the program needs explicit
  `partialDish(TuscanChicken)` and `partialDish(HummusWithVegetables)` facts and a `~partialDish`
  guard in every classification rule (`vegetarianDish`, `veganDish`, `lactoseFreeDish`,
  `nutFreeDish`, `safeSuggestion`). The guard is manual and has to be maintained.
- **Evidence.** E03 and E24 test exactly this: both formalisms return `EMPTY` for the two
  incomplete dishes. Note that `EMPTY` means "not known to be vegetarian/vegan", not "known to
  contain meat".

## Case studies

### Question 5: from a liked dish to similar dishes

OWL cannot go from a liked dish to its ingredients and on to other dishes, because dishes are
classes and `likes` links a person to a food class (for example `likes some Pizza`). The
workaround is a manually maintained profile class, such as
`SuggestionForV ≡ Dish and (Pizza or Spaghetti or ... or (hasCuisine value ItalianCuisine))`.
It works (E07) but is written by hand and not derived from the person's `likes`.

In Datalog the same idea is a few general rules: `sameCuisine`, `sameFamily` and
`sameMainIngredient` define similarity, and `suggest` uses them for every person. Adding a
person means adding `likes` facts, not rules.

### Main ingredient of Iskender (E23)

Iskender's recipe says its main ingredient is lamb **or** beef. OWL entails that its main
ingredient is meat, because both alternatives are meat, so Iskender appears in
`Dish and (hasMainIngredient some Meat)`. Plain Datalog rules have no disjunction in their heads, so the
program records `RedMeat` as the certain ingredient and lists lamb and beef as
`possibleIngredient` facts. It has no `mainIngredient` for Iskender, so Iskender is missing
from the answer: 8 dishes in OWL, 7 in Datalog.

This is a representation difference, not a reasoning error, and E23 documents it by having
different expected sets for the two formalisms. The same representation is used for allergies:
`mayContain` lets an allergy to lamb or beef still exclude Iskender.

### What an empty answer means (E15, E16)

E15 asks which dishes certainly contain lamb: Iskender is excluded because lamb is possible,
not certain. E16 finds no dish with a known pesto ingredient. In both formalisms an empty
answer means "nothing is known", not "nothing exists". In Datalog the same applies to
`mayContain`, which is deliberately kept apart from `containsIngredient`.

### Defining the vegan classes

OWL defines `VeganDish` positively (all ingredients are plants, mushrooms or minerals), and the
Datalog rules mirror it with `veganIngredient`. An ingredient with no category, such as Pesto,
therefore blocks vegan classification in both. Vegetarian is the negative definition (no meat,
seafood or gelatine); honey is allowed, gelatine is not.

## What only one formalism does

| Only in OWL | Only in Datalog |
|---|---|
| **Satisfiability.** HermiT confirms that no dish can be both Turkish and Italian (`hasCuisine` is functional and the cuisines are different individuals, E22) or vegan and contain cheese (E21). | **Per-person safety.** `safeSuggestion` combines suggestions, diet, allergies and dislikes for any person (E10). |
| **Class hierarchy by classification.** The inferred hierarchy shows which classes are subsumed by which, with no rules to write. | **Transitive closure written out.** `subsumedBy` is an explicit recursive rule, so the derivation is visible and can be inspected in CSV. |
| **Disjunction in recipes.** Lamb-or-beef is entailed as meat. | **Dish-to-dish similarity** for liked dishes (question 5). |

E10 is therefore `N/A` in OWL, and E21/E22 are `N/A` in Datalog.

## Results

| | OWL | Datalog |
|---|---|---|
| Size | 161 classes, 473 axioms | 434 facts, 44 rules |
| Run time (one machine, Apple silicon) | 2.1 s: parsing, consistency check and classification | 76 ms: loading, reasoning (4 ms) and export |
| Cases E01-E24 | all implemented cases match their expected answers | all implemented cases match their expected answers |

Both formalisms agree on every case where both are implemented. The only deliberate difference in
expected sets is E23 (see above). The two timings measure different things (full classification
in a JVM vs. a single query-less rule run), so they should not be read as a speed contest.
Absolute numbers are from the last run of `generate_assets.py` and vary by machine.

## Effort and maintainability

- **Adding a dish.** Both need the recipe. OWL needs a class with `hasIngredient some` axioms
  and a closure axiom (and optionally a family axiom); Datalog needs a `Dish` fact,
  `ingredient` facts and a family and cuisine fact. In Datalog the diet classes update
  automatically; in OWL they update on reclassification.
- **Adding a person.** Datalog: `likes`, `allergicTo`, `dislikes` and `vegetarianPerson` facts.
  OWL: also a new `SuggestionFor...` class, which duplicates what the likes already say, so the
  profile and the likes can drift apart. This is the biggest maintenance cost in OWL.
- **Keeping the two in sync.** Every recipe and category exists twice. The Datalog `isA`
  facts mirror the OWL subclass axioms by hand, so a change in one must be repeated in the
  other. `evaluation/evaluate.py` is the safety net that catches divergence.
- **Debugging.** Datalog is easier to inspect: every derived predicate has a CSV file. In OWL,
  an unexpected classification needs an explanation from the reasoner, and an unsatisfiable
  class makes the whole hierarchy suspect.
- Matching answers do not prove equal modelling effort (see
  [`evaluation/README.md`](../evaluation/README.md)): the OWL answers needed profile classes
  and closure axioms that Datalog did not.

## Conclusion

OWL is the better fit when the question is about **classes and what must follow from them**:
classification, defined diet classes, disjointness and satisfiability. Its open-world reading
handles missing information safely without extra code. Datalog is the better fit when the
question is about **individuals and what can be computed from facts**: per-person suggestions,
allergy and dislike filtering, and similarity between named dishes. Its closed-world reading is
convenient, but incomplete knowledge has to be marked by hand. For a recommender, the two
complement each other: OWL decides what a dish *is*, Datalog decides what to *offer a person*.
