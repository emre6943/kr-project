# Food knowledge base (OWL)

`food.omn` describes dishes, ingredients, cuisines and people's preferences in OWL
(Manchester syntax). A reasoner classifies dishes and finds matches for recommendation profiles.
`queries.md` contains queries and expected results for manual checks.

## Requirements

- [Protege Desktop 5.6.9](https://github.com/protegeproject/protege-distribution/releases).
- HermiT reasoner, included with Protege. The Windows package also includes Java.

## Run

1. Open Protege and select **File > Open > ontology/food.omn**.
2. Select **Reasoner > HermiT**, then **Reasoner > Start reasoner**.
3. In **Entities > Classes**, switch the hierarchy to **Inferred** to see classifications.
4. For queries, open **Window > Tabs > DL Query**.
   Enter `VeganDish`, select **Subclasses**, disable **Direct** and click **Execute**.

Use **Synchronize reasoner** after editing in Protege. Reopen the file after changes
made outside Protege. The current ontology still needs verification with HermiT.

## Main concepts

Dishes and ingredients are classes; people and cuisines are individuals.

| Name | Meaning |
|---|---|
| `Food` | Common parent of dishes and ingredients |
| `Dish`, `Ingredient`, `Cuisine`, `Person` | Main categories |
| `PlantIngredient`, `Mushroom`, `Meat`, `Seafood`, `Dairy`, `Egg` | Ingredient categories |
| `Pizza`, `Burger`, `Borek`, `Gozleme`, `Kebab`, `Spaghetti`, `IndianCurry` | Dish families |
| `VegetarianDish`, `VeganDish` | Diet classifications inferred from ingredient restrictions |
| `SuggestionFor...` | Manually defined recommendation profile for a person |

## Relationships

| Property | From -> to | Meaning |
|---|---|---|
| `hasIngredient` | dish -> ingredient | An ingredient in a dish |
| `hasMainIngredient` | dish -> ingredient | Main ingredient; also counts as `hasIngredient` |
| `isIngredientOf` | ingredient -> dish | Inverse of `hasIngredient` |
| `hasCuisine` | dish -> cuisine | Cuisine assigned to a dish |
| `likes` | person -> food | Preference expressed using a food class, e.g. `likes some Pizza` |

Recipes use `some` for required ingredients and `only` to restrict allowed ingredients.
Incomplete recipes cannot be assumed vegetarian or vegan. Recommendation profiles
are maintained separately from people's likes.
