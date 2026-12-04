#!/usr/bin/env python3
"""Run every evaluation case (E01-E24) in both formalisms and fill in observations.csv.

OWL:     HermiT, run through Protégé's own Java and OWL API (tools/owl/DLQuery.java), with the
         same DL queries cases.md lists for the Protégé DL Query tab.
Datalog: Nemo, via datalog/test_nemo.py, then the CSV filters from cases.md.

Writes the `actual` column of evaluation/observations.csv and evaluation/summary.md (per-case
match table, the CQ5 totals and reasoning times for both reasoners). Exits non-zero if any checked case differs
from `expected`.

    python evaluation/evaluate.py                  # from the repository root
    python evaluation/evaluate.py --protege PATH   # Protégé not in its default location
    python evaluation/evaluate.py --skip-nemo      # reuse datalog/results/ as they are

Requirements: Python 3, Protégé 5.6.x (for its bundled Java, OWL API and HermiT) and the Nemo
setup described in datalog/README.md. No JDK is needed: the compiled runner is committed.
"""
import argparse
import csv
import os
import pathlib
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ONTOLOGY = ROOT / "ontology/food.omn"
RESULTS = ROOT / "datalog/results"
OBSERVATIONS = ROOT / "evaluation/observations.csv"
SUMMARY = ROOT / "evaluation/summary.md"
OWL_TOOL = ROOT / "tools/owl"
LIB_CACHE = OWL_TOOL / "lib"

EMPTY, NA = "EMPTY", "N/A"
TIMING_RUNS = 10

# OWL cases from cases.md: (DL query, kind, dishes to keep or None, dishes to exclude).
# kind "subclasses": concrete subclasses; kind "satisfiability": E21/E22.
OWL_CASES = {
    "E01": ("VeganDish", "subclasses", None, ()),
    "E02": ("VegetarianDish", "subclasses", {"BalKaymak", "PannaCotta"}, ()),
    "E03": ("VegetarianDish", "subclasses", {"TuscanChicken", "HummusWithVegetables"}, ()),
    "E04": ("Dish and (hasIngredient some Mushroom) and (hasIngredient some Cheese)",
            "subclasses", None, ()),
    "E05": ("SuggestionForSaketh", "subclasses", None, ()),
    "E06": ("SuggestionForAnshulRao", "subclasses", None, ()),
    "E07": ("SuggestionForV", "subclasses", None, ()),
    "E08": ("LactoseFreeDish", "subclasses", {"FishAndChips", "PaneerCurry", "TuscanChicken"}, ()),
    "E09": ("NutFreeDish", "subclasses", {"Baklava", "PaneerCurry", "HummusWithVegetables"}, ()),
    "E11": ("MeatDish", "subclasses", None, ()),
    "E12": ("VegetarianDish and (hasIngredient some Tomato)", "subclasses", None, ()),
    "E13": ("ItalianDish", "subclasses", None, ("SpaghettiBolognese",)),
    "E14": ("Dish and (hasIngredient some Lamb)", "subclasses", None, ()),
    "E15": ("Dish and (hasIngredient some Lamb)", "subclasses", {"Iskender"}, ()),
    "E16": ("Dish and (hasIngredient some Pesto)", "subclasses", None, ()),
    "E17": ("VegetarianDish", "subclasses", None, ()),
    "E18": ("LactoseFreeDish and NutFreeDish", "subclasses",
            {"Baklava", "PaneerCurry", "FishAndChips", "HummusWithVegetables"}, ()),
    "E19": ("VeganDish", "subclasses", {"BalKaymak", "PannaCotta", "Chole"}, ()),
    "E20": ("Dish and (hasIngredient some Eggplant) and (hasIngredient some Meat)",
            "subclasses", None, ()),
    "E21": ("VeganDish and (hasIngredient some Cheese)", "satisfiability", None, ()),
    "E22": ("TurkishDish and ItalianDish", "satisfiability", None, ()),
    "E23": ("Dish and (hasMainIngredient some Meat)", "subclasses", None, ()),
    "E24": ("VeganDish", "subclasses", {"TuscanChicken", "HummusWithVegetables"}, ()),
}
OWL_NOT_IMPLEMENTED = {"E10"}
DATALOG_NOT_IMPLEMENTED = {"E21", "E22"}

# Extra queries for the report's totals, not evaluation cases.
OWL_TOTALS = {"LactoseFreeDish": "LactoseFreeDish", "NutFreeDish": "NutFreeDish", "Dish": "Dish"}


# --------------------------------------------------------------------------- OWL


def protege_home(explicit):
    candidates = []
    if explicit or os.environ.get("PROTEGE_HOME"):
        candidates.append(pathlib.Path(explicit or os.environ["PROTEGE_HOME"]).expanduser())
    system = platform.system()
    if system == "Darwin":
        candidates += [pathlib.Path("/Applications/Protégé.app/Contents"),
                       pathlib.Path("/Applications/Protege.app/Contents")]
    elif system == "Windows":
        for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), str(pathlib.Path.home())):
            candidates += sorted(pathlib.Path(base).glob("Protege-5.6*"), reverse=True)
    else:
        candidates += sorted(pathlib.Path.home().glob("Protege-5.6*"), reverse=True)
    for candidate in candidates:
        if candidate.name.endswith(".app"):
            candidate = candidate / "Contents"
        if (candidate / "bundles/owlapi-osgidistribution.jar").is_file():
            return candidate
    raise SystemExit("Protégé 5.6 not found. Pass --protege PATH (the folder that holds "
                     "bundles/ and plugins/; on macOS Protégé.app/Contents) or set PROTEGE_HOME.")


def protege_java(home):
    for name in ("java", "java.exe"):
        bundled = home / "jre/bin" / name
        if bundled.is_file():
            return str(bundled)
    found = shutil.which("java")
    if found:
        return found
    raise SystemExit(f"No Java found in {home / 'jre'} or on PATH.")


def owl_classpath(home):
    """Protégé's jars plus the libraries nested inside its OWL API bundle, unpacked once."""
    owlapi = home / "bundles/owlapi-osgidistribution.jar"
    LIB_CACHE.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(owlapi) as bundle:
        for name in bundle.namelist():
            if name.startswith("lib/") and name.endswith(".jar"):
                target = LIB_CACHE / pathlib.PurePosixPath(name).name
                if not target.exists():
                    target.write_bytes(bundle.read(name))
    jars = [owlapi, *LIB_CACHE.glob("*.jar"), *home.glob("plugins/org.semanticweb.hermit-*.jar")]
    jars += [j for j in home.glob("bundles/*.jar") if "logback" not in j.name]  # keep stdout clean
    return os.pathsep.join([str(OWL_TOOL / "classes"), *map(str, jars)])


def run_owl(home, queries):
    """queries: {id: expression} -> {id: (satisfiable, equivalent set, concrete subclass set)}."""
    java = protege_java(home)
    classpath = owl_classpath(home)
    if not (OWL_TOOL / "classes/DLQuery.class").exists():
        raise SystemExit("tools/owl/classes/DLQuery.class missing; run with --rebuild (needs a JDK).")
    with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as tsv:
        for query_id, expression in queries.items():
            tsv.write(f"{query_id}\t{expression}\n")
    try:
        done = subprocess.run([java, "-cp", classpath, "DLQuery", str(ONTOLOGY), tsv.name],
                              capture_output=True, text=True, encoding="utf-8")
    finally:
        os.unlink(tsv.name)
    if done.returncode != 0:
        sys.stderr.write(done.stderr)
        raise SystemExit("HermiT run failed.")
    answers, timing, metrics = {}, None, None
    for line in done.stdout.splitlines():
        if line.startswith("#timing\t"):
            load, first, median, runs, queries_ms = line.split("\t")[1:]
            timing = {"load": float(load), "first": float(first), "median": float(median),
                      "runs": int(runs), "queries": float(queries_ms), "count": len(queries)}
            continue
        if line.startswith("#metrics\t"):
            classes, axioms, individuals, properties, expressivity, defined = line.split("\t")[1:]
            metrics = {"classes": int(classes), "axioms": int(axioms),
                       "individuals": int(individuals), "properties": int(properties),
                       "expressivity": expressivity,
                       "defined": set(filter(None, defined.split(";")))}
            continue
        parts = line.split("\t")
        if len(parts) == 5 and parts[0] in queries:
            split = lambda field: set(filter(None, field.split(";")))
            answers[parts[0]] = (parts[1] == "true", split(parts[2]), split(parts[3]),
                                 split(parts[4]))
    missing = set(queries) - set(answers)
    if missing:
        sys.stderr.write(done.stdout + done.stderr)
        raise SystemExit(f"HermiT gave no answer for {sorted(missing)}.")
    return answers, timing, metrics


def rebuild(home):
    javac = shutil.which("javac")
    if not javac:
        raise SystemExit("--rebuild needs javac (a JDK 11+) on PATH.")
    out = OWL_TOOL / "classes"
    out.mkdir(exist_ok=True)
    done = subprocess.run([javac, "--release", "11", "-cp", owl_classpath(home), "-d", str(out),
                           str(OWL_TOOL / "DLQuery.java")], capture_output=True, text=True)
    if done.returncode != 0:
        sys.stderr.write(done.stderr)
        raise SystemExit("Compiling tools/owl/DLQuery.java failed.")


def owl_actuals(answers):
    actual = {case: NA for case in OWL_NOT_IMPLEMENTED}
    for case, (_, kind, keep, exclude) in OWL_CASES.items():
        satisfiable, equivalent, subclasses, _ = answers[case]
        if kind == "satisfiability":
            actual[case] = "UNSATISFIABLE" if not satisfiable and "Nothing" in equivalent \
                else "SATISFIABLE" if satisfiable else "UNKNOWN"
            continue
        dishes = subclasses - set(exclude)
        if keep is not None:
            dishes &= keep
        actual[case] = dishes
    return actual


# --------------------------------------------------------------------------- Datalog


def rows(name):
    with (RESULTS / name).open(newline="", encoding="utf-8") as handle:
        return [tuple(row) for row in csv.reader(handle) if row]


def unary(name):
    return {row[0] for row in rows(name)}


def second_where_first(name, first):
    return {row[1] for row in rows(name) if row[0] == first}


def dishes_with(ingredient):
    return {row[0] for row in rows("containsIngredient.csv") if row[1] == ingredient}


def datalog_actuals():
    vegan, vegetarian = unary("veganDish.csv"), unary("vegetarianDish.csv")
    lactose_free, nut_free = unary("lactoseFreeDish.csv"), unary("nutFreeDish.csv")
    meat = unary("meat.csv")
    actual = {
        "E01": vegan,
        "E02": vegetarian & {"BalKaymak", "PannaCotta"},
        "E03": vegetarian & {"TuscanChicken", "HummusWithVegetables"},
        "E04": dishes_with("Mushroom") & dishes_with("Cheese"),
        "E05": second_where_first("vegetarianSuggestion.csv", "Saketh"),
        "E06": second_where_first("vegetarianSuggestion.csv", "AnshulRao"),
        "E07": second_where_first("suggest.csv", "V"),
        "E08": lactose_free & {"FishAndChips", "PaneerCurry", "TuscanChicken"},
        "E09": nut_free & {"Baklava", "PaneerCurry", "HummusWithVegetables"},
        "E10": second_where_first("safeSuggestion.csv", "TestPerson"),
        "E11": dishes_with("Meat"),
        "E12": vegetarian & dishes_with("Tomato"),
        "E13": second_where_first("sameCuisine.csv", "SpaghettiBolognese") - {"SpaghettiBolognese"},
        "E14": dishes_with("Lamb"),
        "E15": {"Iskender"} & dishes_with("Lamb"),
        "E16": dishes_with("Pesto"),
        "E17": vegetarian,
        "E18": lactose_free & nut_free & {"Baklava", "PaneerCurry", "FishAndChips",
                                          "HummusWithVegetables"},
        "E19": vegan & {"BalKaymak", "PannaCotta", "Chole"},
        "E20": second_where_first("suggestBoth.csv", "Emre"),
        "E23": {dish for dish, ingredient in rows("mainIngredient.csv") if ingredient in meat},
        "E24": vegan & {"TuscanChicken", "HummusWithVegetables"},
    }
    actual.update({case: NA for case in DATALOG_NOT_IMPLEMENTED})
    return actual


# --------------------------------------------------------------------------- timing


def run_nemo(nemo):
    """Run datalog/test_nemo.py TIMING_RUNS times; return Nemo's own reported timings."""
    command = [sys.executable, str(ROOT / "datalog/test_nemo.py")]
    if nemo:
        command += ["--nemo", nemo]
    totals, reasoning, facts = [], [], None
    for _ in range(TIMING_RUNS):
        done = subprocess.run(command, capture_output=True, text=True)
        if done.returncode != 0:
            raise SystemExit("datalog/test_nemo.py failed; run it alone to see why.")
        total = re.search(r"Reasoning completed in (\d+)ms\. Derived (\d+) facts", done.stdout)
        step = re.search(r"Reasoning:\s+(\d+)ms", done.stdout)
        if not (total and step):
            raise SystemExit("Could not read Nemo's timing from datalog/test_nemo.py output.")
        totals.append(int(total.group(1)))
        facts = int(total.group(2))
        reasoning.append(int(step.group(1)))
    return {"total": statistics.median(totals), "reasoning": statistics.median(reasoning),
            "min_total": min(totals), "max_total": max(totals), "facts": facts}


def timing_table(owl, nemo):
    lines = [
        f"Machine-dependent; {platform.system()} {platform.machine()}, Python {platform.python_version()}.",
        "",
        "| Step | Time |", "|---|---|",
        f'| OWL: load `food.omn` (OWL API) | {owl["load"]:.0f} ms |',
        f'| OWL: HermiT consistency + classification, first run (includes JVM warm-up) '
        f'| {owl["first"]:.0f} ms |',
        f'| OWL: HermiT consistency + classification, median of {owl["runs"]} runs '
        f'| {owl["median"]:.0f} ms |',
        f'| OWL: all {owl["count"]} DL queries after classification | {owl["queries"]:.0f} ms |',
    ]
    if nemo:
        lines += [
            f'| Datalog: Nemo reasoning step, median of {TIMING_RUNS} runs | {nemo["reasoning"]:.0f} ms |',
            f'| Datalog: Nemo total (import + reasoning + export), median of {TIMING_RUNS} runs '
            f'| {nemo["total"]:.0f} ms (range {nemo["min_total"]}-{nemo["max_total"]}) |',
            f'| Datalog: facts derived | {nemo["facts"]} |',
        ]
    return lines


# --------------------------------------------------------------------------- output


def render(value):
    if isinstance(value, str):
        return value
    return "; ".join(sorted(value)) if value else EMPTY


def parse(text):
    text = text.strip()
    if text in (EMPTY, NA, "UNSATISFIABLE", "SATISFIABLE"):
        return text
    return {name.strip() for name in text.split(";") if name.strip()}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--protege", help="Protégé install folder (default: autodetect)")
    parser.add_argument("--nemo", help="Nemo executable, passed on to datalog/test_nemo.py")
    parser.add_argument("--skip-nemo", action="store_true", help="reuse datalog/results/")
    parser.add_argument("--rebuild", action="store_true", help="recompile tools/owl (needs a JDK)")
    args = parser.parse_args()

    home = protege_home(args.protege)
    if args.rebuild:
        rebuild(home)
    nemo_timing = None if args.skip_nemo else run_nemo(args.nemo)

    answers, owl_timing, _ = run_owl(home, {**{c: q for c, (q, *_rest) in OWL_CASES.items()}, **OWL_TOTALS})
    actual = {"OWL": owl_actuals(answers), "Datalog": datalog_actuals()}

    with OBSERVATIONS.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields, records = reader.fieldnames, list(reader)
    mismatches = []
    table = ["| Case | Formalism | Expected | Actual | Match |", "|---|---|---|---|---|"]
    for record in records:
        value = render(actual[record["formalism"]][record["case_id"]])
        record["actual"] = value
        if value == NA:
            match = "n/a"
        elif parse(value) == parse(record["expected"]):
            match = "yes"
        else:
            match = "**no**"
            mismatches.append(f'{record["case_id"]} {record["formalism"]}: expected '
                              f'{record["expected"]!r}, got {value!r}')
        table.append(f'| {record["case_id"]} | {record["formalism"]} | {record["expected"]} '
                     f'| {value} | {match} |')
    with OBSERVATIONS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)

    owl_dishes = answers["Dish"][2]
    datalog_dishes = unary("Dish.csv")
    totals = [
        "| Total | OWL (HermiT) | Datalog (Nemo) |", "|---|---|---|",
        f"| Dishes | {len(owl_dishes)} | {len(datalog_dishes)} |",
        f'| Dairy-free (LactoseFreeDish) | {len(answers["LactoseFreeDish"][2])} '
        f'| {len(unary("lactoseFreeDish.csv"))} |',
        f'| Tree-nut-free (NutFreeDish) | {len(answers["NutFreeDish"][2])} '
        f'| {len(unary("nutFreeDish.csv"))} |',
    ]
    only_owl, only_datalog = owl_dishes - datalog_dishes, datalog_dishes - owl_dishes
    notes = []
    if only_owl or only_datalog:
        notes.append(f"Dish sets differ. Only OWL: {render(only_owl)}. "
                     f"Only Datalog: {render(only_datalog)}.")
    SUMMARY.write_text(
        "# Evaluation summary\n\nGenerated by `python evaluation/evaluate.py`; do not edit by hand.\n\n"
        + "\n".join(table) + "\n\n## Totals (CQ5)\n\n" + "\n".join(totals) + "\n"
        + ("\n" + "\n".join(notes) + "\n" if notes else "")
        + "\n## Reasoning time\n\n" + "\n".join(timing_table(owl_timing, nemo_timing)) + "\n",
        encoding="utf-8")

    checked = sum(1 for r in records if r["actual"] != NA)
    print(f"{checked} results checked, {len(mismatches)} differ from expected.")
    print("\n".join(totals))
    print("\n".join(timing_table(owl_timing, nemo_timing)[2:]))
    for line in notes + mismatches:
        print(line)
    print(f"Wrote {OBSERVATIONS.relative_to(ROOT)} and {SUMMARY.relative_to(ROOT)}.")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
