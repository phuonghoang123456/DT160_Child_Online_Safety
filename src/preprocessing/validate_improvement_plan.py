
import json
import hashlib

from pathlib import Path


# ==========================================================
# 1. PROJECT PATHS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

RESEARCH_DIR = ROOT_DIR / "docs" / "research"
METRICS_DIR = ROOT_DIR / "results" / "metrics"
MANIFEST_DIR = ROOT_DIR / "data" / "manifest"
LOG_DIR = ROOT_DIR / "logs"

PLAN_FILE = RESEARCH_DIR / "improvement_plan.json"

PREVIOUS_FILE = (
    METRICS_DIR
    / "reference_normalization_validation.json"
)

CONFIG_FILE = (
    ROOT_DIR / "configs" / "research_config.json"
)

FRAMEWORK_FILE = (
    ROOT_DIR / "docs" / "rubric"
    / "coding_framework.json"
)

MANIFEST_FILE = (
    MANIFEST_DIR
    / "reference_integrity_manifest.json"
)

for directory in [METRICS_DIR, LOG_DIR]:

    directory.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 2. UTILITIES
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


def sha256_file(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def verify_reference_integrity(manifest):

    files = manifest["files"]

    if len(files) != manifest["file_count"]:

        return False

    for record in files:

        path = ROOT_DIR / record["file_path"]

        if not path.is_file():

            return False

        if path.stat().st_size != record["file_size"]:

            return False

        if sha256_file(path) != record["sha256"]:

            return False

    return True


# ==========================================================
# 3. VALIDATE IMPROVEMENT PLAN
# ==========================================================

def validate_plan(
    plan,
    previous,
    config,
    framework,
    manifest
):

    limitations = plan["limitations"]
    improvements = plan["improvements"]

    limitation_ids = {
        item["id"] for item in limitations
    }

    improvement_ids = {
        item["id"] for item in improvements
    }

    linked_limitations = {
        limitation_id
        for improvement in improvements
        for limitation_id
        in improvement["related_limitations"]
    }

    baseline = plan["baseline"]
    improved = plan["improved_method"]
    scoring = plan["scoring"]
    experiments = plan["experiments"]
    ethics = plan["ethical_constraints"]

    metrics = set(plan["evaluation_metrics"])

    checks = {

        "Previous normalization completed": (
            previous["status"] == "SUCCESS"
        ),

        "Project ID": (
            plan["project_id"] == "DT160"
        ),

        "Paper DOI": (
            plan["paper_doi"]
            == "10.1093/cybsec/tyag016"
        ),

        "DOI matches configuration": (
            plan["paper_doi"] == config["paper_doi"]
        ),

        "Python implementation": (
            plan["implementation_language"] == "Python"
        ),

        "No website required": (
            plan["website_required"] is False
        ),

        "Limitation count": (
            len(limitations) == 7
        ),

        "Unique limitation IDs": (
            len(limitation_ids) == 7
        ),

        "Improvement count": (
            len(improvements) == 10
        ),

        "Unique improvement IDs": (
            len(improvement_ids) == 10
        ),

        "Valid limitation references": (
            linked_limitations.issubset(
                limitation_ids
            )
        ),

        "All limitations linked to improvement plan": (
    linked_limitations == limitation_ids
),

        "Improvement methods defined": all(
            len(item["methods"]) > 0
            for item in improvements
        ),

        "Baseline platform count": (
            baseline["platform_count"] == 5
        ),

        "Baseline theme count": (
            baseline["theme_count"] == 6
        ),

        "Baseline subcategory count": (
            baseline["subcategory_count"] == 15
        ),

        "Baseline criterion count": (
            baseline["criterion_count"] == 21
            and len(
                framework["evaluation_criteria"]
            ) == 21
        ),

        "SCP technique count": (
            baseline["scp_technique_count"] == 25
        ),

        "Reference score count": (
            baseline["reference_score_count"]
            == previous["reference_rows"]
            == 105
        ),

        "Original framework preserved": (
            baseline["preserve_original_framework"]
            is True
        ),

        "Independent coding required": (
            baseline["independent_coding_required"]
            is True
        ),

        "Extension dimensions": (
            set(improved["extension_dimensions"])
            == {
                "Chat",
                "Reporting",
                "Privacy",
                "Moderation",
                "Parental Controls"
            }
        ),

        "Privacy extension enabled": (
            improved["privacy_extension"] is True
        ),

        "Threat model enabled": (
            improved["threat_model"] is True
        ),

        "Evidence tracking enabled": (
            improved["evidence_tracking"] is True
        ),

        "Separate extension scores": (
            improved["separate_extension_scores"]
            is True
        ),

        "Valid scoring values": (
            scoring["allowed_scores"] == [0, 1, 2]
        ),

        "Missing score is null": (
            scoring["missing_score"] is None
        ),

        "Missing evidence not scored zero": (
            scoring["missing_evidence_is_zero"]
            is False
        ),

        "Historical evidence required": (
            plan["data_periods"]["historical"]
            ["historical_evidence_required"]
            is True
        ),

        "Current timestamp required": (
            plan["data_periods"]["current"]
            ["collection_timestamp_required"]
            is True
        ),

        "Three planned coding rounds": (
            experiments["planned_rounds"] == 3
        ),

        "Two planned raters": (
            experiments["planned_raters"] == 2
        ),

        "Unique random seeds": (
            len(set(experiments["random_seeds"])) == 3
        ),

        "Reference-blind coding": (
            experiments["reference_blind_coding"]
            is True
        ),

        "No synthetic scores": (
            experiments["synthetic_scores_allowed"]
            is False
        ),

        "Required evaluation metrics": (
            {
                "exact_agreement",
                "cohen_kappa",
                "mean_absolute_error",
                "coverage",
                "stability",
                "error_analysis"
            }.issubset(metrics)
        ),

        "Public documents only": (
            ethics["public_documents_only"] is True
        ),

        "No personal data collection": (
            ethics["collect_personal_data"] is False
        ),

        "No interaction with children": (
            ethics["interact_with_children"] is False
        ),

        "No live attacks": (
            ethics["conduct_live_attacks"] is False
        ),

        "No fabricated evidence": (
            ethics["fabricate_evidence"] is False
        ),

        "No unsupported effectiveness claims": (
            ethics["claim_real_world_effectiveness"]
            is False
        ),

        "Reference integrity verification": (
            verify_reference_integrity(manifest)
        ),

        "Improvements remain planned": all(
            item["status"] == "PLANNED"
            for item in improvements
        )
    }

    return checks


# ==========================================================
# 4. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    def log(message):

        print(message)
        logs.append(str(message))

    log("=" * 65)
    log("DT160 - RESEARCH IMPROVEMENT PLAN")
    log("=" * 65)

    log("\n[1] CHECK INPUT FILES")

    input_files = [
        PLAN_FILE,
        PREVIOUS_FILE,
        CONFIG_FILE,
        FRAMEWORK_FILE,
        MANIFEST_FILE
    ]

    for path in input_files:

        if not path.is_file():

            log(f"[FAIL] Missing: {path}")

            return False

        log(f"[PASS] {path.relative_to(ROOT_DIR)}")

    plan = load_json(PLAN_FILE)

    previous = load_json(PREVIOUS_FILE)

    config = load_json(CONFIG_FILE)

    framework = load_json(FRAMEWORK_FILE)

    manifest = load_json(MANIFEST_FILE)

    log("\n[2] RESEARCH LIMITATIONS")

    for item in plan["limitations"]:

        log(f"{item['id']} | {item['name']}")

    log("\n[3] PROPOSED IMPROVEMENTS")

    for item in plan["improvements"]:

        related = ", ".join(
            item["related_limitations"]
        )

        log(
            f"{item['id']} | "
            f"{item['name']} | "
            f"LIMITATIONS: {related}"
        )

    log("\n[4] BASELINE CONFIGURATION")

    for key, value in plan["baseline"].items():

        log(f"{key.upper()}: {value}")

    log("\n[5] IMPROVED METHOD")

    for dimension in plan["improved_method"][
        "extension_dimensions"
    ]:

        log(f"[DIMENSION] {dimension}")

    log("\n[6] EXPERIMENTAL DESIGN")

    experiments = plan["experiments"]

    log(
        f"PLANNED ROUNDS: "
        f"{experiments['planned_rounds']}"
    )

    log(
        f"PLANNED RATERS: "
        f"{experiments['planned_raters']}"
    )

    log(
        f"RANDOM SEEDS: "
        f"{experiments['random_seeds']}"
    )

    log("\n[7] EVALUATION METRICS")

    for metric in plan["evaluation_metrics"]:

        log(f"[METRIC] {metric}")

    log("\n[8] VALIDATION")

    checks = validate_plan(
        plan,
        previous,
        config,
        framework,
        manifest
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

    summary = {
        "project_id": "DT160",
        "step": "2.9",
        "paper_doi": plan["paper_doi"],
        "limitations": len(plan["limitations"]),
        "improvements": len(plan["improvements"]),
        "extension_dimensions": len(
            plan["improved_method"][
                "extension_dimensions"
            ]
        ),
        "planned_rounds": experiments[
            "planned_rounds"
        ],
        "planned_raters": experiments[
            "planned_raters"
        ],
        "evaluation_metrics": len(
            plan["evaluation_metrics"]
        ),
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "status": "SUCCESS" if success else "FAILED"
    }

    output = (
        METRICS_DIR
        / "improvement_plan_validation.json"
    )

    save_json(output, summary)

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(
        f"TOTAL LIMITATIONS: "
        f"{summary['limitations']}"
    )

    log(
        f"TOTAL IMPROVEMENTS: "
        f"{summary['improvements']}"
    )

    log(
        f"EXTENSION DIMENSIONS: "
        f"{summary['extension_dimensions']}"
    )

    log(
        f"PLANNED ROUNDS: "
        f"{summary['planned_rounds']}"
    )

    log(
        f"PLANNED RATERS: "
        f"{summary['planned_raters']}"
    )

    log(
        f"EVALUATION METRICS: "
        f"{summary['evaluation_metrics']}"
    )

    log(f"TOTAL CHECKS: {total}")
    log(f"PASSED: {passed}")
    log(f"FAILED: {failed}")

    log(
        "IMPROVEMENT PLAN STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    if success:

        log("READY FOR STEP 2.10")

    else:

        log("PLEASE REVIEW VALIDATION ERRORS")

    log(f"\n[SAVED] {output.relative_to(ROOT_DIR)}")

    (LOG_DIR / "improvement_plan.log").write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
