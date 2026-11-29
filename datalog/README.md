# Nemo Datalog — food knowledge base

This folder contains the second formalism required by the project: Datalog implemented with Nemo.

## Files

- `food.rls` — facts and rules
- `README.md` — setup, run commands and expected examples

## Installation

Install Nemo according to the course setup or from the project's official release page:

- https://github.com/knowsys/nemo

After installation, confirm the executable is available:

```sh
nemo --help
```

## Run

From the repository root:

```sh
nemo datalog/food.rls
```

Alternative executable names used on some Nemo releases may be `nemo-cli` or `nemo.exe`. Use the command printed by the installed package.

## Main predicates

- `Dish(Dish)` — all represented dishes
- `ingredient(Dish, Ingredient)` — dish membership
- `cuisine(Dish, Cuisine)` — dish cuisine
- `likes(Person, Food)` — liked ingredient or dish
- `vegetarianDish(Dish)` — dish inferred without meat or seafood
- `veganDish(Dish)` — dish with no meat, seafood or dairy
- `suggest(Person, Dish)` — general suggestions
- `vegetarianSuggestion(Person, Dish)` — suggestions filtered for vegetarian people
- `sameCuisine(Dish1, Dish2)` — dishes from the same cuisine

## Allergy and dislike support

The Nemo KB includes optional general safety predicates:

- `allergicTo(Person, Ingredient)`;
- `dislikes(Person, Ingredient)`;
- `allergyViolation(Person, Dish)`;
- `dislikeViolation(Person, Dish)`;
- `safeSuggestion(Person, Dish)`;
- `vegetarianSafeSuggestion(Person, Dish)`.

`TestPerson` is only an explicit test case. It likes TomatoSoup and is allergic to Cream, so TomatoSoup must not appear in `safeSuggestion(TestPerson, Dish)`. This demonstrates that safety filtering can be implemented without changing the general `suggest` rules.

## Main inference example

```text
vegetarianSuggestion(AnshulRao, ?Dish)
```

The implemented rules first find dishes suggested to AnshulRao from likes or cuisine, then retain only dishes inferred as vegetarian.

## Expected AnshulRao suggestions

Direct likes are the eight Indian dishes:

- PaneerCurry
- VegBiryani
- TomatoSoup
- Chole
- Rajma
- DalTadka
- AlooGobi
- PalakPaneer

The Indian-cuisine rule may also add matching Indian dishes.

## Important semantic difference

OWL uses an open-world workaround: a separate profile class is maintained per person. Nemo can derive recommendations with one general `suggest(Person, Dish)` rule and filter it by vegetarian status.

## Verification checklist

- The program loads without an arity or syntax error.
- `vegetarianDish(PaneerCurry)` is derived.
- `veganDish(PaneerCurry)` is not derived because Paneer and Cream are dairy.
- `vegetarianDish(SpaghettiBolognese)` is not derived because it contains Beef.
- `suggest(AnshulRao, PaneerCurry)` is derived.
- `vegetarianSuggestion(AnshulRao, PaneerCurry)` is derived.
- The result for every person is derived by rules rather than a separate person-specific profile.

## Verified run — Nemo v0.10.1

The Apple Silicon release was downloaded and verified with SHA-256. The executable was stored locally at:

```text
tools/nemo/nemo_v0.10.1_aarch64-apple-darwin/nmo
```

Run and export inferred predicates with:

```sh
nmo datalog/food.rls --export idb --export-dir datalog/results --overwrite-results --report short
```

If `nmo` is not in `PATH`, use the workspace-relative executable path shown above.

### Observed execution

- Exit status: successful
- Reasoning time: 1 ms
- Total exported derived facts: 245
- Total facts printed in the IDB run: 112
- End-to-end result reporting time: 46 ms

### Verified vegetarianDish results

`AlooGobi`, `ChickpeaBurger`, `Chole`, `DalTadka`, `ImamBayildi`, `MargheritaPizza`, `MushroomPizza`, `PalakPaneer`, `PaneerCurry`, `Rajma`, `TomatoSoup`, and `VegBiryani`.

### Verified veganDish results

`AlooGobi`, `ChickpeaBurger`, `Chole`, `DalTadka`, `ImamBayildi`, and `Rajma`.

Dishes containing dairy, including `PaneerCurry`, `PalakPaneer`, `TomatoSoup`, and `VegBiryani`, are vegetarian but not vegan in this model.

### Verified AnshulRao result

The `vegetarianSuggestion(AnshulRao, Dish)` output contains exactly:

- `AlooGobi`
- `Chole`
- `DalTadka`
- `PalakPaneer`
- `PaneerCurry`
- `Rajma`
- `TomatoSoup`
- `VegBiryani`

### Verified report example

The inference chain is:

```text
likes(AnshulRao, PaneerCurry)
  -> suggest(AnshulRao, PaneerCurry)
  -> vegetarianDish(PaneerCurry)
  -> vegetarianSuggestion(AnshulRao, PaneerCurry)
```

This is a general rule-based inference. Unlike the OWL profile, the same rule can apply to every person.

## Expanded dish and similarity coverage

The program now covers the major OWL dishes, including kebabs, börek, gözleme, burgers, pizza, Indian dishes and several partial dishes.

The similarity rules derive:

- `sharedIngredient(Dish1, Dish2)`;
- `sameFamily(Dish1, Dish2)`;
- `sameMainIngredient(Dish1, Dish2)`;
- `sameCuisine(Dish1, Dish2)`.

The `suggest(Person, Dish)` rule uses these relations, liked ingredients and directly liked dishes. A vegetarian person is filtered to `vegetarianDish` through `vegetarianSuggestion(Person, Dish)`.

## Partial dishes

`TuscanChicken` and `HummusWithVegetables` are marked as `partialDish`. The diet rules require a dish not to be partial before vegetarian or vegan classification. This matches the OWL open-world approach: an incomplete recipe must not be assumed vegetarian or vegan.

## Automated Nemo test

Run:

```sh
python3 datalog/test_nemo.py
```

The test exports all IDB predicates and checks:

- PaneerCurry and AlooGobi are vegetarian;
- Chole and AlooGobi are vegan;
- PaneerCurry and PalakPaneer are not vegan;
- Menemen is not vegan because it contains ChickenEgg;
- SpaghettiBolognese and FishAndChips are not vegetarian;
- partial dishes are not vegetarian;
- AnshulRao receives all eight expected vegetarian Indian suggestions;
- kebab and burger dishes belong to the same dish family;
- main-ingredient similarity works.

A successful run ends with:

```text
PASS: Nemo Datalog tests completed
```
