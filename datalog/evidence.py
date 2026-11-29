#!/usr/bin/env python3
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "datalog/results"


def read_csv(filename):
    path = RESULTS / filename
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.reader(handle))


def main():
    evidence = {
        "nemo_version": "0.10.1",
        "vegetarian_dishes": read_csv("vegetarianDish.csv"),
        "vegan_dishes": read_csv("veganDish.csv"),
        "anshulrao_suggestions": [row for row in read_csv("vegetarianSuggestion.csv") if row and row[0] == "AnshulRao"],
        "saketh_suggestions": [row for row in read_csv("vegetarianSuggestion.csv") if row and row[0] == "Saketh"],
        "allergy_violations": read_csv("allergyViolation.csv"),
        "safe_suggestions": read_csv("safeSuggestion.csv"),
        "family_relations": read_csv("sameFamily.csv")[:20],
    }

    output = ROOT / "datalog/evidence.json"
    output.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
