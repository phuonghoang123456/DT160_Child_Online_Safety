
import csv
import json
import hashlib

from pathlib import Path
from collections import Counter


# ==========================================================
# 1. PROJECT PATHS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

REFERENCE_DIR = ROOT_DIR / "data" / "reference"
RUBRIC_DIR = ROOT_DIR / "docs" / "rubric"
METRICS_DIR = ROOT_DIR / "results" / "metrics"
LOG_DIR = ROOT_DIR / "logs"

TABLE_DIR = (
    ROOT_DIR / "docs" / "research" / "reference_tables"
)

PDF_FILE = ROOT_DIR / "papers" / "original_paper.pdf"

FRAMEWORK_FILE = RUBRIC_DIR / "coding_framework.json"

MANIFEST_FILE = (
    TABLE_DIR / "reference_table_manifest.json"
)

EXTRACTION_FILE = (
    METRICS_DIR / "reference_table_extraction.json"
)

for directory in [
    REFERENCE_DIR,
    METRICS_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)

PAPER_DOI = "10.1093/cybsec/tyag016"


# ==========================================================
# 2. PLATFORM DEFINITIONS
# ==========================================================

PLATFORMS = {
    "RB": "Roblox",
    "MC": "Minecraft",
    "FN": "Fortnite",
    "PS": "PlayStation",
    "XB": "Xbox"
}

PLATFORM_ORDER = ["RB", "MC", "FN", "PS", "XB"]


# ==========================================================
# 3. ORIGINAL SYMBOL MAPPING
# ==========================================================

SCORE_MAPPING = {
    "7": 0,
    "\u2713": 1,
    "\u2713\u2713": 2
}

SCORE_DESCRIPTIONS = {
    0: "No mention in examined documents",
    1: "Measure mentioned in policy",
    2: "Clear mention of strong specific tools or procedures"
}


# ==========================================================
# 4. VERIFIED ORIGINAL RESULTS
#
# COLUMN ORDER:
# Roblox, Minecraft, Fortnite, PlayStation, Xbox
#
# 0 = No mention
# 1 = Single check mark
# 2 = Double check mark
# ==========================================================

REFERENCE_SCORES = {

    # TABLE 3 - PAGE 7

    "EC01": [1, 1, 1, 1, 1],
    "EC02": [1, 1, 1, 1, 1],
    "EC03": [1, 0, 1, 1, 1],

    # TABLE 4 - PAGE 9

    "EC04": [1, 1, 1, 1, 1],
    "EC05": [2, 0, 2, 2, 1],
    "EC06": [2, 0, 0, 2, 1],
    "EC07": [1, 1, 1, 1, 1],
    "EC08": [1, 0, 1, 1, 1],
    "EC09": [1, 0, 0, 1, 1],
    "EC10": [1, 1, 1, 1, 1],

    # TABLE 5 - PAGE 9

    "EC11": [1, 1, 1, 1, 1],
    "EC12": [0, 0, 1, 1, 1],
    "EC13": [1, 1, 1, 1, 1],
    "EC14": [1, 1, 1, 1, 1],

    # TABLE 6 - PAGE 10

    "EC15": [1, 1, 1, 1, 1],
    "EC16": [1, 1, 1, 1, 1],

    # TABLE 7 - PAGE 11

    "EC17": [1, 1, 1, 1, 1],
    "EC18": [1, 1, 1, 1, 1],
    "EC19": [1, 1, 1, 1, 1],

    # TABLE 8 - PAGE 11

    "EC20": [1, 1, 0, 1, 1],
    "EC21": [2, 1, 1, 1, 1]
}

EXPECTED_PLATFORM_TOTALS = {
    "RB": 23,
    "MC": 15,
    "FN": 19,
    "PS": 23,
    "XB": 21
}

EXPECTED_TABLE_CELLS = {
    3: 15,
    4: 35,
    5: 20,
    6: 10,
    7: 15,
    8: 10
}

EXPECTED_TABLE_PAGES = {
    3: 7,
    4: 9,
    5: 9,
    6: 10,
    7: 11,
    8: 11
}


# ==========================================================
# 5. FILE UTILITIES
# ==========================================================

def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def save_json(path, data):

    path.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )


def save_csv(path, rows):

    if not rows:
        raise ValueError("Cannot save empty CSV.")

    with open(
        path,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def sha256_file(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


# ==========================================================
# 6. BUILD REFERENCE RESULTS
# ==========================================================

def build_reference_results(criteria, manifest):

    table_lookup = {
        row["table_number"]: row
        for row in manifest
    }

    symbol_lookup = {
        value: symbol
        for symbol, value in SCORE_MAPPING.items()
    }

    rows = []

    for criterion in criteria:

        criterion_id = criterion["criterion_id"]

        table_number = criterion["reference_table"]

        table = table_lookup[table_number]

        scores = REFERENCE_SCORES[criterion_id]

        for index, platform_id in enumerate(
            PLATFORM_ORDER
        ):

            score = scores[index]

            rows.append({
                "reference_id": (
                    f"{platform_id}_{criterion_id}"
                ),
                "platform_id": platform_id,
                "platform_name": PLATFORMS[platform_id],
                "theme_id": criterion["theme_id"],
                "criterion_id": criterion_id,
                "criterion_name": criterion[
                    "criterion_name"
                ],
                "reference_table": table_number,
                "pdf_page": table["pdf_page"],
                "original_symbol": symbol_lookup[score],
                "reference_score": score,
                "score_description": (
                    SCORE_DESCRIPTIONS[score]
                ),
                "paper_doi": PAPER_DOI,
                "evidence_file": table["image_file"],
                "evidence_sha256": table["image_sha256"],
                "data_type": "PUBLISHED_REFERENCE",
                "verification_method": (
                    "MANUAL_VISUAL_TRANSCRIPTION"
                ),
                "verification_status": (
                    "VISUALLY_CHECKED"
                )
            })

    return rows


# ==========================================================
# 7. BUILD SCORE MATRIX
# ==========================================================

def build_score_matrix(criteria):

    matrix = []

    for criterion in criteria:

        criterion_id = criterion["criterion_id"]

        scores = REFERENCE_SCORES[criterion_id]

        row = {
            "criterion_id": criterion_id,
            "theme_id": criterion["theme_id"],
            "criterion_name": criterion[
                "criterion_name"
            ],
            "reference_table": criterion[
                "reference_table"
            ]
        }

        for index, platform_id in enumerate(
            PLATFORM_ORDER
        ):

            row[PLATFORMS[platform_id]] = scores[index]

        matrix.append(row)

    return matrix


# ==========================================================
# 8. PLATFORM SUMMARY
# ==========================================================

def build_platform_summary(rows):

    summary = []

    for platform_id in PLATFORM_ORDER:

        platform_rows = [
            row for row in rows
            if row["platform_id"] == platform_id
        ]

        scores = [
            row["reference_score"]
            for row in platform_rows
        ]

        counts = Counter(scores)

        total_score = sum(scores)

        summary.append({
            "platform_id": platform_id,
            "platform_name": PLATFORMS[platform_id],
            "criterion_count": len(scores),
            "score_0_count": counts[0],
            "score_1_count": counts[1],
            "score_2_count": counts[2],
            "total_score": total_score,
            "maximum_score": len(scores) * 2,
            "mean_score": round(
                total_score / len(scores), 6
            ),
            "data_type": "PUBLISHED_REFERENCE"
        })

    return summary


# ==========================================================
# 9. VALIDATION
# ==========================================================

def validate(
    rows,
    criteria,
    manifest,
    extraction,
    matrix,
    platform_summary
):

    score_counts = Counter(
        row["reference_score"] for row in rows
    )

    table_counts = Counter(
        row["reference_table"] for row in rows
    )

    platform_counts = Counter(
        row["platform_id"] for row in rows
    )

    platform_totals = {
        row["platform_id"]: row["total_score"]
        for row in platform_summary
    }

    criterion_ids = {
        row["criterion_id"] for row in criteria
    }

    table_pages = {
        row["table_number"]: row["pdf_page"]
        for row in manifest
    }

    checks = {

        "Previous extraction completed": (
            extraction.get("status") == "SUCCESS"
        ),

        "Paper SHA256 integrity": (
            sha256_file(PDF_FILE)
            == extraction.get("paper_sha256")
        ),

        "Reference table count": (
            len(manifest) == 6
        ),

        "Correct reference table pages": (
            table_pages == EXPECTED_TABLE_PAGES
        ),

        "Criterion count": (
            len(criteria) == 21
        ),

        "Reference criterion IDs": (
            set(REFERENCE_SCORES) == criterion_ids
        ),

        "Five scores per criterion": all(
            len(scores) == 5
            for scores in REFERENCE_SCORES.values()
        ),

        "Platform count": (
            len(platform_counts) == 5
        ),

        "Reference row count": (
            len(rows) == 105
        ),

        "Unique reference IDs": (
            len({
                row["reference_id"]
                for row in rows
            }) == 105
        ),

        "Valid score values": all(
            row["reference_score"] in {0, 1, 2}
            for row in rows
        ),

        "No missing reference scores": all(
            row["reference_score"] is not None
            for row in rows
        ),

        "Correct score distribution": (
            dict(score_counts) == {
                0: 10,
                1: 89,
                2: 6
            }
        ),

        "Correct table distribution": (
            dict(table_counts) == EXPECTED_TABLE_CELLS
        ),

        "Twenty-one scores per platform": all(
            platform_counts[p] == 21
            for p in PLATFORM_ORDER
        ),

        "Correct platform totals": (
            platform_totals
            == EXPECTED_PLATFORM_TOTALS
        ),

        "Overall reference score": (
            sum(
                row["reference_score"]
                for row in rows
            ) == 101
        ),

        "Symbol-score consistency": all(
            SCORE_MAPPING[row["original_symbol"]]
            == row["reference_score"]
            for row in rows
        ),

        "Evidence image integrity": all(
            (ROOT_DIR / row["image_file"]).is_file()
            and sha256_file(
                ROOT_DIR / row["image_file"]
            ) == row["image_sha256"]
            for row in manifest
        ),

        "Reference data separated from experiments": all(
            row["data_type"] == "PUBLISHED_REFERENCE"
            for row in rows
        ),

        "Score matrix row count": (
            len(matrix) == 21
        ),

        "Platform summary row count": (
            len(platform_summary) == 5
        )
    }

    return checks


# ==========================================================
# 10. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    def log(message):

        print(message)
        logs.append(str(message))

    log("=" * 65)
    log("DT160 - BUILD ORIGINAL REFERENCE RESULTS")
    log("=" * 65)

    log("\n[1] CHECK INPUT FILES")

    for path in [
        PDF_FILE,
        FRAMEWORK_FILE,
        MANIFEST_FILE,
        EXTRACTION_FILE
    ]:

        if not path.is_file():

            log(f"[FAIL] Missing file: {path}")

            return False

        log(f"[PASS] {path.relative_to(ROOT_DIR)}")

    framework = load_json(FRAMEWORK_FILE)

    manifest = load_json(MANIFEST_FILE)

    extraction = load_json(EXTRACTION_FILE)

    criteria = framework["evaluation_criteria"]

    rows = build_reference_results(
        criteria,
        manifest
    )

    matrix = build_score_matrix(criteria)

    platform_summary = build_platform_summary(rows)

    log("\n[2] ORIGINAL REFERENCE SCORE MATRIX")

    log(
        "CRITERION | RB | MC | FN | PS | XB"
    )

    for criterion_id, scores in REFERENCE_SCORES.items():

        score_text = " | ".join(
            str(score) for score in scores
        )

        log(f"{criterion_id}      | {score_text}")

    log("\n[3] TABLE DISTRIBUTION")

    table_counts = Counter(
        row["reference_table"] for row in rows
    )

    for number in sorted(table_counts):

        log(
            f"TABLE {number} | "
            f"CELLS: {table_counts[number]}"
        )

    log("\n[4] SCORE DISTRIBUTION")

    score_counts = Counter(
        row["reference_score"] for row in rows
    )

    for score in [0, 1, 2]:

        count = score_counts[score]

        percentage = count / len(rows) * 100

        log(
            f"SCORE {score} | "
            f"COUNT: {count} | "
            f"PERCENT: {percentage:.2f}%"
        )

    log("\n[5] PLATFORM SUMMARY")

    for row in platform_summary:

        log(
            f"{row['platform_name']} | "
            f"SCORE 0: {row['score_0_count']} | "
            f"SCORE 1: {row['score_1_count']} | "
            f"SCORE 2: {row['score_2_count']} | "
            f"TOTAL: {row['total_score']}/"
            f"{row['maximum_score']}"
        )

    log("\n[6] VALIDATION")

    checks = validate(
        rows,
        criteria,
        manifest,
        extraction,
        matrix,
        platform_summary
    )

    for name, passed in checks.items():

        log(
            f"[{'PASS' if passed else 'FAIL'}] "
            f"{name}"
        )

    total = len(checks)

    passed = sum(checks.values())

    failed = total - passed

    success = failed == 0

    if success:

        log("\n[7] SAVE OUTPUT FILES")

        outputs = {
            "original_reference_results.csv": rows,
            "original_reference_matrix.csv": matrix,
            "original_platform_summary.csv": (
                platform_summary
            )
        }

        for filename, data in outputs.items():

            path = REFERENCE_DIR / filename

            save_csv(path, data)

            log(f"[SAVED] {path.relative_to(ROOT_DIR)}")

        json_path = (
            REFERENCE_DIR
            / "original_reference_results.json"
        )

        save_json(
            json_path,
            {
                "project_id": "DT160",
                "paper_doi": PAPER_DOI,
                "paper_sha256": sha256_file(PDF_FILE),
                "data_type": "PUBLISHED_REFERENCE",
                "platform_order": PLATFORM_ORDER,
                "reference_count": len(rows),
                "score_mapping": SCORE_MAPPING,
                "results": rows
            }
        )

        log(
            f"[SAVED] "
            f"{json_path.relative_to(ROOT_DIR)}"
        )

    summary = {
        "project_id": "DT160",
        "step": "2.7",
        "paper_doi": PAPER_DOI,
        "paper_sha256": sha256_file(PDF_FILE),
        "reference_tables": len(manifest),
        "criteria": len(criteria),
        "platforms": len(PLATFORMS),
        "reference_rows": len(rows),
        "verified_scores": len(rows) if success else 0,
        "score_distribution": dict(score_counts),
        "platform_totals": {
            row["platform_id"]: row["total_score"]
            for row in platform_summary
        },
        "overall_score": sum(
            row["reference_score"] for row in rows
        ),
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "status": "SUCCESS" if success else "FAILED",
        "visual_verification": (
            "COMPLETED" if success else "REVIEW_REQUIRED"
        )
    }

    save_json(
        METRICS_DIR
        / "reference_results_validation.json",
        summary
    )

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"TOTAL TABLES: {len(manifest)}")
    log(f"TOTAL CRITERIA: {len(criteria)}")
    log(f"TOTAL PLATFORMS: {len(PLATFORMS)}")
    log(f"TOTAL REFERENCE ROWS: {len(rows)}")

    log(
        f"VERIFIED SCORES: "
        f"{len(rows) if success else 0}"
    )

    log(f"SCORE 0 COUNT: {score_counts[0]}")
    log(f"SCORE 1 COUNT: {score_counts[1]}")
    log(f"SCORE 2 COUNT: {score_counts[2]}")

    log(
        f"OVERALL REFERENCE SCORE: "
        f"{summary['overall_score']}"
    )

    log(f"TOTAL CHECKS: {total}")
    log(f"PASSED: {passed}")
    log(f"FAILED: {failed}")

    log(
        "REFERENCE RESULTS STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    log(
        "VISUAL VERIFICATION: "
        + summary["visual_verification"]
    )

    if success:

        log("READY FOR STEP 2.8")

    else:

        log("PLEASE REVIEW VALIDATION ERRORS")

    (LOG_DIR / "reference_results.log").write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
