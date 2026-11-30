# Manual ontology regression checks

Open food.omn in Protege, select HermiT, and start the reasoner. Confirm that the
ontology is consistent and that no named class other than owl:Nothing is unsatisfiable.
In the DL Query tab, enter each expression below. Select Subclasses and disable
Direct to include indirect subclasses. Ignore owl:Nothing in result comparisons.

These results are expected from the current axioms; they have not yet been verified
with HermiT. This is a manual checklist, not an automated test suite.

## Suggestion profiles

| DL Query | Expected concrete dish subclasses (complete set) |
|---|---|
| `SuggestionForV` | MargheritaPizza, MushroomPizza, SpaghettiBolognese, MushroomRisotto, TuscanChicken, HummusWithVegetables |
| `SuggestionForSaketh` | PatatesliBorek, PatatesliGozleme, IspanakliBorek, IspanakliGozleme, AlooGobi, PalakPaneer, VegBiryani |
| `SuggestionForEmre` | AdanaKebab, Beyti, Cheeseburger, Hamburger, Iskender, Karniyarik, KiymaliBorek, KiymaliGozleme, Kokorec, SpaghettiBolognese, Steak, Tandir, TuscanChicken, ImamBayildi, ChickpeaBurger |

The V query should additionally return the named categories Pizza, Spaghetti and
ItalianDish. The Emre query should additionally return MeatDish, Kebab and Burger.
These categories are not extra concrete recipes. No other named categories are expected.
FishAndChips must not be inferred as a suggestion for Saketh.

## Diet and ingredient checks

| DL Query | Expected concrete dish subclasses (complete set) |
|---|---|
| `VeganDish` | ChickpeaBurger, ImamBayildi, PatatesliBorek, PatatesliGozleme, Chole, Rajma, DalTadka, AlooGobi |
| `Spaghetti` | SpaghettiBolognese |
| `Dish and (hasIngredient some Chicken)` | TuscanChicken |
| `Dish and (hasIngredient some Pesto)` | None |

There is no recipe with an asserted pesto ingredient yet. V liking pesto does not
create such a recipe. TuscanChicken should also appear as a subclass of MeatDish.
HummusWithVegetables must not be inferred as VeganDish or VegetarianDish: without
a closure axiom its additional ingredients are unknown. Lack of classification
is not proof that it is non-vegan or non-vegetarian.

## AnshulRao Indian preference checks

| DL Query | Expected concrete dish subclasses (complete set) |
|---|---|
| `SuggestionForAnshulRao` | PaneerCurry, VegBiryani, TomatoSoup, Chole, Rajma, DalTadka, AlooGobi, PalakPaneer, plus any other closed vegetarian dish assigned to IndianCuisine or containing one of the profiled ingredients |
| `Dish and (hasCuisine value IndianCuisine)` | PaneerCurry, VegBiryani, TomatoSoup, Chole, Rajma, DalTadka, AlooGobi, PalakPaneer |
| `VeganDish` | The eight dishes only if every ingredient is in PlantIngredient or Mushroom; paneer, yogurt and cream are dairy, so dairy-containing dishes are not vegan. |
| `VegetarianDish` | PaneerCurry, VegBiryani, TomatoSoup, Chole, Rajma, DalTadka, AlooGobi, and PalakPaneer are expected under the closure axioms. |

For likes instance checks:

- `Person and (likes some PaneerCurry)` should return `AnshulRao` only.
- `Person and (likes some VegBiryani)` should return `AnshulRao` only.
- `Person and (likes some TomatoSoup)` should return `AnshulRao` only.
- `Person and (likes some Chole)` should return `AnshulRao` only.
- `Person and (likes some Rajma)` should return `AnshulRao` only.
- `Person and (likes some DalTadka)` should return `AnshulRao` only.
- `Person and (likes some AlooGobi)` should return `AnshulRao` only.
- `Person and (likes some PalakPaneer)` should return `AnshulRao` only.

Run HermiT before relying on these results. Closed recipes with dairy are vegetarian but not vegan.

## Liked foods

For `Person and (likes some Pesto)`, select Instances: expect V only.
For `Person and (likes some Spaghetti)`, select Instances: expect V only.
These instance queries check the likes assertions, independently of suggestion profiles.

## Beyond-ALC cardinality check

Run this DL query with `Subclasses` selected:

```text
MultiIngredientVegetableDish
```

A concrete dish is expected only if at least three distinct vegetable fillers are entailed.
The concrete vegetable classes are now pairwise disjoint, so restrictions to three different such classes establish distinctness. For example, ImamBayildi requires Onion, Tomato and Garlic (as well as Eggplant).
Record the actual returned dishes after HermiT classification.

## Live verification status

The following values must be copied from the live Protégé/HermiT session:

- Consistency status
- Unsatisfiable named classes
- HermiT reasoning/classification time
- Actual `SuggestionForAnshulRao` subclasses
- Actual `VegetarianDish` subclasses
- Actual `VeganDish` subclasses
- Actual `IndianDish` subclasses
- Actual `MultiIngredientVegetableDish` subclasses

This file contains expected results, not a substitute for screenshots or the live reasoner. Capture the Protégé screenshots and replace expectation-only notes with observed results before submission.