#!/usr/bin/env python3
"""Regenerate every measured value the final report shows, from the two knowledge bases.

Runs HermiT (tools/owl, via Protégé's Java) and Nemo (datalog/test_nemo.py), then writes to
report/generated/:

  numbers.tex  the measured \\newcommand values (counts, timings, chart coordinates)
  matrix.tex   the rows of the appendix table "Classification of All Dishes"

With --check FILE it also compares the generated values with an existing numbers.tex and lists
every value that differs, so a stale report is caught before submission.

    python report/generate_assets.py
    python report/generate_assets.py --check path/to/report/numbers.tex

Prose macros in numbers.tex (\\likedByResult, \\suggestionFinding, ...) are not generated:
they describe experiments and stay hand-written.
"""
import argparse
import pathlib
import platform
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evaluation"))
import evaluate  # noqa: E402  (shares the HermiT and Nemo runners)

OUT = ROOT / "report/generated"
RULES = ROOT / "datalog/food.rls"
PEOPLE = ["Emre", "Saketh", "V", "AnshulRao"]
CUISINE_ORDER = ["American", "British", "Indian", "Italian", "Turkish"]
# Ingredients that have varieties below them (Paneer under Cheese, LambIntestine under Lamb, ...)
# but are used directly in recipes: the report counts them as ingredients, not as categories.
INGREDIENTS_WITH_VARIETIES = {"Bread", "Cheese", "Lamb", "Rice"}
NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                "ten", "eleven", "twelve"]

OWL_QUERIES = {
    "Dish": "Dish",
    "Ingredient": "Ingredient",
    "VegetarianDish": "VegetarianDish",
    "VeganDish": "VeganDish",
    "LactoseFreeDish": "LactoseFreeDish",
    "NutFreeDish": "NutFreeDish",
    "MeatMain": "Dish and (hasMainIngredient some Meat)",
    "MultiVeg": "MultiIngredientVegetableDish",
    **{f"SuggestionFor{p}": f"SuggestionFor{p}" for p in PEOPLE},
}


def count_rules_and_facts(path):
    """Statements of the Nemo program: rules contain ':-', facts are ground atoms."""
    text = re.sub(r"%[^\n]*", "", path.read_text(encoding="utf-8"))
    statements = [s.strip() for s in re.split(r"\.\s*(?:\n|$)", text) if s.strip()]
    statements = [s for s in statements if not s.startswith("@")]
    rules = sum(1 for s in statements if ":-" in s)
    facts = sum(1 for s in statements if ":-" not in s and re.fullmatch(r"\w+\([^?]*\)", s))
    return facts, rules


def coords(counts):
    return " ".join(f"({p},{counts[p]})" for p in PEOPLE)


def seconds(ms):
    return f"{ms / 1000:.1f}\\,s" if ms >= 1000 else f"{ms:.0f}\\,ms"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--protege", help="Protégé install folder (default: autodetect)")
    parser.add_argument("--nemo", help="Nemo executable, passed on to datalog/test_nemo.py")
    parser.add_argument("--check", type=pathlib.Path, help="numbers.tex to compare against")
    args = parser.parse_args()

    home = evaluate.protege_home(args.protege)
    nemo = evaluate.run_nemo(args.nemo)
    answers, owl_time, metrics = evaluate.run_owl(home, OWL_QUERIES)
    leaves = {key: value[2] for key, value in answers.items()}
    unary, rows = evaluate.unary, evaluate.rows

    # The two formalisms must agree on what the report presents as one result.
    dl = {"VegetarianDish": unary("vegetarianDish.csv"), "VeganDish": unary("veganDish.csv"),
          "LactoseFreeDish": unary("lactoseFreeDish.csv"), "NutFreeDish": unary("nutFreeDish.csv"),
          "Dish": unary("Dish.csv")}
    disagreements = [f"{name}: only OWL {sorted(leaves[name] - dl[name])}, "
                     f"only Datalog {sorted(dl[name] - leaves[name])}"
                     for name in dl if leaves[name] != dl[name]]

    meat = unary("meat.csv")
    meat_main_dl = {dish for dish, ingredient in rows("mainIngredient.csv") if ingredient in meat}
    categories = answers["Ingredient"][3] - leaves["Ingredient"] - INGREDIENTS_WITH_VARIETIES
    ingredients = answers["Ingredient"][3] - categories
    facts, rules = count_rules_and_facts(RULES)
    suggest, safe = rows("suggest.csv"), rows("safeSuggestion.csv")
    saketh = len(leaves["SuggestionForSaketh"])

    values = {
        "nDishes": str(len(leaves["Dish"])),
        "nIngredients": str(len(ingredients)),
        "nCategories": str(len(categories)),
        "nDefined": str(len(metrics["defined"])),
        "nClasses": str(metrics["classes"]),
        "nAxioms": str(metrics["axioms"]),
        "nVegetarian": str(len(leaves["VegetarianDish"])),
        "nVegan": str(len(leaves["VeganDish"])),
        "nLactoseFree": str(len(leaves["LactoseFreeDish"])),
        "nNutFree": str(len(leaves["NutFreeDish"])),
        "nMeatMain": str(len(leaves["MeatMain"])),
        "nMeatMainDl": str(len(meat_main_dl)),
        "cqTenAgree": f'{len(leaves["MeatMain"] & meat_main_dl)} of '
                      f'{len(leaves["MeatMain"] | meat_main_dl)}',
        "nSaketh": NUMBER_WORDS[saketh] if saketh < len(NUMBER_WORDS) else str(saketh),
        "nMultiVeg": str(len(leaves["MultiVeg"])),
        "nFacts": str(facts),
        "nRules": str(rules),
        "tHermit": seconds(owl_time["load"] + owl_time["median"]),
        "tNemo": seconds(nemo["total"]),
        "owlSuggestCoords": coords({p: len(leaves[f"SuggestionFor{p}"]) for p in PEOPLE}),
        "dlSuggestCoords": coords({p: sum(1 for r in suggest if r[0] == p) for p in PEOPLE}),
        "dlSafeCoords": coords({p: sum(1 for r in safe if r[0] == p) for p in PEOPLE}),
    }
    measured = {
        "hermitMeasured": "parsing, consistency check and classification "
                          f"(median of {owl_time['runs']} runs in one JVM, start-up excluded)",
        "nemoMeasured": f"loading, reasoning ({nemo['reasoning']:.0f}\\,ms), export",
    }

    OUT.mkdir(parents=True, exist_ok=True)
    header = ("% Generated by report/generate_assets.py; do not edit by hand.\n"
              f"% HermiT 1.4.3 (Protégé bundle) and Nemo 0.10.1 on {platform.system()} "
              f"{platform.machine()}. Expressivity per OWL API: {metrics['expressivity']}.\n")
    (OUT / "numbers.tex").write_text(
        header + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in {**values, **measured}.items()),
        encoding="utf-8")

    cuisine = dict(rows("cuisine.csv"))
    partial = unary("partialDish.csv")
    safe_set = set(safe)
    dot = "$\\bullet$"
    order = lambda d: (CUISINE_ORDER.index(cuisine[d]) if d in cuisine else len(CUISINE_ORDER), d)
    lines = []
    for dish in sorted(leaves["Dish"], key=order):
        cells = [f"\\tn{{{dish}}}", cuisine.get(dish, "--")]
        cells += [dot if dish in leaves[c] else "" for c in
                  ("VegetarianDish", "VeganDish", "LactoseFreeDish", "NutFreeDish")]
        cells.append("open" if dish in partial else "")
        cells += [dot if (p, dish) in safe_set else "" for p in PEOPLE]
        lines.append(" & ".join(cells) + " \\\\")
    (OUT / "matrix.tex").write_text(
        "% Generated by report/generate_assets.py; do not edit by hand.\n" + "\n".join(lines) + "\n",
        encoding="utf-8")

    print(f"Wrote {OUT.relative_to(ROOT)}/numbers.tex and matrix.tex.")
    for line in disagreements:
        print("OWL/Datalog disagree on", line)

    if args.check:
        stale, timings = 0, {"tHermit", "tNemo"}
        current = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^\n]*)\}\s*$",
                                  args.check.read_text(encoding="utf-8"), re.M))
        for key, value in values.items():
            if key in current and current[key] != value:
                note = " (timing; varies per run and machine)" if key in timings else ""
                stale += 0 if note else 1
                print(f"  {key}: report has {current[key]!r}, generated {value!r}{note}")
        print(f"{stale} measured value(s) in {args.check} differ from the knowledge bases.")
        appendix = args.check.parent / "appendix.tex"
        if appendix.exists():
            report_rows = {line.strip() for line in appendix.read_text(encoding="utf-8").splitlines()
                           if line.strip().startswith("\\tn{")}
            generated = set(lines)
            for row in sorted(report_rows - generated):
                print(f"  appendix row not reproduced: {row}")
            for row in sorted(generated - report_rows):
                print(f"  generated row missing from appendix: {row}")
            stale += len(report_rows ^ generated)
            print(f"Appendix dish table: {len(report_rows ^ generated)} differing row(s).")
        return 1 if stale or disagreements else 0
    return 1 if disagreements else 0


if __name__ == "__main__":
    sys.exit(main())
