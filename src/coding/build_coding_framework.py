
import json
import csv

from pathlib import Path
from collections import Counter


# ==========================================================
# 1. PROJECT PATHS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

RUBRIC_DIR = ROOT_DIR / "docs" / "rubric"
REFERENCE_DIR = ROOT_DIR / "data" / "reference"
METRICS_DIR = ROOT_DIR / "results" / "metrics"
LOG_DIR = ROOT_DIR / "logs"

for directory in [
    RUBRIC_DIR,
    REFERENCE_DIR,
    METRICS_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)

PAPER_DOI = "10.1093/cybsec/tyag016"

PLATFORMS = {
    "RB": "Roblox",
    "MC": "Minecraft",
    "FN": "Fortnite",
    "PS": "PlayStation",
    "XB": "Xbox"
}


# ==========================================================
# 2. OPEN CODING
# ==========================================================

OPEN_CONCEPTS = [
    "Parental controls",
    "Reporting",
    "Blocking and muting",
    "Moderation",
    "Inappropriate behaviours",
    "Other"
]


# ==========================================================
# 3. AXIAL CODING
# ==========================================================

AXIAL_CONCEPTS = [
    "Age restrictions",
    "Parental controls",
    "Reporting",
    "Blocking and muting",
    "Moderation",
    "Inappropriate behaviours",
    "Other"
]


# ==========================================================
# 4. SELECTIVE CODING: SIX THEMES
# ==========================================================

THEMES = [
    {
        "theme_id": "T01",
        "theme_name": "Age restrictions and measures",
        "theme_name_vi": "Gioi han va bien phap do tuoi",
        "reference_table": 3
    },
    {
        "theme_id": "T02",
        "theme_name": "Parental settings",
        "theme_name_vi": "Cai dat phu huynh",
        "reference_table": 4
    },
    {
        "theme_id": "T03",
        "theme_name": "User empowerment features",
        "theme_name_vi": "Cong cu bao ve nguoi dung",
        "reference_table": 5
    },
    {
        "theme_id": "T04",
        "theme_name": "Moderation",
        "theme_name_vi": "Kiem duyet",
        "reference_table": 6
    },
    {
        "theme_id": "T05",
        "theme_name": "Prohibition and zero tolerance policy",
        "theme_name_vi": "Chinh sach cam va khong khoan nhuong",
        "reference_table": 7
    },
    {
        "theme_id": "T06",
        "theme_name": "User information and support",
        "theme_name_vi": "Thong tin va ho tro nguoi dung",
        "reference_table": 8
    }
]


# ==========================================================
# 5. FIFTEEN SUBCATEGORIES FROM FIGURE 1
# ==========================================================

SUBCATEGORY_DEFINITIONS = [
    ("SC01", "T01", "Age registration"),
    ("SC02", "T01", "Default age restrictions"),

    ("SC03", "T02", "Money limits"),
    ("SC04", "T02", "Messaging restrictions"),
    ("SC05", "T02", "Parental accounts"),
    ("SC06", "T02", "Content recommendations"),

    ("SC07", "T03", "Reporting tools"),
    ("SC08", "T03", "Voice reporting"),

    ("SC09", "T04", "Human moderators"),
    ("SC10", "T04", "Chat filters"),

    ("SC11", "T05", "General"),
    ("SC12", "T05", "Bullying"),
    ("SC13", "T05", "Terrorism"),

    ("SC14", "T06", "Mental health resources"),
    ("SC15", "T06", "Sharing personal information")
]


# ==========================================================
# 6. TWENTY-ONE EVALUATION CRITERIA FROM TABLES 3-8
# ==========================================================

CRITERIA_DEFINITIONS = [

    # TABLE 3
    ("EC01", "T01", 3, "Age registration"),
    ("EC02", "T01", 3, "Child accounts"),
    ("EC03", "T01", 3, "Default age restrictions"),

    # TABLE 4
    ("EC04", "T02", 4, "Parental account"),
    ("EC05", "T02", 4, "Parental PIN for settings"),
    ("EC06", "T02", 4, "Money limit by parents"),
    ("EC07", "T02", 4, "Parental messaging restrictions"),
    (
        "EC08", "T02", 4,
        "Content recommendations settings for parents"
    ),
    ("EC09", "T02", 4, "Screen time limits"),
    ("EC10", "T02", 4, "Sharing user-generated content"),

    # TABLE 5
    ("EC11", "T03", 5, "Reporting tools"),
    ("EC12", "T03", 5, "Voice reporting"),
    ("EC13", "T03", 5, "Blocking"),
    ("EC14", "T03", 5, "Muting"),

    # TABLE 6
    ("EC15", "T04", 6, "Moderators"),
    ("EC16", "T04", 6, "Chat filters"),

    # TABLE 7
    ("EC17", "T05", 7, "Terrorism"),
    ("EC18", "T05", 7, "Bullying"),
    ("EC19", "T05", 7, "Inappropriate behaviour"),

    # TABLE 8
    ("EC20", "T06", 8, "Mental health resources"),
    (
        "EC21", "T06", 8,
        "Advice on sharing personal information"
    )
]


# ==========================================================
# 7. BUILD FRAMEWORK
# ==========================================================

def build_framework():

    theme_lookup = {
        theme["theme_id"]: theme
        for theme in THEMES
    }

    subcategories = []

    for code, theme_id, name in SUBCATEGORY_DEFINITIONS:

        subcategories.append({
            "subcategory_id": code,
            "theme_id": theme_id,
            "theme_name": theme_lookup[
                theme_id
            ]["theme_name"],
            "subcategory_name": name,
            "paper_figure": 1,
            "paper_page": 8,
            "framework_type": "AXIAL_CODING",
            "paper_doi": PAPER_DOI
        })

    criteria = []

    for code, theme_id, table, name in (
        CRITERIA_DEFINITIONS
    ):

        criteria.append({
            "criterion_id": code,
            "theme_id": theme_id,
            "theme_name": theme_lookup[
                theme_id
            ]["theme_name"],
            "criterion_name": name,
            "reference_table": table,
            "framework_type": "BASELINE_EVALUATION",
            "paper_doi": PAPER_DOI
        })

    framework = {
        "project_id": "DT160",
        "framework_version": "1.0.0",
        "paper_doi": PAPER_DOI,
        "open_coding_concepts": OPEN_CONCEPTS,
        "axial_coding_concepts": AXIAL_CONCEPTS,
        "themes": THEMES,
        "subcategories": subcategories,
        "evaluation_criteria": criteria,
        "counts": {
            "open_concepts": len(OPEN_CONCEPTS),
            "axial_concepts": len(AXIAL_CONCEPTS),
            "themes": len(THEMES),
            "subcategories": len(subcategories),
            "evaluation_criteria": len(criteria)
        },
        "score_mapping": {
            "0": "No mention in examined documents",
            "1": "Measure mentioned in policy",
            "2": "Clear mention of strong specific tools or procedures"
        },
        "missing_score": None,
        "notes": [
            "Figure 1 contains 15 subcategories.",
            "Tables 3-8 contain 21 evaluation criteria.",
            "The two sets must not be confused.",
            "Identifiers are assigned by DT160.",
            "Numeric scoring is a DT160 representation.",
            "No experimental scores are assigned here."
        ]
    }

    return framework


# ==========================================================
# 8. BUILD EMPTY EVALUATION TEMPLATE
# ==========================================================

def build_evaluation_template(criteria):

    rows = []

    for platform_id, platform_name in PLATFORMS.items():

        for criterion in criteria:

            rows.append({
                "evaluation_id": (
                    f"{platform_id}_"
                    f"{criterion['criterion_id']}"
                ),
                "platform_id": platform_id,
                "platform_name": platform_name,
                "theme_id": criterion["theme_id"],
                "criterion_id": criterion["criterion_id"],
                "criterion_name": criterion[
                    "criterion_name"
                ],
                "reference_table": criterion[
                    "reference_table"
                ],
                "score": "",
                "source_id": "",
                "evidence_text": "",
                "evidence_location": "",
                "coding_rationale": "",
                "coder_id": "",
                "status": "NOT_EVALUATED"
            })

    return rows


# ==========================================================
# 9. SAVE OUTPUTS
# ==========================================================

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


# ==========================================================
# 10. VALIDATE FRAMEWORK
# ==========================================================

def validate(framework, template):

    themes = framework["themes"]
    subcategories = framework["subcategories"]
    criteria = framework["evaluation_criteria"]

    theme_ids = {
        theme["theme_id"] for theme in themes
    }

    subcategory_counts = Counter(
        row["theme_id"] for row in subcategories
    )

    criteria_counts = Counter(
        row["theme_id"] for row in criteria
    )

    table_counts = Counter(
        row["reference_table"] for row in criteria
    )

    checks = {
        "Open concept count": (
            len(OPEN_CONCEPTS) == 6
        ),

        "Axial concept count": (
            len(AXIAL_CONCEPTS) == 7
        ),

        "Theme count": (
            len(themes) == 6
        ),

        "Unique theme IDs": (
            len(theme_ids) == 6
        ),

        "Subcategory count": (
            len(subcategories) == 15
        ),

        "Unique subcategory IDs": (
            len({
                row["subcategory_id"]
                for row in subcategories
            }) == 15
        ),

        "Valid subcategory theme references": all(
            row["theme_id"] in theme_ids
            for row in subcategories
        ),

        "Subcategory distribution": (
            dict(subcategory_counts) == {
                "T01": 2,
                "T02": 4,
                "T03": 2,
                "T04": 2,
                "T05": 3,
                "T06": 2
            }
        ),

        "Evaluation criterion count": (
            len(criteria) == 21
        ),

        "Unique evaluation criterion IDs": (
            len({
                row["criterion_id"]
                for row in criteria
            }) == 21
        ),

        "Valid criterion theme references": all(
            row["theme_id"] in theme_ids
            for row in criteria
        ),

        "Evaluation criterion distribution": (
            dict(criteria_counts) == {
                "T01": 3,
                "T02": 7,
                "T03": 4,
                "T04": 2,
                "T05": 3,
                "T06": 2
            }
        ),

        "Reference table distribution": (
            dict(table_counts) == {
                3: 3,
                4: 7,
                5: 4,
                6: 2,
                7: 3,
                8: 2
            }
        ),

        "Platform count": (
            len(PLATFORMS) == 5
        ),

        "Evaluation template row count": (
            len(template) == 105
        ),

        "Unique evaluation IDs": (
            len({
                row["evaluation_id"]
                for row in template
            }) == 105
        ),

        "No fabricated scores": all(
            row["score"] == ""
            for row in template
        ),

        "Initial evaluation status": all(
            row["status"] == "NOT_EVALUATED"
            for row in template
        ),

        "Score mapping values": (
            set(framework["score_mapping"]) ==
            {"0", "1", "2"}
        ),

        "Missing score is null": (
            framework["missing_score"] is None
        )
    }

    return checks


# ==========================================================
# 11. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    def log(message):
        print(message)
        logs.append(str(message))

    log("=" * 65)
    log("DT160 - CODING FRAMEWORK")
    log("=" * 65)

    framework = build_framework()

    subcategories = framework["subcategories"]
    criteria = framework["evaluation_criteria"]

    template = build_evaluation_template(criteria)

    log("\n[1] OPEN CODING")

    for index, concept in enumerate(
        OPEN_CONCEPTS, start=1
    ):
        log(f"OC{index:02d} | {concept}")

    log("\n[2] AXIAL CODING")

    for index, concept in enumerate(
        AXIAL_CONCEPTS, start=1
    ):
        log(f"AC{index:02d} | {concept}")

    log("\n[3] SIX MAIN THEMES")

    for theme in THEMES:

        log(
            f"{theme['theme_id']} | "
            f"{theme['theme_name']}"
        )

    log("\n[4] FIFTEEN SUBCATEGORIES")

    for row in subcategories:

        log(
            f"{row['subcategory_id']} | "
            f"{row['theme_id']} | "
            f"{row['subcategory_name']}"
        )

    log("\n[5] TWENTY-ONE EVALUATION CRITERIA")

    for row in criteria:

        log(
            f"{row['criterion_id']} | "
            f"{row['theme_id']} | "
            f"TABLE {row['reference_table']} | "
            f"{row['criterion_name']}"
        )

    log("\n[6] FRAMEWORK DISTRIBUTION")

    for theme in THEMES:

        theme_id = theme["theme_id"]

        sc_count = sum(
            row["theme_id"] == theme_id
            for row in subcategories
        )

        ec_count = sum(
            row["theme_id"] == theme_id
            for row in criteria
        )

        log(
            f"{theme_id} | "
            f"SUBCATEGORIES: {sc_count} | "
            f"CRITERIA: {ec_count}"
        )

    log("\n[7] VALIDATION")

    checks = validate(framework, template)

    for name, passed in checks.items():

        status = "PASS" if passed else "FAIL"

        log(f"[{status}] {name}")

    total = len(checks)
    passed = sum(checks.values())
    failed = total - passed

    success = total == 20 and failed == 0

    if success:

        save_json(
            RUBRIC_DIR / "coding_framework.json",
            framework
        )

        save_csv(
            REFERENCE_DIR / "themes.csv",
            THEMES
        )

        save_csv(
            REFERENCE_DIR / "subcategories.csv",
            subcategories
        )

        save_csv(
            REFERENCE_DIR / "evaluation_criteria.csv",
            criteria
        )

        template_path = (
            REFERENCE_DIR
            / "baseline_evaluation_template.csv"
        )

        if not template_path.exists():

            save_csv(template_path, template)

        else:

            log(
                "[WARNING] Existing evaluation template "
                "will not be overwritten."
            )

    summary = {
        "project_id": "DT160",
        "step": "2.5",
        "open_concepts": len(OPEN_CONCEPTS),
        "axial_concepts": len(AXIAL_CONCEPTS),
        "themes": len(THEMES),
        "subcategories": len(subcategories),
        "evaluation_criteria": len(criteria),
        "platforms": len(PLATFORMS),
        "evaluation_rows": len(template),
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "status": "SUCCESS" if success else "FAILED"
    }

    save_json(
        METRICS_DIR
        / "coding_framework_validation.json",
        summary
    )

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"OPEN CONCEPTS: {len(OPEN_CONCEPTS)}")
    log(f"AXIAL CONCEPTS: {len(AXIAL_CONCEPTS)}")
    log(f"TOTAL THEMES: {len(THEMES)}")
    log(f"TOTAL SUBCATEGORIES: {len(subcategories)}")
    log(f"TOTAL EVALUATION CRITERIA: {len(criteria)}")
    log(f"TOTAL PLATFORMS: {len(PLATFORMS)}")
    log(f"TOTAL EVALUATION ROWS: {len(template)}")

    log(f"TOTAL CHECKS: {total}")
    log(f"PASSED: {passed}")
    log(f"FAILED: {failed}")

    log(
        "FRAMEWORK STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    if success:

        log("READY FOR STEP 2.6")

    else:

        log("PLEASE REVIEW VALIDATION ERRORS")

    (LOG_DIR / "coding_framework.log").write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
