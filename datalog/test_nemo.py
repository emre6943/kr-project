#!/usr/bin/env python3
import argparse
import csv
import os
import platform
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = ROOT / "datalog/food.rls"
RESULTS = ROOT / "datalog/results"



def find_nemo(explicit=None):
    configured = explicit or os.environ.get("NEMO_BIN")
    if configured:
        candidate = pathlib.Path(configured).expanduser()
        if candidate.is_file():
            return str(candidate.resolve())
        found = shutil.which(configured)
        if found:
            return found
        raise SystemExit(f"Nemo executable not found: {configured}")

    for name in ("nmo", "nemo", "nemo-cli"):
        found = shutil.which(name)
        if found:
            return found

    system = platform.system()
    machine = platform.machine().lower()
    arch = "aarch64" if machine in ("arm64", "aarch64") else "x86_64"
    target = {"Windows": "pc-windows-msvc", "Darwin": "apple-darwin",
              "Linux": "unknown-linux-gnu"}.get(system)
    executable = "nmo.exe" if system == "Windows" else "nmo"
    local = ROOT / "tools/nemo"
    candidates = [local / executable]
    if target:
        candidates.extend(sorted(local.glob(f"nemo_*_{arch}-{target}/{executable}"), reverse=True))
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate.resolve())
    raise SystemExit(
        "Nemo executable not found. Install Nemo v0.10.1 for your operating system "
        "under tools/nemo, add it to PATH, or run with --nemo PATH_TO_NMO "
        "(alternatively set NEMO_BIN). "
        "Download: https://github.com/knowsys/nemo/releases/tag/v0.10.1"
    )


def csv_values(filename):
    path = RESULTS / filename
    values = set()
    if not path.exists():
        raise AssertionError(f"Missing Nemo export: {path}")
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.reader(handle):
            values.add(tuple(row))
    return values


def assert_contains(filename, rows, label):
    present = csv_values(filename)
    missing = [row for row in rows if row not in present]
    if missing:
        raise AssertionError(f"{label}: missing {missing}")


def assert_absent(filename, rows, label):
    present = csv_values(filename)
    unexpected = [row for row in rows if row in present]
    if unexpected:
        raise AssertionError(f"{label}: unexpectedly present {unexpected}")


def main():
    parser = argparse.ArgumentParser(description="Run the food knowledge base regression checks.")
    parser.add_argument("--nemo", help="Path to the Nemo executable (overrides NEMO_BIN)")
    args = parser.parse_args()
    nemo = find_nemo(args.nemo)
    print(f"Using Nemo: {nemo}")

    shutil.rmtree(RESULTS, ignore_errors=True)
    completed = subprocess.run(
        [nemo, str(RULES), "--export", "idb", "--export-dir", str(RESULTS),
         "--overwrite-results", "--report", "short"],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=True,
    )

    print(completed.stdout.strip())

    assert_contains("vegetarianDish.csv", [("PaneerCurry",), ("AlooGobi",)], "vegetarian dishes")
    assert_contains("veganDish.csv", [("Chole",), ("AlooGobi",)], "vegan dishes")
    assert_contains("subsumedBy.csv", [("LambIntestine", "Meat"), ("Beef", "Meat"), ("RedMeat", "Meat")],
                    "recursive ingredient hierarchy")
    assert_contains("lactoseFreeDish.csv", [("Chole",), ("FishAndChips",)], "lactose-free dishes")
    assert_absent("lactoseFreeDish.csv", [("PaneerCurry",), ("Baklava",), ("TuscanChicken",)], "dairy or partial recipes")
    assert_absent("nutFreeDish.csv", [("Baklava",), ("HummusWithVegetables",)], "nut or partial recipes")
    assert_contains("nutFreeDish.csv", [("PaneerCurry",)], "nut-free dishes")
    assert_contains("suggest.csv", [("V", "MushroomRisotto")], "liked family -> same cuisine")
    assert_contains("suggestBoth.csv", [("Emre", "Karniyarik")], "dish with two liked things")
    assert_contains("meat.csv", [("LambIntestine",), ("Chicken",)], "meat derived through the hierarchy")
    assert_contains("vegetarianDish.csv", [("BalKaymak",)], "honey is vegetarian")
    assert_absent("veganDish.csv", [("BalKaymak",)], "honey is not vegan")
    assert_absent("vegetarianDish.csv", [("PannaCotta",)], "gelatine is not vegetarian")
    assert_absent("vegetarianDish.csv", [("Kokorec",)], "Kokorec is meat via LambIntestine -> Lamb -> RedMeat -> Meat")
    assert_absent("veganDish.csv", [("PaneerCurry",), ("PalakPaneer",), ("Menemen",)], "vegan exclusions")
    assert_absent("vegetarianDish.csv", [("SpaghettiBolognese",), ("FishAndChips",), ("TuscanChicken",), ("HummusWithVegetables",)], "partial or non-vegetarian exclusions")

    anshul_expected = [
        ("AnshulRao", "AlooGobi"), ("AnshulRao", "Chole"),
        ("AnshulRao", "DalTadka"), ("AnshulRao", "PalakPaneer"),
        ("AnshulRao", "PaneerCurry"), ("AnshulRao", "Rajma"),
        ("AnshulRao", "TomatoSoup"), ("AnshulRao", "VegBiryani"),
    ]
    assert_contains("vegetarianSuggestion.csv", anshul_expected, "AnshulRao suggestions")

    assert_contains("sameFamily.csv", [("AdanaKebab", "Beyti"), ("Hamburger", "ChickpeaBurger")], "dish families")
    assert_contains("sameMainIngredient.csv", [("AdanaKebab", "Beyti")], "main ingredients")

    assert_contains("allergyViolation.csv", [("TestPerson", "TomatoSoup")], "allergy violation")
    assert_absent("safeSuggestion.csv", [("TestPerson", "TomatoSoup")], "unsafe allergy suggestion")

    assert_contains("ingredient.csv", [
        ("ChickpeaBurger", "Tomato"), ("ChickpeaBurger", "Onion"),
        ("ChickpeaBurger", "Lettuce"), ("ImamBayildi", "Garlic"),
        ("MushroomPizza", "ButtonMushroom"), ("MushroomPizza", "Tomato"),
        ("SpaghettiBolognese", "Onion"), ("SpaghettiBolognese", "Garlic"),
        ("Iskender", "RedMeat"),
    ], "recipes aligned with OWL")
    assert_absent("ingredient.csv", [("Iskender", "Lamb"), ("Iskender", "Beef")],
                  "uncertain meat must not become two definite ingredients")
    assert_absent("sameMainIngredient.csv", [("Iskender", "Beyti")], "uncertain main ingredient")
    assert_contains("mainIngredient.csv", [("FishAndChips", "Cod")], "fish main ingredient")
    for filename in ("safeSuggestion.csv", "vegetarianSafeSuggestion.csv"):
        partial = {row[0] for row in csv_values("partialDish.csv")}
        assert not any(dish in partial for _, dish in csv_values(filename)), filename
    for _, dish in csv_values("vegetarianSuggestion.csv"):
        assert (dish,) in csv_values("vegetarianDish.csv"), dish

    # Isolated people prevent unrelated recommendation rules from masking failures.
    with tempfile.TemporaryDirectory(prefix="food-nemo-") as directory:
        fixture = pathlib.Path(directory) / "food.rls"
        output = pathlib.Path(directory) / "results"
        fixture.write_text(RULES.read_text(encoding="utf-8") + """
likes(FamilyTest,Pizza).
likes(MeatTest,Meat).
likes(MushroomTest,Mushroom).
likes(BothTest,Mushroom).
likes(BothTest,Cheese).
likes(AllergyTest,PaneerCurry).
allergicTo(AllergyTest,Dairy).
likes(DislikeTest,MargheritaPizza).
dislikes(DislikeTest,Cheese).
""", encoding="utf-8")
        subprocess.run([nemo, str(fixture), "--export", "idb", "--export-dir", str(output),
                        "--overwrite-results", "--report", "short"],
                       check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        def exported(name):
            with (output / name).open(newline="", encoding="utf-8") as handle:
                return set(map(tuple, csv.reader(handle)))
        suggestions = exported("suggest.csv")
        # Liking the Pizza family suggests its members and, through their cuisine, other Italian dishes.
        family_test = {dish for person, dish in suggestions if person == "FamilyTest"}
        assert family_test == {"MargheritaPizza", "MushroomPizza", "SpaghettiBolognese", "MushroomRisotto", "PannaCotta"}, family_test
        assert ("MeatTest", "Iskender") in suggestions
        assert ("MeatTest", "Steak") in suggestions
        assert ("MeatTest", "Chole") not in suggestions
        # A shared garnish (onion, tomato) alone is not similarity.
        assert ("FamilyTest", "Menemen") not in suggestions
        assert ("MushroomTest", "MushroomPizza") in suggestions
        both = {dish for person, dish in exported("suggestBoth.csv") if person == "BothTest"}
        assert both == {"MushroomPizza", "MushroomRisotto"}, both
        safe = exported("safeSuggestion.csv")
        assert ("AllergyTest", "PaneerCurry") in suggestions
        assert ("AllergyTest", "PaneerCurry") not in safe
        assert ("DislikeTest", "MargheritaPizza") in suggestions
        assert ("DislikeTest", "MargheritaPizza") not in safe

    print("PASS: Nemo Datalog tests completed")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        raise SystemExit(1)
