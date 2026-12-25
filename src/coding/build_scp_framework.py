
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

FRAMEWORK_FILE = RUBRIC_DIR / "coding_framework.json"

PREVIOUS_VALIDATION = (
    METRICS_DIR / "coding_framework_validation.json"
)


# ==========================================================
# 2. FIVE SCP GROUPS
# ==========================================================

SCP_GROUPS = [
    {
        "group_id": "G01",
        "group_name": "Increase the effort",
        "group_name_vi": "Tang muc do kho",
        "description": (
            "Make harmful or criminal behaviour "
            "more difficult to perform."
        )
    },
    {
        "group_id": "G02",
        "group_name": "Increase the risks",
        "group_name_vi": "Tang nguy co bi phat hien",
        "description": (
            "Increase the likelihood of detection "
            "and accountability."
        )
    },
    {
        "group_id": "G03",
        "group_name": "Reduce the rewards",
        "group_name_vi": "Giam loi ich",
        "description": (
            "Reduce the benefits associated "
            "with harmful behaviour."
        )
    },
    {
        "group_id": "G04",
        "group_name": "Reduce provocations",
        "group_name_vi": "Giam yeu to kich dong",
        "description": (
            "Reduce conditions that encourage "
            "conflict or harmful behaviour."
        )
    },
    {
        "group_id": "G05",
        "group_name": "Remove excuses",
        "group_name_vi": "Loai bo ly do bien minh",
        "description": (
            "Clarify acceptable behaviour "
            "and support compliance."
        )
    }
]


# ==========================================================
# 3. TWENTY-FIVE SCP TECHNIQUES
# ==========================================================

SCP_DEFINITIONS = [

    # GROUP 1 - INCREASE THE EFFORT

    (
        "SCP01", "G01",
        "Target harden",
        "Tang cuong bao ve muc tieu"
    ),
    (
        "SCP02", "G01",
        "Control access to facilities",
        "Kiem soat quyen truy cap"
    ),
    (
        "SCP03", "G01",
        "Screen exits",
        "Kiem soat loi ra"
    ),
    (
        "SCP04", "G01",
        "Deflect offenders",
        "Chuyen huong doi tuong vi pham"
    ),
    (
        "SCP05", "G01",
        "Control tools/weapons",
        "Kiem soat cong cu gay hai"
    ),

    # GROUP 2 - INCREASE THE RISKS

    (
        "SCP06", "G02",
        "Extend guardianship",
        "Mo rong su giam ho"
    ),
    (
        "SCP07", "G02",
        "Assist natural surveillance",
        "Ho tro giam sat tu nhien"
    ),
    (
        "SCP08", "G02",
        "Reduce anonymity",
        "Giam tinh an danh"
    ),
    (
        "SCP09", "G02",
        "Utilize place managers",
        "Su dung nguoi quan ly moi truong"
    ),
    (
        "SCP10", "G02",
        "Strengthen formal surveillance",
        "Tang cuong giam sat chinh thuc"
    ),

    # GROUP 3 - REDUCE THE REWARDS

    (
        "SCP11", "G03",
        "Conceal targets",
        "Che giau muc tieu"
    ),
    (
        "SCP12", "G03",
        "Remove targets",
        "Loai bo muc tieu khoi nguy hiem"
    ),
    (
        "SCP13", "G03",
        "Identify property",
        "Nhan dien tai san"
    ),
    (
        "SCP14", "G03",
        "Disrupt markets",
        "Gian doan thi truong bat hop phap"
    ),
    (
        "SCP15", "G03",
        "Deny benefits",
        "Loai bo loi ich cua hanh vi vi pham"
    ),

    # GROUP 4 - REDUCE PROVOCATIONS

    (
        "SCP16", "G04",
        "Reduce frustrations and stress",
        "Giam that vong va cang thang"
    ),
    (
        "SCP17", "G04",
        "Avoid disputes",
        "Tranh tranh chap"
    ),
    (
        "SCP18", "G04",
        "Reduce emotional arousal",
        "Giam kich dong cam xuc"
    ),
    (
        "SCP19", "G04",
        "Neutralize peer pressure",
        "Han che ap luc dong trang lua"
    ),
    (
        "SCP20", "G04",
        "Discourage imitation",
        "Han che hanh vi bat chuoc"
    ),

    # GROUP 5 - REMOVE EXCUSES

    (
        "SCP21", "G05",
        "Set rules",
        "Thiet lap quy tac"
    ),
    (
        "SCP22", "G05",
        "Post instructions",
        "Cong bo huong dan"
    ),
    (
        "SCP23", "G05",
        "Alert conscience",
        "Nang cao y thuc"
    ),
    (
        "SCP24", "G05",
        "Assist compliance",
        "Ho tro tuan thu"
    ),
    (
        "SCP25", "G05",
        "Control drugs and alcohol",
        "Kiem soat chat kich thich va do uong co con"
    )
]


# ==========================================================
# 4. FILE UTILITIES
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


# ==========================================================
# 5. BUILD SCP FRAMEWORK
# ==========================================================

def build_scp_framework():

    group_lookup = {
        row["group_id"]: row
        for row in SCP_GROUPS
    }

    techniques = []

    for code, group_id, name, name_vi in (
        SCP_DEFINITIONS
    ):

        techniques.append({
            "technique_id": code,
            "group_id": group_id,
            "group_name": group_lookup[
                group_id
            ]["group_name"],
            "technique_name": name,
            "technique_name_vi": name_vi,
            "theoretical_source": (
                "Cornish and Clarke (2003)"
            ),
            "paper_reference": 83,
            "paper_doi": PAPER_DOI
        })

    return {
        "project_id": "DT160",
        "framework_name": (
            "Situational Crime Prevention"
        ),
        "framework_version": "1.0.0",
        "paper_doi": PAPER_DOI,
        "theoretical_source": (
            "Cornish and Clarke (2003)"
        ),
        "paper_reference": 83,
        "group_count": len(SCP_GROUPS),
        "technique_count": len(techniques),
        "groups": SCP_GROUPS,
        "techniques": techniques,
        "mapping_rules": {
            "mapping_type": "MANY_TO_MANY",
            "multiple_techniques_allowed": True,
            "human_review_required": True,
            "evidence_required": True,
            "automatic_assignment": False,
            "missing_mapping": None
        },
        "notes": [
            "SCP taxonomy is a theoretical framework.",
            "Identifiers are assigned by DT160.",
            "Vietnamese labels are project translations.",
            "Mappings require documentary evidence.",
            "Not all techniques must be applicable.",
            "No empirical mapping is assigned here."
        ]
    }


# ==========================================================
# 6. BUILD CRITERION-TECHNIQUE MAPPING TEMPLATE
# ==========================================================

def build_mapping_template(criteria, techniques):

    rows = []

    for criterion in criteria:

        for technique in techniques:

            criterion_id = criterion["criterion_id"]

            technique_id = technique["technique_id"]

            rows.append({
                "mapping_id": (
                    f"{criterion_id}_{technique_id}"
                ),
                "theme_id": criterion["theme_id"],
                "criterion_id": criterion_id,
                "criterion_name": criterion[
                    "criterion_name"
                ],
                "reference_table": criterion[
                    "reference_table"
                ],
                "scp_group_id": technique["group_id"],
                "scp_technique_id": technique_id,
                "scp_technique_name": technique[
                    "technique_name"
                ],
                "is_applicable": "",
                "mapping_rationale": "",
                "reference_source": "",
                "evidence_location": "",
                "reviewer_id": "",
                "status": "NOT_REVIEWED"
            })

    return rows


# ==========================================================
# 7. VALIDATION
# ==========================================================

def validate(
    framework,
    criteria,
    mappings,
    previous_validation
):

    groups = framework["groups"]

    techniques = framework["techniques"]

    group_ids = {
        row["group_id"] for row in groups
    }

    technique_ids = {
        row["technique_id"]
        for row in techniques
    }

    criterion_ids = {
        row["criterion_id"]
        for row in criteria
    }

    group_counts = Counter(
        row["group_id"]
        for row in techniques
    )

    checks = {

        "Previous step completed": (
            previous_validation.get("status")
            == "SUCCESS"
        ),

        "Paper DOI": (
            framework["paper_doi"] == PAPER_DOI
        ),

        "SCP group count": (
            len(groups) == 5
        ),

        "Unique group IDs": (
            len(group_ids) == 5
        ),

        "SCP technique count": (
            len(techniques) == 25
        ),

        "Unique technique IDs": (
            len(technique_ids) == 25
        ),

        "Sequential technique IDs": (
            technique_ids == {
                f"SCP{i:02d}"
                for i in range(1, 26)
            }
        ),

        "Valid group references": all(
            row["group_id"] in group_ids
            for row in techniques
        ),

        "Five techniques per group": (
            dict(group_counts) == {
                "G01": 5,
                "G02": 5,
                "G03": 5,
                "G04": 5,
                "G05": 5
            }
        ),

        "Evaluation criterion count": (
            len(criteria) == 21
            and len(criterion_ids) == 21
        ),

        "Mapping template row count": (
            len(mappings) == 525
        ),

        "Unique mapping IDs": (
            len({
                row["mapping_id"]
                for row in mappings
            }) == 525
        ),

        "Valid criterion references": all(
            row["criterion_id"] in criterion_ids
            for row in mappings
        ),

        "Valid technique references": all(
            row["scp_technique_id"] in technique_ids
            for row in mappings
        ),

        "Many-to-many mapping enabled": (
            framework["mapping_rules"]["mapping_type"]
            == "MANY_TO_MANY"
        ),

        "Multiple techniques allowed": (
            framework["mapping_rules"][
                "multiple_techniques_allowed"
            ] is True
        ),

        "Human review required": (
            framework["mapping_rules"][
                "human_review_required"
            ] is True
        ),

        "Evidence required": (
            framework["mapping_rules"][
                "evidence_required"
            ] is True
        ),

        "No fabricated mapping": all(
            row["is_applicable"] == ""
            and row["mapping_rationale"] == ""
            for row in mappings
        ),

        "Initial mapping status": all(
            row["status"] == "NOT_REVIEWED"
            for row in mappings
        )
    }

    return checks


# ==========================================================
# 8. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    def log(message):

        print(message)

        logs.append(str(message))

    log("=" * 65)
    log("DT160 - SCP FRAMEWORK")
    log("=" * 65)

    log("\n[1] CHECK INPUT FILES")

    for path in [
        FRAMEWORK_FILE,
        PREVIOUS_VALIDATION
    ]:

        if not path.is_file():

            log(
                f"[FAIL] Missing file: "
                f"{path.relative_to(ROOT_DIR)}"
            )

            return False

        log(
            f"[PASS] "
            f"{path.relative_to(ROOT_DIR)}"
        )

    coding_framework = load_json(
        FRAMEWORK_FILE
    )

    previous_validation = load_json(
        PREVIOUS_VALIDATION
    )

    criteria = coding_framework[
        "evaluation_criteria"
    ]

    framework = build_scp_framework()

    techniques = framework["techniques"]

    mappings = build_mapping_template(
        criteria,
        techniques
    )

    log("\n[2] FIVE SCP GROUPS")

    for group in SCP_GROUPS:

        log(
            f"{group['group_id']} | "
            f"{group['group_name']}"
        )

    log("\n[3] TWENTY-FIVE SCP TECHNIQUES")

    for technique in techniques:

        log(
            f"{technique['technique_id']} | "
            f"{technique['group_id']} | "
            f"{technique['technique_name']}"
        )

    log("\n[4] TECHNIQUE DISTRIBUTION")

    counts = Counter(
        row["group_id"]
        for row in techniques
    )

    for group in SCP_GROUPS:

        group_id = group["group_id"]

        log(
            f"{group_id} | "
            f"{group['group_name']} | "
            f"TECHNIQUES: {counts[group_id]}"
        )

    log("\n[5] SCP MAPPING TEMPLATE")

    log(
        f"EVALUATION CRITERIA: "
        f"{len(criteria)}"
    )

    log(
        f"SCP TECHNIQUES: "
        f"{len(techniques)}"
    )

    log(
        f"POTENTIAL MAPPING ROWS: "
        f"{len(mappings)}"
    )

    log("MAPPING TYPE: MANY_TO_MANY")

    log("ASSIGNED MAPPINGS: 0")

    log("\n[6] VALIDATION")

    checks = validate(
        framework,
        criteria,
        mappings,
        previous_validation
    )

    for name, passed in checks.items():

        status = "PASS" if passed else "FAIL"

        log(f"[{status}] {name}")

    total = len(checks)

    passed = sum(checks.values())

    failed = total - passed

    success = total == 20 and failed == 0

    if success:

        log("\n[7] SAVE OUTPUT FILES")

        save_json(
            RUBRIC_DIR / "scp_framework.json",
            framework
        )

        log(
            "[SAVED] docs/rubric/"
            "scp_framework.json"
        )

        save_csv(
            REFERENCE_DIR / "scp_groups.csv",
            SCP_GROUPS
        )

        log(
            "[SAVED] data/reference/"
            "scp_groups.csv"
        )

        save_csv(
            REFERENCE_DIR / "scp_techniques.csv",
            techniques
        )

        log(
            "[SAVED] data/reference/"
            "scp_techniques.csv"
        )

        mapping_path = (
            REFERENCE_DIR
            / "scp_mapping_template.csv"
        )

        if not mapping_path.exists():

            save_csv(mapping_path, mappings)

            log(
                "[SAVED] data/reference/"
                "scp_mapping_template.csv"
            )

        else:

            log(
                "[WARNING] Existing mapping template "
                "will not be overwritten."
            )

    summary = {
        "project_id": "DT160",
        "step": "2.6",
        "paper_doi": PAPER_DOI,
        "scp_groups": len(SCP_GROUPS),
        "scp_techniques": len(techniques),
        "evaluation_criteria": len(criteria),
        "potential_mapping_rows": len(mappings),
        "generated_template_assigned_mappings": 0,
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "status": (
            "SUCCESS" if success else "FAILED"
        )
    }

    save_json(
        METRICS_DIR
        / "scp_framework_validation.json",
        summary
    )

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"TOTAL SCP GROUPS: {len(SCP_GROUPS)}")

    log(f"TOTAL SCP TECHNIQUES: {len(techniques)}")

    log(f"TOTAL EVALUATION CRITERIA: {len(criteria)}")

    log(f"TOTAL MAPPING ROWS: {len(mappings)}")

    log("ASSIGNED MAPPINGS IN NEW TEMPLATE: 0")

    log(f"TOTAL CHECKS: {total}")

    log(f"PASSED: {passed}")

    log(f"FAILED: {failed}")

    log(
        "SCP FRAMEWORK STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    if success:

        log("READY FOR STEP 2.7")

    else:

        log("PLEASE REVIEW VALIDATION ERRORS")

    (LOG_DIR / "scp_framework.log").write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
