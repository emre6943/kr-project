#!/usr/bin/env python3
import csv
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NMO = ROOT / "tools/nemo/nemo_v0.10.1_aarch64-apple-darwin/nmo"
RULES = ROOT / "datalog/food.rls"
RESULTS = ROOT / "datalog/results"


def csv_values(filename):
    path = RESULTS / filename
    values = set()
    if not path.exists():
        return values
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
    if not NMO.exists():
        raise SystemExit(f"Nemo executable not found: {NMO}")

    shutil.rmtree(RESULTS, ignore_errors=True)
    completed = subprocess.run(
        [str(NMO), str(RULES), "--export", "idb", "--export-dir", str(RESULTS),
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

    print("PASS: Nemo Datalog tests completed")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        raise SystemExit(1)
