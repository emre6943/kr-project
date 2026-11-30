#!/usr/bin/env python3
import argparse
import csv
import os
import platform
import pathlib
import shutil
import subprocess
import sys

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
