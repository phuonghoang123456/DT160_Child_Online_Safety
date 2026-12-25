
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

import pandas as pd


# ==========================================================
# 1. PROJECT PATHS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

RESEARCH_DIR = ROOT_DIR / "docs" / "research"
RUBRIC_DIR = ROOT_DIR / "docs" / "rubric"
REFERENCE_DIR = ROOT_DIR / "data" / "reference"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CODED_DIR = ROOT_DIR / "data" / "coded"
MANIFEST_DIR = ROOT_DIR / "data" / "manifest"
METRICS_DIR = ROOT_DIR / "results" / "metrics"
LOG_DIR = ROOT_DIR / "logs"

PAPER_FILE = ROOT_DIR / "papers" / "original_paper.pdf"

PAPER_DOI = "10.1093/cybsec/tyag016"

EXPECTED_PAPER_SHA256 = (
    "1f4f65ae18d2c864a5886b6a0909272a"
    "56500ca0ff7b16dc05d2d42a65f9abcd"
)

EXPECTED_PLATFORMS = {
    "RB", "MC", "FN", "PS", "XB"
}

EXPECTED_CRITERIA = {
    f"EC{i:02d}" for i in range(1, 22)
}

EXPECTED_THEMES = {
    f"T{i:02d}" for i in range(1, 7)
}

for directory in [METRICS_DIR, LOG_DIR]:

    directory.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 2. UTILITY FUNCTIONS
# ==========================================================

def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def load_csv(path):

    return pd.read_csv(
        path,
        encoding="utf-8-sig"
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


def valid_file(path):

    return (
        path.is_file()
        and path.stat().st_size > 0
    )


# ==========================================================
# 3. VALIDATION REPORTS
# ==========================================================

VALIDATION_REPORTS = {

    "2.2": "research_profile_validation.json",

    "2.3": "methodology_validation.json",

    "2.5": "coding_framework_validation.json",

    "2.7": "reference_results_validation.json",

    "2.8": "reference_normalization_validation.json",

    "2.9": "improvement_plan_validation.json"
}


# ==========================================================
# 4. REQUIRED FILES
# ==========================================================

REQUIRED_FILES = [

    "papers/original_paper.pdf",

    "configs/research_config.json",

    "docs/research/original_paper_text.txt",

    "docs/research/original_paper_pages.json",

    "docs/research/paper_metadata.json",

    "docs/research/research_profile.json",

    "docs/research/methodology.json",

    "docs/research/improvement_plan.json",

    "docs/rubric/coding_framework.json",

    "docs/rubric/scp_framework.json",

    "docs/research/reference_tables/"
    "reference_table_manifest.json",

    "data/reference/scp_groups.csv",

    "data/reference/scp_techniques.csv",

    "data/reference/scp_mapping_template.csv",

    "data/reference/original_reference_results.csv",

    "data/reference/original_reference_results.json",

    "data/reference/original_reference_matrix.csv",

    "data/reference/original_platform_summary.csv",

    "data/reference/reference_platform_metrics.csv",

    "data/reference/reference_theme_metrics.csv",

    "data/reference/reference_platform_theme_metrics.csv",

    "data/processed/normalized_reference_results.csv",

    "data/coded/independent_evaluation_template.csv",

    "data/manifest/reference_integrity_manifest.json"
]


# ==========================================================
# 5. VERIFY REFERENCE MANIFEST
# ==========================================================

def verify_manifest(manifest):

    records = manifest["files"]

    if len(records) != manifest["file_count"]:

        return False

    paths = set()

    for record in records:

        path = ROOT_DIR / record["file_path"]

        if record["file_path"] in paths:

            return False

        paths.add(record["file_path"])

        if not valid_file(path):

            return False

        if path.stat().st_size != record["file_size"]:

            return False

        if sha256_file(path) != record["sha256"]:

            return False

    return True


# ==========================================================
# 6. DISCOVER SOURCE REGISTRY
#
# Detect registry and collection manifest by content
# instead of assuming their exact filenames.
# ==========================================================

def discover_source_files():

    registry_candidates = []

    manifest_candidates = []

    directories = [
        REFERENCE_DIR,
        MANIFEST_DIR,
        RESEARCH_DIR
    ]

    for directory in directories:

        for path in directory.rglob("*.csv"):

            try:

                df = load_csv(path)

            except Exception:

                continue

            if "source_id" not in df.columns:

                continue

            source_ids = set(
                df["source_id"].dropna().astype(str)
            )

            expected_ids = {
                f"SRC{i:03d}"
                for i in range(1, 20)
            }

            if source_ids != expected_ids:

                continue

            if len(df) == 19:

                registry_candidates.append(path)

            if len(df) == 38:

                manifest_candidates.append(path)

    return registry_candidates, manifest_candidates


# ==========================================================
# 7. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    checks = {}

    def log(message):

        print(message)

        logs.append(str(message))

    def check(name, result):

        result = bool(result)

        checks[name] = result

        log(
            f"[{'PASS' if result else 'FAIL'}] "
            f"{name}"
        )

        return result

    log("=" * 65)
    log("DT160 - STAGE 2 FINAL VALIDATION")
    log("=" * 65)

    log("\n[1] CHECK REQUIRED FILES")

    for relative_path in REQUIRED_FILES:

        check(
            relative_path,
            valid_file(ROOT_DIR / relative_path)
        )

    if not all(checks.values()):

        log("\nMissing required files.")

        log("Please restore missing files first.")

        return False

    # ------------------------------------------------------
    # PREVIOUS VALIDATION REPORTS
    # ------------------------------------------------------

    log("\n[2] CHECK PREVIOUS VALIDATION REPORTS")

    for step, filename in VALIDATION_REPORTS.items():

        path = METRICS_DIR / filename

        if not valid_file(path):

            check(f"Step {step} report exists", False)

            continue

        report = load_json(path)

        check(
            f"Step {step} validation status",
            report.get("status") == "SUCCESS"
        )

        check(
            f"Step {step} failed checks",
            report.get("failed") == 0
        )

    # ------------------------------------------------------
    # ORIGINAL PAPER
    # ------------------------------------------------------

    log("\n[3] ORIGINAL PAPER INTEGRITY")

    import pymupdf

    with pymupdf.open(PAPER_FILE) as document:

        page_count = len(document)

    check(
        "Original paper page count",
        page_count == 22
    )

    check(
        "Original paper SHA256",
        sha256_file(PAPER_FILE)
        == EXPECTED_PAPER_SHA256
    )

    config = load_json(
        ROOT_DIR / "configs" / "research_config.json"
    )

    check(
        "Research DOI",
        config.get("paper_doi") == PAPER_DOI
    )

    # ------------------------------------------------------
    # SOURCE REGISTRY
    # ------------------------------------------------------

    log("\n[4] SOURCE REGISTRY AND COLLECTION MANIFEST")

    registries, manifests = discover_source_files()

    check(
        "Original source registry discovered",
        len(registries) > 0
    )

    check(
        "Collection manifest discovered",
        len(manifests) > 0
    )

    for path in registries:

        log(
            f"[REGISTRY] "
            f"{path.relative_to(ROOT_DIR)}"
        )

    for path in manifests:

        log(
            f"[MANIFEST] "
            f"{path.relative_to(ROOT_DIR)}"
        )

    if registries:

        registry = load_csv(registries[0])

        check(
            "Original source count",
            len(registry) == 19
        )

        check(
            "Unique source IDs",
            registry["source_id"].nunique() == 19
        )

    if manifests:

        collection = load_csv(manifests[0])

        check(
            "Collection record count",
            len(collection) == 38
        )

        check(
            "Two records per original source",
            collection["source_id"]
            .value_counts()
            .eq(2)
            .all()
        )

        if "period" in collection.columns:

            periods = (
                collection["period"]
                .astype(str)
                .str.lower()
                .str.strip()
                .value_counts()
                .to_dict()
            )

            check(
                "Historical and current distribution",
                periods == {
                    "historical": 19,
                    "current": 19
                }
            )

            check(
                "Unique source-period pairs",
                not collection.duplicated(
                    ["source_id", "period"]
                ).any()
            )

        else:

            check(
                "Collection period column",
                False
            )

    # ------------------------------------------------------
    # CODING FRAMEWORK
    # ------------------------------------------------------

    log("\n[5] CODING FRAMEWORK")

    framework = load_json(
        RUBRIC_DIR / "coding_framework.json"
    )

    check(
        "Six main themes",
        len(framework.get("themes", [])) == 6
    )

    check(
        "Fifteen subcategories",
        len(framework.get("subcategories", [])) == 15
    )

    check(
        "Twenty-one evaluation criteria",
        len(
            framework.get("evaluation_criteria", [])
        ) == 21
    )

    # ------------------------------------------------------
    # SCP FRAMEWORK
    # ------------------------------------------------------

    log("\n[6] SCP FRAMEWORK")

    groups = load_csv(
        REFERENCE_DIR / "scp_groups.csv"
    )

    techniques = load_csv(
        REFERENCE_DIR / "scp_techniques.csv"
    )

    mapping = load_csv(
        REFERENCE_DIR / "scp_mapping_template.csv"
    )

    check(
        "Five SCP groups",
        len(groups) == 5
    )

    check(
        "Twenty-five SCP techniques",
        len(techniques) == 25
    )

    check(
        "SCP mapping template rows",
        len(mapping) == 525
    )

    # ------------------------------------------------------
    # ORIGINAL REFERENCE RESULTS
    # ------------------------------------------------------

    log("\n[7] ORIGINAL REFERENCE RESULTS")

    reference = load_csv(
        REFERENCE_DIR
        / "original_reference_results.csv"
    )

    normalized = load_csv(
        PROCESSED_DIR
        / "normalized_reference_results.csv"
    )

    check(
        "Reference score count",
        len(reference) == 105
    )

    check(
        "Normalized reference row count",
        len(normalized) == 105
    )

    check(
        "Unique reference IDs",
        reference["reference_id"].nunique() == 105
    )

    check(
        "Five expected platforms",
        set(reference["platform_id"])
        == EXPECTED_PLATFORMS
    )

    check(
        "Twenty-one expected criteria",
        set(reference["criterion_id"])
        == EXPECTED_CRITERIA
    )

    check(
        "Six expected themes",
        set(reference["theme_id"])
        == EXPECTED_THEMES
    )

    check(
        "Reference score values",
        reference["reference_score"]
        .isin([0, 1, 2])
        .all()
    )

    check(
        "No missing reference scores",
        reference["reference_score"]
        .notna()
        .all()
    )

    distribution = Counter(
        reference["reference_score"].tolist()
    )

    check(
        "Reference score distribution",
        dict(distribution) == {
            0: 10,
            1: 89,
            2: 6
        }
    )

    check(
        "Overall reference score",
        int(reference["reference_score"].sum())
        == 101
    )

    expected_pairs = {
        (platform, criterion)
        for platform in EXPECTED_PLATFORMS
        for criterion in EXPECTED_CRITERIA
    }

    actual_pairs = set(
        zip(
            reference["platform_id"],
            reference["criterion_id"]
        )
    )

    check(
        "Complete reference pairs",
        actual_pairs == expected_pairs
    )

    reference_scores = dict(
        zip(
            reference["reference_id"],
            reference["reference_score"]
        )
    )

    normalized_scores = dict(
        zip(
            normalized["reference_id"],
            normalized["reference_score"]
        )
    )

    check(
        "Reference normalization consistency",
        reference_scores == normalized_scores
    )

    check(
        "Reference table numbers",
        set(reference["reference_table"])
        == {3, 4, 5, 6, 7, 8}
    )

    # ------------------------------------------------------
    # REFERENCE METRICS
    # ------------------------------------------------------

    log("\n[8] REFERENCE METRICS")

    platform_metrics = load_csv(
        REFERENCE_DIR
        / "reference_platform_metrics.csv"
    )

    theme_metrics = load_csv(
        REFERENCE_DIR
        / "reference_theme_metrics.csv"
    )

    platform_theme_metrics = load_csv(
        REFERENCE_DIR
        / "reference_platform_theme_metrics.csv"
    )

    check(
        "Platform metrics rows",
        len(platform_metrics) == 5
    )

    check(
        "Theme metrics rows",
        len(theme_metrics) == 6
    )

    check(
        "Platform-theme metrics rows",
        len(platform_theme_metrics) == 30
    )

    check(
        "Platform score reconciliation",
        int(platform_metrics["total_score"].sum())
        == 101
    )

    check(
        "Theme score reconciliation",
        int(theme_metrics["total_score"].sum())
        == 101
    )

    check(
        "Platform-theme score reconciliation",
        int(
            platform_theme_metrics["total_score"].sum()
        ) == 101
    )

    # ------------------------------------------------------
    # INDEPENDENT EVALUATION TEMPLATE
    # ------------------------------------------------------

    log("\n[9] INDEPENDENT EVALUATION TEMPLATE")

    template = load_csv(
        CODED_DIR
        / "independent_evaluation_template.csv"
    )

    check(
        "Evaluation template row count",
        len(template) == 210
    )

    check(
        "Unique evaluation IDs",
        template["evaluation_id"].nunique() == 210
    )

    period_counts = (
        template["period"]
        .value_counts()
        .to_dict()
    )

    check(
        "Historical evaluation rows",
        period_counts.get("historical") == 105
    )

    check(
        "Current evaluation rows",
        period_counts.get("current") == 105
    )

    check(
        "No assigned experimental scores",
        template["assigned_score"].isna().all()
    )

    check(
        "Published scores excluded",
        "reference_score" not in template.columns
        and "original_symbol" not in template.columns
        and "normalized_score_percent"
        not in template.columns
    )

    check(
        "Initial evaluation status",
        template["evaluation_status"]
        .eq("NOT_EVALUATED")
        .all()
    )

    expected_evaluation_pairs = {
        (period, platform, criterion)
        for period in ["historical", "current"]
        for platform in EXPECTED_PLATFORMS
        for criterion in EXPECTED_CRITERIA
    }

    actual_evaluation_pairs = set(
        zip(
            template["period"],
            template["platform_id"],
            template["criterion_id"]
        )
    )

    check(
        "Complete independent evaluation pairs",
        actual_evaluation_pairs
        == expected_evaluation_pairs
    )

    # ------------------------------------------------------
    # SHA256 MANIFEST
    # ------------------------------------------------------

    log("\n[10] REFERENCE INTEGRITY MANIFEST")

    manifest = load_json(
        MANIFEST_DIR
        / "reference_integrity_manifest.json"
    )

    check(
        "Seven protected reference files",
        manifest["file_count"] == 7
    )

    check(
        "Reference file integrity",
        verify_manifest(manifest)
    )

    # ------------------------------------------------------
    # IMPROVEMENT PLAN
    # ------------------------------------------------------

    log("\n[11] RESEARCH IMPROVEMENT PLAN")

    plan = load_json(
        RESEARCH_DIR / "improvement_plan.json"
    )

    check(
        "Seven research limitations",
        len(plan["limitations"]) == 7
    )

    check(
        "Ten proposed improvements",
        len(plan["improvements"]) == 10
    )

    check(
        "Five extension dimensions",
        len(
            plan["improved_method"]
            ["extension_dimensions"]
        ) == 5
    )

    check(
        "Original framework preserved",
        plan["baseline"]
        ["preserve_original_framework"] is True
    )

    check(
        "Separate extension scores",
        plan["improved_method"]
        ["separate_extension_scores"] is True
    )

    check(
        "Three planned coding rounds",
        plan["experiments"]["planned_rounds"] == 3
    )

    check(
        "Two planned raters",
        plan["experiments"]["planned_raters"] == 2
    )

    check(
        "Nine evaluation metrics",
        len(plan["evaluation_metrics"]) == 9
    )

    check(
        "No synthetic experimental scores",
        plan["experiments"]
        ["synthetic_scores_allowed"] is False
    )

    check(
        "Missing evidence is not zero",
        plan["scoring"]
        ["missing_evidence_is_zero"] is False
    )

    check(
        "No fabricated evidence",
        plan["ethical_constraints"]
        ["fabricate_evidence"] is False
    )

    # ------------------------------------------------------
    # FINAL SUMMARY
    # ------------------------------------------------------

    total = len(checks)

    passed = sum(checks.values())

    failed = total - passed

    success = failed == 0

    summary = {
        "project_id": "DT160",
        "stage": 2,
        "paper_doi": PAPER_DOI,
        "validated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "paper_pages": page_count,
        "platform_count": 5,
        "theme_count": 6,
        "subcategory_count": 15,
        "criterion_count": 21,
        "scp_group_count": len(groups),
        "scp_technique_count": len(techniques),
        "scp_mapping_template_rows": len(mapping),
        "reference_rows": len(reference),
        "reference_score_total": int(
            reference["reference_score"].sum()
        ),
        "evaluation_template_rows": len(template),
        "assigned_experimental_scores": int(
            template["assigned_score"].notna().sum()
        ),
        "protected_reference_files": manifest[
            "file_count"
        ],
        "limitation_count": len(plan["limitations"]),
        "improvement_count": len(plan["improvements"]),
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "status": "SUCCESS" if success else "FAILED",
        "ready_for_stage3": success,
        "source_url_verification": "PENDING",
        "historical_document_collection": "PENDING",
        "current_document_collection": "PENDING",
        "independent_coding": "PENDING",
        "experimental_evaluation": "PENDING"
    }

    output_file = (
        METRICS_DIR
        / "stage2_final_validation.json"
    )

    save_json(output_file, summary)

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"PAPER PAGES: {page_count}")
    log("PLATFORMS: 5")
    log("ORIGINAL SOURCES EXPECTED: 19")
    log("COLLECTION RECORDS EXPECTED: 38")
    log("THEMES: 6")
    log("SUBCATEGORIES: 15")
    log("EVALUATION CRITERIA: 21")
    log(f"SCP GROUPS: {len(groups)}")
    log(f"SCP TECHNIQUES: {len(techniques)}")
    log(f"SCP MAPPING ROWS: {len(mapping)}")
    log(f"REFERENCE SCORES: {len(reference)}")

    log(
        f"REFERENCE SCORE TOTAL: "
        f"{summary['reference_score_total']}"
    )

    log(f"EVALUATION TEMPLATE ROWS: {len(template)}")

    log(
        f"ASSIGNED EXPERIMENTAL SCORES: "
        f"{summary['assigned_experimental_scores']}"
    )

    log(
        f"PROTECTED REFERENCE FILES: "
        f"{manifest['file_count']}"
    )

    log(f"LIMITATIONS: {len(plan['limitations'])}")
    log(f"IMPROVEMENTS: {len(plan['improvements'])}")

    log(f"TOTAL CHECKS: {total}")
    log(f"PASSED: {passed}")
    log(f"FAILED: {failed}")

    log(
        "STAGE 2 STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    if success:

        log("STAGE 2 COMPLETED")
        log("READY FOR STAGE 3")

    else:

        log("\nFAILED CHECKS:")

        for name, result in checks.items():

            if not result:

                log(f" - {name}")

        log("PLEASE REVIEW VALIDATION ERRORS")

    log(
        f"\n[SAVED] "
        f"{output_file.relative_to(ROOT_DIR)}"
    )

    log_file = LOG_DIR / "stage2_final_validation.log"

    log_file.write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
