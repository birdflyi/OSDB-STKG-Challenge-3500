"""Verify the published OSDB grades and their breakdowns against the v1.0.0 assets."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
SUMMARY_SHA256 = "46e5c98fe77c97098c48b95c4430fbb3c8b17b2908f3f8d1c2d171660c4ad71c"
BAND_SIZES = {"hard": 1378, "middle": 1072, "easy": 1050}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verified_bytes(path, expected_digest):
    contents = path.read_bytes()
    actual = hashlib.sha256(contents).hexdigest()
    check(actual == expected_digest, f"SHA-256 mismatch for {path.name}: {actual}")
    return contents


def by_id(lines):
    rows = {}
    for row in map(json.loads, lines):
        item = row["id"]
        check(item not in rows, f"Duplicate ID: {item}")
        rows[item] = row
    return rows


def verify(questions_zip, scoring_zip):
    summary = json.loads(verified_bytes(HERE / "grade_summary.json", SUMMARY_SHA256))
    verified_bytes(questions_zip, summary["question_archive_sha256"])
    verified_bytes(scoring_zip, summary["scoring_archive_sha256"])
    with ZipFile(questions_zip) as questions, ZipFile(scoring_zip) as scoring:
        items = by_id(questions.read("questions.jsonl").splitlines())
        bands = by_id(scoring.read("strata.jsonl").splitlines())
        references = by_id(scoring.read("references.jsonl").splitlines())

    grades_file = HERE / summary["grades_file"]
    rows = by_id(verified_bytes(grades_file, summary["grades_file_sha256"]).splitlines())
    check(list(rows) == list(items), "Grade IDs or their order differ from questions.jsonl")
    check(items.keys() == bands.keys() == references.keys(), "Scoring package ID mismatch")
    check(all(q["graph"] == references[i]["graph"] for i, q in items.items()),
          "Graph mismatch between questions and references")
    check(Counter(r["band"] for r in bands.values()) == BAND_SIZES, "Band size mismatch")

    methods = summary["methods"]
    table_methods = {name for names in summary["tables"].values() for name in names}
    check(table_methods == methods.keys(), "Table and summary method names differ")
    fields = {"id", *methods}
    counts = {name: {group: Counter() for group in ("overall", *BAND_SIZES)} for name in methods}
    for item, row in rows.items():
        check(row.keys() == fields, f"Unexpected grade columns for {item}")
        for name in methods:
            grade = row[name]
            check(grade in ("C", "W", "M"), f"Invalid grade for {item}, {name}: {grade}")
            counts[name]["overall"][grade] += 1
            counts[name][bands[item]["band"]][grade] += 1

    for name, groups in counts.items():
        for group, tally in groups.items():
            n = sum(tally.values())
            expected = {"n": n, **{g: tally[g] for g in ("C", "W", "M")},
                        "accuracy_percent": round(100 * tally["C"] / n, 2)}
            check(methods[name][group] == expected, f"Summary mismatch for {name}, {group}")
    print(f"Verified {len(rows):,} questions, {len(methods)} methods and "
          f"{len(rows) * len(methods):,} grades against v1.0.0.")
    print("All file hashes, C/W/M counts and accuracy percentages match "
          "for the full cohort and each difficulty band.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=Path, default=Path("OSDB_STKG_3500_QUESTIONS.zip"),
                        help="v1.0.0 questions ZIP (default: published name in the current directory)")
    parser.add_argument("--scoring", type=Path, default=Path("OSDB_STKG_3500_SCORING.zip"),
                        help="v1.0.0 scoring ZIP (default: published name in the current directory)")
    args = parser.parse_args()
    verify(args.questions, args.scoring)
