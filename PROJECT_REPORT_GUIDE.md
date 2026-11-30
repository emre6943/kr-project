# Project Report Guide — Group 40

> Purpose: a detailed internal guide for writing the 10-page LNCS report.

## 1. Project summary

This project develops a knowledge-based food recommendation system in two course formalisms:

1. **OWL / Description Logic**, implemented in Manchester syntax using Protégé and HermiT.
2. **Datalog**, implemented using Nemo.

The chosen domain is food. The knowledge base represents:

- Ingredients and ingredient categories;
- Dishes and their ingredient restrictions;
- Cuisines;
- People and their likes;
- Vegetarian and vegan dietary classes;
- Dish families and cuisine-based similarities;
- Personal dish recommendations.

The practical objective is to answer competency questions and produce useful logical recommendations rather than numerical or probabilistic predictions.

The team is Group 40: Emre Özkan, Wiktoria Popko, Anshul Rao, and Manisha Venkatesha.

The project is worth 35% of the XM_0059 final grade. A minimum of 5.5 is required to pass the course.

## 2. Motivation and use in an AI system

A food knowledge base could support an AI recommender that:

- identifies vegetarian or vegan dishes;
- checks whether a dish contains certain ingredient categories;
- recommends dishes containing foods a person likes;
- recommends dishes from a person's preferred cuisine;
- recommends dishes related through a logical dish family;
- identifies dishes that should not be recommended to a vegetarian person.

The system is deliberately qualitative. It does not assign preference scores, calories, probabilities or fuzzy similarity values. Recommendations are justified by explicit axioms or rules.

This domain is suitable because:

- ingredient membership is discrete and auditable;
- vegan and vegetarian diets can be represented using logical ingredient restrictions;
- cuisines and dish families provide logical similarity relationships;
- a recommendation can be explained by a concrete chain of facts or axioms;
- uncertainty can be made explicit through open-world partial recipes.

## 3. Competency questions

The project began with questions that the two knowledge bases should answer.

### Diet questions

1. Is dish X vegan?
2. Is dish X vegetarian?
3. Which dishes are vegan?
4. Which dishes are vegetarian?

### Ingredient-based recommendation questions

5. A person likes ingredients X and Y. Which dishes could they enjoy?
6. A vegetarian person likes ingredient X. Which dishes could they enjoy?

### Dish-based recommendation questions

7. A person likes dish X. Which other dishes could they enjoy?
8. Similar dishes may share a logical feature, such as a cuisine or dish family.

### Later and optional questions

- Which dishes are safe for someone with an allergy?
- Which dishes are disliked or should be excluded?
- Which dishes share a main ingredient?

Allergy and dislike filtering is implemented in the Nemo knowledge base (`safeSuggestion`, demonstrated with `TestPerson`); the OWL ontology does not model allergies.

## 4. OWL knowledge base

### 4.1 Modeling philosophy

The OWL ontology uses Manchester syntax. Ingredients and dishes are modeled as **classes**, rather than individuals, following the Pizza ontology pattern used in the lectures.

Examples:

- `Eggplant` is a subclass of `Vegetable`.
- `Paneer` is a subclass of `Dairy`.
- `PaneerCurry` is a subclass of `Dish` and a specific collection of ingredients.
- `MargheritaPizza` is a dish with PizzaDough, Tomato and Cheese.

This representation allows HermiT to infer dish categories from the ingredients declared for dish classes.

### 4.2 Top-level structure

The ontology has disjoint top-level categories:

- `Food`
- `Ingredient`
- `Dish`
- `Cuisine`
- `Person`

`Ingredient` and `Dish` are subclasses of `Food` and are disjoint. `Cuisine` and `Person` are separate domains and are disjoint from `Food` where the model requires this.

### 4.3 Ingredient categories

The plant category contains:

- `Vegetable`
- `Fruit`
- `Grain`
- `Legume`
- `Spice` (cumin, coriander, garam masala, cardamom, cinnamon)

The separate categories include:

- `Mushroom`
- `Meat`
- `Seafood`
- `Dairy`
- `Egg`

Meat has subcategories:

- `RedMeat`
- `Poultry`
- `Offal`

Examples include:

- `Beef`, `Lamb` and `Pork`
- `Chicken` and `TurkeyMeat`
- `Salmon`, `Tuna`, `Shrimp` and `Cod`
- `Paneer`, `Cream`, `Cheese`, `Milk`, `Yogurt` and `Butter`

Leaf plant, dairy and ingredient categories are not all pairwise disjoint because only disjointness needed for the diet reasoning was modeled.

### 4.4 Cuisine individuals

Cuisines are modeled as individuals because dishes can point to one through a nominal:

- `TurkishCuisine`
- `ItalianCuisine`
- `AmericanCuisine`
- `BritishCuisine`
- `IndianCuisine`

The individuals are stated to be different.

## 5. Dish modeling

### 5.1 Dish families

Primitive dish families include:

- `Kebab`
- `Borek`
- `Gozleme`
- `Pizza`
- `Burger`
- `Spaghetti`
- `IndianCurry`

Dish families declare shared required ingredients or cuisine facts. They generally do not use closure axioms because a whole family can have several fixed recipes.

### 5.2 Concrete dishes

A concrete dish normally uses:

- `hasIngredient some X` to state a known ingredient;
- `hasIngredient only (...)` to provide a closed list of permitted ingredients;
- `hasMainIngredient some X` for the central ingredient;
- `hasCuisine value Cuisine` for the cuisine.

Closure axioms are important for vegetarian and vegan inference.

### 5.3 Open-world assumptions

OWL uses the Open World Assumption. Without a closure axiom, it cannot conclude that a dish is free from an ingredient merely because meat or seafood is not asserted.

For example, a dish that is only known to contain cheese might still contain an unknown amount of meat.

A closure axiom states all known ingredients. It does not simply state that one ingredient is present. Together with category disjointness, this allows HermiT to infer diet classes.

Partial recipes such as TuscanChicken and HummusWithVegetables deliberately lack closure axioms. They are not inferred as vegetarian or vegan simply because no meat fact is visible.

## 6. OWL properties

### 6.1 hasIngredient

`hasIngredient` links a dish to an ingredient:

- Domain: `Dish`
- Range: `Ingredient`

### 6.2 hasMainIngredient

`hasMainIngredient` is a sub-property of `hasIngredient`. A main ingredient is therefore also an ingredient.

- Domain: `Dish`
- Range: `Ingredient`
- Sub-property of `hasIngredient`

It is used for LambDish and VegetableBasedDish and to identify dishes around a central ingredient.

### 6.3 isIngredientOf

`isIngredientOf` is the inverse of `hasIngredient`.

This is one construct beyond ALC that the ontology uses.

### 6.4 hasCuisine

`hasCuisine` links a dish to a cuisine individual.

- Domain: `Dish`
- Range: `Cuisine`

### 6.5 likes

`likes` links a person to a Food, allowing a person to like an ingredient or a dish.

- Domain: `Person`
- Range: `Food`

## 7. Defined OWL classes

### 7.1 MeatDish

A dish is a `MeatDish` if it has at least one ingredient in the `Meat` category:

```text
Dish and (hasIngredient some Meat)
```

### 7.2 SeafoodDish

A dish is a `SeafoodDish` if it has at least one ingredient in `Seafood`.

### 7.3 MushroomDish

A dish is a `MushroomDish` if it has at least one mushroom ingredient.

### 7.4 VegetarianDish

A dish is vegetarian if all of its allowed ingredients are not meat or seafood:

```text
Dish and (hasIngredient only (not (Meat or Seafood)))
```

The closure axiom is important. This definition can only classify a dish positively if the ontology has enough information to exclude meat and seafood.

### 7.5 VeganDish

A dish is vegan if all of its allowed ingredients are PlantIngredient or Mushroom:

```text
Dish and (hasIngredient only (PlantIngredient or Mushroom))
```

Dishes containing dairy or eggs are therefore not vegan even if they contain no meat or seafood.

### 7.6 Cuisine classes

`TurkishDish`, `ItalianDish` and `IndianDish` are defined through a nominal pointing to a cuisine individual.

### 7.7 Other defined classes

The ontology includes:

- `LambDish`, based on `hasMainIngredient some Lamb`;
- `VegetableBasedDish`, based on a vegetable main ingredient;
- `MultiIngredientVegetableDish`, using qualified minimum cardinality.

## 8. Qualified cardinality

`MultiIngredientVegetableDish` is defined by:

```text
Dish and (hasIngredient min 3 Vegetable)
```

This is a construct beyond ALC. It requires at least three distinct vegetable ingredients rather than only one or more. It only classifies dishes because the concrete vegetables are declared pairwise disjoint: without that, three `some` restrictions could be met by one individual. HermiT classifies 16 dishes under it (see `ontology/queries.md`).

## 9. Beyond-ALC expressivity

The report should distinguish ALC constructors from constructs beyond ALC.

ALC constructor coverage includes:

- conjunction;
- disjunction;
- negation;
- existential restriction;
- universal restriction.

Manchester syntax examples include `and`, `or`, `not`, `some` and `only`.

Constructs beyond ALC currently used or identified include:

1. Nominals through `hasCuisine value IndianCuisine`.
2. Inverse properties through `isIngredientOf`.
3. Sub-properties through `hasMainIngredient ⊑ hasIngredient`.
4. Qualified minimum cardinality through `hasIngredient min 3 Vegetable`.
5. A functional property: `hasCuisine` (a dish has at most one cuisine).

Disjoint classes are also used, but ALC can already express them (C ⊓ D ⊑ ⊥), so they are not counted here.

The functional property drives an inference over several axioms: `hasCuisine` is functional, the cuisines are different individuals, and `TurkishDish` and `ItalianDish` are defined through `hasCuisine value`. Together, HermiT concludes that `TurkishDish and ItalianDish` is unsatisfiable. Without the functional characteristic the class is satisfiable (checked by removing it).

## 10. People and likes

The ontology currently models:

- `Emre`
- `Saketh`
- `V`
- `AnshulRao`

Diet and preferences are represented through types and the `likes` property.

### 10.1 Emre

Emre has no stated diet. His likes include:

- Eggplant;
- Meat;
- Iskender;
- Beyti;
- Burger.

`SuggestionForEmre` includes dishes with Eggplant or Meat and dishes belonging to the Kebab or Burger families.

### 10.2 Saketh

Saketh is a `VegetarianPerson` who likes Potato and Spinach.

`SuggestionForSaketh` is:

```text
VegetarianDish and (hasIngredient some (Potato or Spinach))
```

FishAndChips should not match because it contains fish as well as potato.

### 10.3 V

V likes:

- Pizza;
- Pesto;
- Spaghetti;
- TuscanChicken;
- HummusWithVegetables.

`SuggestionForV` combines dishes by direct family, ingredient and Italian cuisine.

### 10.4 AnshulRao

AnshulRao is modeled as a `VegetarianPerson`. His likes are:

- PaneerCurry;
- VegBiryani;
- TomatoSoup;
- Chole;
- Rajma;
- DalTadka;
- AlooGobi;
- PalakPaneer.

## 11. Indian dishes added for AnshulRao

### 11.1 PaneerCurry

Ingredients: Paneer, Tomato, Onion, Ginger, Garlic, Cream and GaramMasala.

It is vegetarian because it contains no meat or seafood. It is not vegan because it contains paneer and cream.

### 11.2 VegBiryani

Ingredients: BasmatiRice, Potato, Carrot, Onion, Tomato, Yogurt, Cardamom, Cinnamon and Cumin.

It is vegetarian but not vegan because it contains yogurt.

### 11.3 TomatoSoup

Ingredients: Tomato, Onion, Garlic, Cream and Coriander.

It is vegetarian but not vegan because it contains cream.

### 11.4 Chole

Ingredients: Chickpea, Tomato, Onion, Ginger, Garlic, Cumin, Coriander and GaramMasala.

It is vegan and vegetarian according to the stated closure.

### 11.5 Rajma

Ingredients: KidneyBean, Tomato, Onion, Ginger, Garlic, Cumin and GaramMasala.

It is vegan and vegetarian according to the closure axiom.

### 11.6 DalTadka

Ingredients: Lentil, Tomato, Onion, Garlic, Cumin and Coriander.

It is vegan and vegetarian.

### 11.7 AlooGobi

Ingredients: Potato, Cauliflower, Tomato, Onion, Ginger, Cumin and Coriander.

It is vegan and vegetarian.

### 11.8 PalakPaneer

Ingredients: Paneer, Spinach, Tomato, Onion, Garlic, Cream and GaramMasala.

It is vegetarian but not vegan because of paneer and cream.

### 11.9 Standard-recipe caveat

The recipes are standard representations. They are not formal culinary prescriptions and could differ by recipe, restaurant or regional tradition.

The ontology treats each dish as a fixed class with a stated ingredient list. The report should explain this modelling assumption and state that real recipes may use more ingredients.

## 12. AnshulRao suggestion profile

The `SuggestionForAnshulRao` equivalent class is:

```text
VegetarianDish and
(
  hasCuisine value IndianCuisine
  or hasMainIngredient some (Paneer or BasmatiRice or Tomato or Chickpea
                              or KidneyBean or Lentil or Potato)
)
```

This profile combines:

- a vegetarian diet restriction;
- Indian cuisine, which covers all eight liked dishes;
- the main ingredients of the liked dishes. Main ingredients rather than any ingredient, so a shared onion or tomato does not make two dishes similar.

HermiT returns ten dishes: the eight liked Indian dishes plus ChickpeaBurger and MercimekCorbasi. Nemo's general rules return the same ten.

The OWL workaround is explicitly not general. Every new person needs a separate defined profile class. It does not let an OWL property directly transform a person's likes into dish suggestions.

## 13. Protégé and HermiT verification

### 13.1 Opening the ontology

The ontology is opened in Protégé by loading `ontology/food.omn`. HermiT is selected and started as the reasoner.

### 13.2 Consistency

The consistency check asks whether at least one interpretation exists for the ontology.

A query for `owl:Nothing` should return no named unsatisfiable classes. HermiT result screenshots can support this claim. The ontology is not consistent merely because `owl:Nothing` exists; `owl:Nothing` is the empty class and is present in every OWL ontology.

### 13.3 Required OWL evidence

For the report, save evidence for:

- HermiT started and synchronized;
- `owl:Nothing` returning no named unsatisfiable classes;
- `VegetarianDish` subclasses;
- `VeganDish` subclasses;
- `IndianDish` subclasses;
- `SuggestionForAnshulRao` subclasses;
- `MultiIngredientVegetableDish` subclasses;
- instance queries showing likes for `AnshulRao`.

Screenshots should be accompanied by the exact query expression and a short explanation.

## 14. Manual OWL regression checklist

`ontology/queries.md` documents Manchester DL queries and expected results.

Examples include:

- `SuggestionForV`;
- `SuggestionForSaketh`;
- `SuggestionForEmre`;
- `SuggestionForAnshulRao`;
- `VeganDish`;
- `VegetarianDish`;
- `IndianDish`;
- `Dish and (hasIngredient some Chicken)`;
- `Person and (likes some PaneerCurry)`.

A result is strongest when the screenshot and the recorded actual result agree.

The expected values are not a substitute for rerunning HermiT after ontology edits.

## 15. Nemo Datalog knowledge base

### 15.1 Installation

Nemo v0.10.1 was downloaded for Apple Silicon and stored locally in:

```text
tools/nemo/nemo_v0.10.1_aarch64-apple-darwin/nmo
```

The SHA-256 checksum was verified. The executable is ignored by Git and should not be submitted as a binary artifact.

The program is in:

```text
datalog/food.rls
```

### 15.2 Run command

The main run command is:

```sh
nmo datalog/food.rls --report short --print-facts idb
```

To export inferred predicates:

```sh
nmo datalog/food.rls --export idb --export-dir datalog/results --overwrite-results --report short
```

The second command creates one CSV file per inferred predicate.

## 16. Datalog facts

### 16.1 Dish facts

`Dish(Dish)` states that a name represents a dish.

Examples:

```text
Dish(PaneerCurry).
Dish(VegBiryani).
Dish(TomatoSoup).
```

### 16.2 Ingredient facts

`ingredient(Dish, Ingredient)` states a dish-ingredient relationship.

Example:

```text
ingredient(PaneerCurry,Paneer).
```

### 16.3 Category facts

Separate facts identify meat, seafood and dairy ingredients:

```text
meat(Beef).
seafood(Cod).
dairy(Paneer).
```

### 16.4 Cuisines

`cuisine(Dish, Cuisine)` states a cuisine relationship:

```text
cuisine(PaneerCurry,Indian).
cuisine(MargheritaPizza,Italian).
```

### 16.5 Person facts

`vegetarianPerson(Person)` identifies a vegetarian person.

Examples:

```text
vegetarianPerson(Saketh).
vegetarianPerson(AnshulRao).
```

### 16.6 Likes

`likes(Person, Food)` represents a person liking an ingredient or a dish.

## 17. Datalog rules

### 17.1 Category containment

Rules derive whether a dish contains an ingredient category:

```text
dishContainsCategory(?Dish,meatCategory) :-
    ingredient(?Dish,?Ingredient), meat(?Ingredient).
```

The equivalent rules exist for seafood and dairy.

### 17.2 Vegetarian dish rule

A dish is vegetarian if it contains neither a meat nor a seafood category:

```text
vegetarianDish(?Dish) :-
    Dish(?Dish),
    ~dishContainsCategory(?Dish,meatCategory),
    ~dishContainsCategory(?Dish,seafoodCategory).
```

Negation is used here over derived category facts. The rule is separate from OWL's closed-list modelling and uses the concrete facts supplied in Nemo.

### 17.3 Vegan dish rule

A dish is vegan if it is already vegetarian and contains no dairy:

```text
veganDish(?Dish) :-
    vegetarianDish(?Dish),
    ~dishContainsCategory(?Dish,dairyCategory).
```

This classifies Chole, Rajma, AlooGobi and several other closed dishes as vegan. It does not classify dishes containing cream, paneer or yogurt as vegan.

### 17.4 Direct dish suggestions

Direct likes are represented explicitly:

```text
suggest(?Person,?Dish) :-
    likes(?Person,?LikedDish),
    Dish(?LikedDish),
    Dish(?Dish),
    ?LikedDish = ?Dish.
```

### 17.5 Ingredient suggestions

A liked ingredient is used to recommend dishes containing that ingredient:

```text
suggest(?Person,?Dish) :-
    likes(?Person,?LikedIngredient),
    ingredient(?Dish,?LikedIngredient),
    Dish(?Dish).
```

### 17.6 Same-cuisine suggestions

A pair of dishes is in `sameCuisine` if they have the same cuisine and are different dishes:

```text
sameCuisine(?Dish1,?Dish2) :-
    cuisine(?Dish1,?Cuisine),
    cuisine(?Dish2,?Cuisine),
    ?Dish1 != ?Dish2.
```

If a person likes a dish, a dish from the same cuisine may be suggested:

```text
suggest(?Person,?Dish) :-
    likes(?Person,?LikedDish),
    Dish(?LikedDish),
    sameCuisine(?LikedDish,?Dish).
```

### 17.7 Vegetarian filtering

A vegetarian person's suggestions are filtered to vegetarian dishes:

```text
vegetarianSuggestion(?Person,?Dish) :-
    vegetarianPerson(?Person),
    suggest(?Person,?Dish),
    vegetarianDish(?Dish).
```

This is a general rule. It does not contain a separate profile for each person.

## 18. Verified Nemo output

The successful execution used Nemo v0.10.1 and produced:

- 245 derived facts in the export run;
- 112 printed IDB facts in the print-facts run;
- a 1 ms reasoning step;
- an end-to-end reported time of approximately 46–52 ms;
- no parser or arity error after fixing the comparison syntax.

The exact timing may differ between runs. The report should present timing as a machine-dependent example rather than a universal benchmark.

### 18.1 Vegetarian dishes

The exported `vegetarianDish.csv` contains:

- AlooGobi
- ChickpeaBurger
- Chole
- DalTadka
- ImamBayildi
- MargheritaPizza
- MushroomPizza
- PalakPaneer
- PaneerCurry
- Rajma
- TomatoSoup
- VegBiryani

### 18.2 Vegan dishes

The exported `veganDish.csv` contains:

- AlooGobi
- ChickpeaBurger
- Chole
- DalTadka
- ImamBayildi
- Rajma

### 18.3 AnshulRao vegetarian suggestions

`vegetarianSuggestion.csv` contains exactly:

- AlooGobi
- Chole
- DalTadka
- PalakPaneer
- PaneerCurry
- Rajma
- TomatoSoup
- VegBiryani

### 18.4 Nemo inference example

A concrete chain is:

```text
likes(AnshulRao, PaneerCurry)
  + cuisine/ingredient facts
  -> suggest(AnshulRao, PaneerCurry)
  -> vegetarianDish(PaneerCurry)
  -> vegetarianSuggestion(AnshulRao, PaneerCurry)
```

PaneerCurry contains no meat or seafood according to the Datalog facts, while its dairy ingredient does not block vegetarian classification. It is therefore excluded from the vegan category but included in the vegetarian category.

## 19. OWL/Nemo comparison

### 19.1 Modeling style

OWL uses classes and logical class descriptions. It works from an ontology containing TBox-style dish classes and a limited ABox of individuals and likes.

Nemo uses ground facts and Horn rules. It derives new facts by applying rules to existing facts.

### 19.2 Personal recommendations

OWL cannot directly turn `likes(Person, Food)` into recommendations for arbitrary people because dishes and ingredients are classes in this ontology. This led to one manually maintained suggestion class per person:

- `SuggestionForEmre`
- `SuggestionForSaketh`
- `SuggestionForV`
- `SuggestionForAnshulRao`

Datalog represents likes as facts and derives recommendations with general rules. The same `suggest` and `vegetarianSuggestion` rules apply to every person.

This is an advantage of Nemo for extensibility. It also makes the Datalog model easier to update when a new person is added.

### 19.3 Ingredient and diet reasoning

Both formalisms can infer vegetarian status, but their implementation differs:

- OWL expresses it as a defined class using closure axioms and category restrictions.
- Nemo expresses it using category facts, category-containment rules and negation.

OWL reflects the Open World Assumption. Nemo used closed facts for its represented dishes. This means Nemo's vegetarian result depends on what is explicitly represented and is not affected by OWL-style unknown ingredients.

### 19.4 Cuisine and family similarity

Both formalisms support cuisine similarity:

- OWL uses `hasCuisine value IndianCuisine` and profile disjunction.
- Nemo uses `cuisine(Dish, Cuisine)` and `sameCuisine(Dish1, Dish2)`.

In OWL, a profile is a class expression. In Nemo, similarity is a relation derived from facts.

### 19.5 Expressivity

OWL provides:

- class subsumption;
- equivalent classes;
- existential and universal restrictions;
- disjunction and conjunction;
- negation;
- inverse properties;
- sub-properties;
- nominals;
- cardinality restrictions.

Nemo provides:

- relational facts;
- Horn rules;
- variables;
- conjunction;
- stratified negation;
- general rule reuse;
- efficient fixed-point evaluation;
- datatype and built-in support available to the language.

OWL supports class-subsumption reasoning and open-world conclusion. Nemo is more directly record-oriented and is especially natural for generating recommendation relations.

### 19.6 Scalability

The OWL model becomes harder to maintain because each person profile is a separate class. Every new person can require a new equivalent class and duplicate logical structure.

The Nemo model uses one general rule for all people, so adding a person requires a fact such as:

```text
likes(NewPerson,PaneerCurry).
```

Datalog is easier for that kind of data-heavy user-specific behavior.

### 19.7 Limitations of OWL

- Individual-like recommendation profiles are not directly general;
- dishes and ingredients are classes, not records;
- profile maintenance requires manual updates;
- open-world partial information can make negative conclusions unavailable;
- detailed person-specific rules are awkward in class syntax.

### 19.8 Limitations of Nemo

- diet classification depends on complete facts;
- it provides a closed set of modeled facts rather than class subsumption;
- it does not automatically provide class taxonomies or ontology-style descriptions;
- negation must be kept stratified and well defined;
- an incorrect category fact can produce incorrect conclusions.

## 20. Evaluation against competency questions

### Q1 and Q2: Is a dish vegan or vegetarian?

OWL answers this through closure axioms and the `VeganDish` / `VegetarianDish` defined classes.

Nemo answers this through `veganDish(Dish)` and `vegetarianDish(Dish)` rules.

### Q3 and Q4: Which dishes are vegan or vegetarian?

OWL answers by querying the two defined classes.

Nemo answers through the exported `veganDish.csv` and `vegetarianDish.csv` predicates.

### Q5: A person likes ingredients X and Y. Which dishes could they enjoy?

OWL can be answered only by defining a person profile class that uses dish conditions.

Nemo answers through `suggest(Person, Dish)` and ingredient facts.

### Q6: A vegetarian person likes ingredient X. Which dishes could they enjoy?

OWL uses `VegetarianDish and (hasIngredient some X)` in a person profile.

Nemo uses `vegetarianSuggestion(Person, Dish)` to join a diet fact, a suggestion and a vegetarian dish.

### Q7: A person likes dish X. Which other dishes could they enjoy?

OWL can express same-family or same-cuisine profile logic.

Nemo can derive `sameCuisine` and direct similarity relations for a liked dish.

### Q8: What cannot be answered fully?

A final project can discuss limitations such as:

- no taste model;
- no probabilistic preference ranking;
- no allergies in the OWL ontology (only the Nemo knowledge base models them);
- no numerical nutrition analysis;
- no real-world recipe validation;
- no treatment of culinary variation;
- no calculation of the best dish versus a set of logically possible dishes.

## 21. OWL useful-inference example

A useful OWL example is PaneerCurry:

1. It is a `Dish`.
2. It has Paneer and Cream, both of which are `Dairy` under category axioms.
3. It has no Meat or Seafood in its closure axiom.
4. It satisfies the vegetarian condition.
5. It fails the vegan condition because it contains a Dairy ingredient.

Useful report explanation:

> PaneerCurry is classified as VegetarianDish because HermiT can use both the asserted closure and the ingredient-category hierarchy to establish that no permitted ingredient is meat or seafood. It is not classified as VeganDish because dairy ingredients are not permitted in VeganDish.

The exact HermiT screenshot should show the real classified dishes.

## 22. Nemo useful-inference example

A useful Nemo example is:

```text
likes(AnshulRao,PaneerCurry)
         |
         v
suggest(AnshulRao,PaneerCurry)
         |
         v
vegetarianDish(PaneerCurry)
         |
         v
vegetarianSuggestion(AnshulRao,PaneerCurry)
```

The rule chain depends on:

- the likes fact;
- the dish fact;
- the absence of meat and seafood category facts;
- the vegetarianPerson fact;
- the general suggestion rule.

## 23. Design decisions

Important decisions to explain:

- Ingredients and dishes are OWL classes;
- cuisines are named individuals;
- likes are properties;
- diets are stated rather than inferred in the person hierarchy;
- dish recipes use closure axioms to make negative diet conclusions possible;
- partial dishes may remain unclassified;
- tomato is a culinary vegetable;
- mushrooms are fungi and therefore their own category;
- grain products count as grain;
- TurkeyMeat is distinguished from TurkishCuisine;
- Indian recipes use standard ingredient assumptions;
- ratings and numerical calculations are excluded;
- OWL person profiles are manual and Nemo rules are general.

## 24. Git and team collaboration

The project is stored in Git. It is important to report:

- commit history;
- frequent commits;
- team branch and merge work;
- pull request process;
- separation of the OWL and Nemo implementations;
- the `Anshul` branch as a team contribution example.

The final report needs a screenshot of the version history. Overleaf or LaTeX source should be in Git where possible.

## 25. GenAI disclosure

The AI-use log is `AI_USE.md`.

The course does not allow GenAI-generated report text. It permits some GenAI-assisted code and workflow support, subject to disclosure.

The report appendix or disclosure section should mention every logged use of:

- Claude;
- Codex;
- AI Overleaf;
- GitHub Copilot.

Do not describe AI as the author of project reasoning or report prose. Only disclose it accurately and use no undeclared assistance.

## 26. Grading checklist

### 26.1 Report

The report should demonstrate:

- clear structure and presentation;
- introduction and motivation;
- design process;
- competency questions;
- OWL design decisions;
- Nemo/Datalog design decisions;
- a complex OWL inference example;
- a Nemo inference example;
- comparison of the formalisms;
- evaluation and limitations;
- conclusion and outlook.

### 26.2 Knowledge bases

The basic requirements are:

- consistency and coherence;
- no unsatisfiable named classes;
- reasonable reasoning time;
- at least 50 names;
- at least 10 complex definitions;
- use of OWL constructors;
- at least five constructs beyond ALC;
- use of appropriate design patterns;
- several-axiom inference examples;
- meaningful competency-question evaluation.

### 26.3 Team contribution appendix

The appendix must explain each member's contribution.

Include your own verified contribution:

- AnshulRao profile;
- Indian cuisine and dishes;
- OWL detail and closure axioms;
- manual query documentation;
- Nemo implementation and testing.

A team contribution list should be coordinated with the final team members rather than inferred from this guide.

## 27. Report structure

Recommended LNCS structure for a maximum 10 pages excluding references and possible appendices:

1. Introduction
2. Domain and scope
3. Competency questions
4. Knowledge engineering process
5. OWL formalization
6. Nemo/Datalog formalization
7. Evaluation
8. OWL/Datalog comparison
9. Conclusion and future work
10. Appendix: team contributions and AI disclosure

## 28. Report evidence checklist

Collect and cite:

- HermiT consistency screenshot;
- inferred class hierarchy screenshot;
- `VegetarianDish` result;
- `VeganDish` result;
- `SuggestionForAnshulRao` result;
- `IndianDish` result;
- `owl:Nothing` result;
- one likes instance query;
- Nemo result-table screenshots or CSV exports;
- Nemo reasoning-time terminal output;
- Git version-history screenshot;
- team contribution appendix;
- AI-use disclosure.

## 29. Items to complete before final submission

### OWL

- Refresh HermiT after the latest ontology edits;
- verify no named unsatisfiable classes;
- record actual query results;
- verify every Indian dish subclass;
- verify dairy dishes are not vegan;
- verify the likes instance queries;
- record HermiT reasoning time;
- record final ontology totals.

### Nemo

- Test every competency question in Nemo;
- test Emre and Saketh recommendations;
- test meat and seafood exclusion;
- test cuisine-based suggestions;
- test liked-dish and liked-ingredient rules;
- save stable terminal or CSV evidence;
- document exact Nemo version and command.

### Report

- Draft in LNCS LaTeX;
- explain the OWL open-world model;
- explain Nemo's fact-based closed model;
- include at least one complex OWL inference;
- include at least one Nemo inference;
- compare the formalisms honestly;
- explain limitations;
- document team contributions;
- disclose AI use;
- include version-history evidence;
- proofread and compile.

### Submission

- Commit and push all deliverables;
- merge reviewed changes into main;
- verify clean checkout;
- verify both knowledge bases run;
- verify the report compiles;
- submit by 4 December;
- complete final reviews by 11 December.

## 30. Suggested conclusion wording

A report conclusion can state that OWL is useful for conceptual taxonomies, open-world description and subsumption-based classification, while Nemo/Datalog is useful for straightforward ground facts, general rule reuse and scalable recommendations.

The model shows why different representation choices can make the same food domain easier or harder to maintain. OWL gives strong class taxonomies and closure-based diet inferences but requires manually maintained profiles for individual preferences. Nemo expresses the same preference and diet behavior with general rules and relational facts.

The remaining limitation is that the modeled recommendations are logical and not personal ranking systems. Real-world recipes, allergies, regional variants and taste preferences would require additional data and rules.
