# Manual ontology regression checks

Open food.omn in Protege, select HermiT, and start the reasoner. Confirm that the
ontology is consistent and that no named class other than owl:Nothing is unsatisfiable.
In the DL Query tab, enter each expression below. Select Subclasses and disable
Direct to include indirect subclasses. Ignore owl:Nothing in result comparisons.

These results were observed with HermiT (run through ROBOT 1.9.8) on 2026-12-01.
This is a manual checklist, not an automated test suite.

## Suggestion profiles

| DL Query | Expected concrete dish subclasses (complete set) |
|---|---|
| `SuggestionForV` | MargheritaPizza, MushroomPizza, SpaghettiBolognese, MushroomRisotto, PannaCotta, TuscanChicken, HummusWithVegetables |
| `SuggestionForSaketh` | PatatesliBorek, PatatesliGozleme, IspanakliBorek, IspanakliGozleme, AlooGobi, PalakPaneer, VegBiryani |
| `SuggestionForEmre` | the 22 Turkish dishes (all kebabs, börek and gözleme, Kokorec, Karniyarik, ImamBayildi, Menemen, MercimekCorbasi, Pilav, Baklava, BalKaymak), Cheeseburger, Hamburger, ChickpeaBurger, SpaghettiBolognese, Steak, TuscanChicken (28) |

The V query should additionally return the named categories Pizza, Spaghetti and
ItalianDish. The Emre query should additionally return MeatDish, LambDish, TurkishDish,
Kebab, Borek, Gozleme and Burger.
These categories are not extra concrete recipes. No other named categories are expected.
FishAndChips must not be inferred as a suggestion for Saketh.

Emre's profile includes the Turkish cuisine because he likes Iskender and Beyti, the same
way V's includes the Italian cuisine. Nemo's `suggest(Emre, ?Dish)` returns the same 28 dishes.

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

Observed with HermiT (ROBOT 1.9.8, `--include-indirect true`):

| DL Query (Subclasses) | Concrete dishes returned |
|---|---|
| `SuggestionForAnshulRao` | AlooGobi, ChickpeaBurger, Chole, DalTadka, MercimekCorbasi, PalakPaneer, PaneerCurry, Rajma, TomatoSoup, VegBiryani |
| `IndianDish` | AlooGobi, Chole, DalTadka, PalakPaneer, PaneerCurry, Rajma, TomatoSoup, VegBiryani |
| `VeganDish` | AlooGobi, ChickpeaBurger, Chole, DalTadka, ImamBayildi, PatatesliBorek, PatatesliGozleme, Rajma |
| `VegetarianDish` | all eight Indian dishes, plus 19 other closed vegetarian dishes (27 in total, including Baklava and BalKaymak) |

ChickpeaBurger and MercimekCorbasi are suggested because their main ingredient (chickpea,
lentil) is the main ingredient of a dish AnshulRao likes (Chole, DalTadka). Nemo's
`vegetarianSuggestion(AnshulRao, ?Dish)` returns the same ten dishes.

Of the Indian dishes, PaneerCurry, PalakPaneer, TomatoSoup (paneer or cream) and VegBiryani
(yogurt) are vegetarian but not vegan.

For likes instance checks:

- `Person and (likes some PaneerCurry)` should return `AnshulRao` only.
- `Person and (likes some VegBiryani)` should return `AnshulRao` only.
- `Person and (likes some TomatoSoup)` should return `AnshulRao` only.
- `Person and (likes some Chole)` should return `AnshulRao` only.
- `Person and (likes some Rajma)` should return `AnshulRao` only.
- `Person and (likes some DalTadka)` should return `AnshulRao` only.
- `Person and (likes some AlooGobi)` should return `AnshulRao` only.
- `Person and (likes some PalakPaneer)` should return `AnshulRao` only.


## Liked foods

For `Person and (likes some Pesto)`, select Instances: expect V only.
For `Person and (likes some Spaghetti)`, select Instances: expect V only.
These instance queries check the likes assertions, independently of suggestion profiles.

## Dietary restriction checks

| DL Query (Subclasses) | Concrete dishes returned |
|---|---|
| `LactoseFreeDish` | AdanaKebab, AlooGobi, ChickpeaBurger, Chole, DalTadka, FishAndChips, Hamburger, ImamBayildi, Karniyarik, KiymaliBorek, Kokorec, Menemen, PatatesliBorek, PatatesliGozleme, Rajma, SpaghettiBolognese, Tandir (17) |
| `NutFreeDish` | every closed dish except Baklava (40) |
| `Dish and (hasIngredient some Mushroom) and (hasIngredient some Cheese)` | MushroomPizza, MushroomRisotto |
| `LambDish` | AdanaKebab, Beyti, Kokorec, Tandir |
| `Dish and (hasMainIngredient some Meat)` | AdanaKebab, Beyti, Cheeseburger, Hamburger, Iskender, Kokorec, Steak, Tandir |

Baklava (pistachio) is the only dish with a nut. TuscanChicken and HummusWithVegetables are in
neither diet class: without a closure axiom, they might contain dairy or nuts. Nemo's
`lactoseFreeDish` and `nutFreeDish` return the same sets.

## Functional property check

```text
TurkishDish and ItalianDish
```

Expected: unsatisfiable (equivalent to `owl:Nothing`). `hasCuisine` is functional and the
cuisines are different individuals, so no dish can point to two of them. Observed with HermiT;
removing `Characteristics: Functional` makes the class satisfiable again.

## Beyond-ALC cardinality check

```text
MultiIngredientVegetableDish
```

With `Subclasses` selected, HermiT returns AlooGobi, Cheeseburger, ChickpeaBurger, Chole,
DalTadka, Hamburger, ImamBayildi, Karniyarik, Menemen, PalakPaneer, PaneerCurry,
PatatesliGozleme, Rajma, SpaghettiBolognese, TomatoSoup and VegBiryani.

This only works because the concrete vegetables are declared pairwise disjoint: without that,
`some Onion`, `some Tomato` and `some Garlic` could be satisfied by one individual, and the
class stays empty. Spices are a separate `Spice` category, so they do not count.

## Live verification status

Checked from the command line with HermiT via ROBOT: the ontology is consistent, has no
unsatisfiable named classes and is in OWL 2 DL (161 classes, 473 logical axioms). The class
lists above are from that run. Protégé screenshots and the reasoning time are still to be
captured for the report.

## Class-level checks

| DL Query | Expected |
|---|---|
| `VeganDish and (hasIngredient some Cheese)` | unsatisfiable: a vegan dish cannot contain cheese |
| `VegetarianDish and (hasIngredient some Meat)` | unsatisfiable |

## Inverse property check

`BurgerBun SubClassOf: isIngredientOf only Burger` uses the inverse of `hasIngredient`. A new
class `Dish and (hasIngredient some BurgerBun)` is inferred to be a `Burger`, without stating it.

## Salt, water, sugar and oil

`Salt` and `Water` are `Mineral`, `Sugar` and `VegetableOil` (with `OliveOil`) are plant
ingredients. `VeganDish` allows minerals, so ImamBayildi (olive oil) stays vegan and Pilav
(water, salt, butter) stays vegetarian. The diet lists above are unchanged.

## Honey and gelatine

`Honey` and `Gelatine` are `OtherAnimalProduct`: never vegan. `VegetarianDish` excludes
gelatine by name, so:

| Dish | VegetarianDish | VeganDish |
|---|---|---|
| BalKaymak (honey, cream) | yes | no |
| PannaCotta (cream, sugar, gelatine) | no | no |

Nemo returns the same.
