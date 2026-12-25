
import json
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]

METHODOLOGY_PATH = (
    ROOT_DIR / "docs" / "research"
    / "methodology.json"
)

PROFILE_PATH = (
    ROOT_DIR / "docs" / "research"
    / "research_profile.json"
)

METADATA_PATH = (
    ROOT_DIR / "docs" / "research"
    / "paper_metadata.json"
)

PROFILE_VALIDATION_PATH = (
    ROOT_DIR / "results" / "metrics"
    / "research_profile_validation.json"
)

OUTPUT_PATH = (
    ROOT_DIR / "results" / "metrics"
    / "methodology_validation.json"
)

LOG_PATH = (
    ROOT_DIR / "logs"
    / "methodology_validation.log"
)

EXPECTED_CHECKS = 35

results = []
logs = []


def log(message):
    print(message)
    logs.append(str(message))


def check(name, condition):
    passed = bool(condition)

    results.append({
        "check": name,
        "passed": passed
    })

    status = "PASS" if passed else "FAIL"

    log(f"[{status}] {name}")


def load_json(path):
    with open(
        path, "r", encoding="utf-8-sig"
    ) as file:
        return json.load(file)


def validate_methodology():

    log("=" * 65)
    log("DT160 - METHODOLOGY VALIDATION")
    log("=" * 65)

    # ==================================================
    # 1. INPUT FILES: 4 CHECKS
    # ==================================================

    log("\n[1] CHECK INPUT FILES")

    required_files = [
        METHODOLOGY_PATH,
        PROFILE_PATH,
        METADATA_PATH,
        PROFILE_VALIDATION_PATH
    ]

    for path in required_files:
        check(
            str(path.relative_to(ROOT_DIR)),
            path.is_file()
            and path.stat().st_size > 0
        )

    if not all(r["passed"] for r in results):
        return

    methodology = load_json(METHODOLOGY_PATH)
    profile = load_json(PROFILE_PATH)
    metadata = load_json(METADATA_PATH)
    profile_validation = load_json(
        PROFILE_VALIDATION_PATH
    )

    original = methodology["original_methodology"]
    replication = methodology["replication_methodology"]
    extensions = methodology["proposed_extensions"]
    constraints = methodology["research_constraints"]

    # ==================================================
    # 2. RESEARCH IDENTITY: 4 CHECKS
    # ==================================================

    log("\n[2] CHECK RESEARCH IDENTITY")

    check(
        "Project ID",
        methodology["project_id"]
        == profile["project_id"]
        == "DT160"
    )

    check(
        "Paper DOI",
        methodology["paper_doi"]
        == profile["paper"]["doi"]
        == metadata["doi"]
    )

    check(
        "Methodology version",
        bool(methodology["methodology_version"])
    )

    check(
        "Previous step completed",
        profile_validation["status"] == "SUCCESS"
        and profile_validation["failed"] == 0
    )

    # ==================================================
    # 3. ORIGINAL METHODOLOGY: 5 CHECKS
    # ==================================================

    log("\n[3] CHECK ORIGINAL METHODOLOGY")

    check(
        "Qualitative research approach",
        original["research_approach"] == "Qualitative"
    )

    check(
        "Comparative document analysis",
        original["research_design"]
        == "Comparative document analysis"
    )

    check(
        "Comparative thematic analysis",
        original["analysis_method"]
        == "Comparative thematic analysis"
    )

    check(
        "Grounded theory-informed coding",
        original["coding_framework"]
        == "Grounded theory-informed coding"
    )

    check(
        "Situational Crime Prevention framework",
        original["theoretical_framework"]
        == "Situational Crime Prevention"
    )

    # ==================================================
    # 4. CODING FRAMEWORK: 5 CHECKS
    # ==================================================

    log("\n[4] CHECK CODING FRAMEWORK")

    stages = original["coding_stages"]

    check(
        "Coding stage count",
        len(stages) == 3
    )

    check(
        "Coding stage order",
        [stage["order"] for stage in stages]
        == [1, 2, 3]
    )

    check(
        "Open, axial and selective coding",
        [stage["name"] for stage in stages]
        == [
            "Open Coding",
            "Axial Coding",
            "Selective Coding"
        ]
    )

    check(
        "Unique coding stage IDs",
        len({stage["id"] for stage in stages}) == 3
    )

    check(
        "Initial thematic area count",
        len(original["initial_thematic_areas"]) == 6
    )

    for stage in stages:
        log(
            f"    {stage['order']} | "
            f"{stage['id']} | "
            f"{stage['name']}"
        )

    # ==================================================
    # 5. RESEARCH SCOPE: 5 CHECKS
    # ==================================================

    log("\n[5] CHECK RESEARCH SCOPE")

    themes = original["final_themes"]

    check(
        "Final theme count",
        len(themes)
        == profile["scope"]["theme_count"]
        == 6
    )

    check(
        "Unique theme IDs",
        len({theme["id"] for theme in themes}) == 6
    )

    check(
        "Subcategory count",
        original["subcategory_count"]
        == profile["scope"]["subcategory_count"]
        == 15
    )

    check(
        "SCP framework technique count",
        original["scp_framework_technique_count"]
        == profile["scope"]["scp_technique_count"]
        == 25
    )

    check(
        "Platform count",
        original["data_collection"]["platform_count"]
        == len(profile["platforms"])
        == 5
    )

    for theme in themes:
        log(
            f"    {theme['id']} | "
            f"{theme['name']}"
        )

    # ==================================================
    # 6. REPLICATION METHODOLOGY: 5 CHECKS
    # ==================================================

    log("\n[6] CHECK REPLICATION METHODOLOGY")

    check(
        "Python implementation",
        replication["implementation_language"]
        == "Python"
    )

    check(
        "Human coding required",
        replication["human_coding_required"] is True
    )

    check(
        "Historical and current data separated",
        replication["historical_replication"]["enabled"]
        and replication["current_analysis"]["enabled"]
        and replication["current_analysis"][
            "separate_from_historical_replication"
        ]
    )

    check(
        "Score mapping values",
        set(replication["score_mapping"].keys())
        == {"0", "1", "2"}
    )

    check(
        "Missing evidence is not scored as zero",
        replication["missing_evidence"]["score"] is None
        and replication["missing_evidence"][
            "treat_as_zero"
        ] is False
    )

    # ==================================================
    # 7. QUALITY AND WORKFLOW: 4 CHECKS
    # ==================================================

    log("\n[7] CHECK QUALITY AND WORKFLOW")

    check(
        "Original quality control procedures",
        all(
            original["quality_control"].get(key) is True
            for key in [
                "iterative_code_refinement",
                "team_discussion",
                "cross_checking",
                "consensus_resolution"
            ]
        )
    )

    check(
        "SHA256 integrity verification",
        replication["integrity_verification"]["enabled"]
        and replication["integrity_verification"][
            "algorithm"
        ] == "SHA256"
    )

    check(
        "Evidence tracking fields",
        {
            "source_id",
            "platform_id",
            "evidence_text",
            "coding_rationale",
            "coder_id"
        }.issubset(
            replication["evidence_requirements"]
        )
    )

    workflow = replication["workflow"]

    check(
        "Replication workflow",
        len(workflow) == 10
        and len({step["id"] for step in workflow}) == 10
    )

    # ==================================================
    # 8. EXTENSIONS AND ETHICS: 3 CHECKS
    # ==================================================

    log("\n[8] CHECK EXTENSIONS AND ETHICS")

    check(
        "Extensions distinguished from original study",
        extensions["status"] == "PROPOSED"
        and bool(extensions["note"])
    )

    check(
        "Experimental configuration",
        extensions["experimental_rounds"] == 3
        and extensions["random_seeds"] == [42, 43, 44]
    )

    check(
        "Research constraints",
        constraints["public_documents_only"] is True
        and constraints["collect_personal_data"] is False
        and constraints["interact_with_children"] is False
        and constraints["simulate_harmful_behavior"] is False
        and constraints["build_website"] is False
        and constraints["claim_real_world_effectiveness"] is False
    )


def save_results():

    total = len(results)

    passed = sum(
        result["passed"]
        for result in results
    )

    failed = total - passed

    success = (
        total == EXPECTED_CHECKS
        and failed == 0
    )

    status = "SUCCESS" if success else "FAILED"

    summary = {
        "project_id": "DT160",
        "step": "2.3",
        "expected_checks": EXPECTED_CHECKS,
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "status": status,
        "checks": results
    }

    OUTPUT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    OUTPUT_PATH.write_text(
        json.dumps(
            summary,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"EXPECTED CHECKS: {EXPECTED_CHECKS}")
    log(f"TOTAL CHECKS: {total}")
    log(f"PASSED: {passed}")
    log(f"FAILED: {failed}")
    log(f"METHODOLOGY STATUS: {status}")

    if success:
        log("READY FOR STEP 2.4")
    else:
        log("PLEASE REVIEW VALIDATION ERRORS")

    log(
        f"\n[SAVED] "
        f"{OUTPUT_PATH.relative_to(ROOT_DIR)}"
    )

    LOG_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    LOG_PATH.write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    try:
        validate_methodology()

    except Exception as error:
        check(
            f"Unexpected error: {error}",
            False
        )

    success = save_results()

    raise SystemExit(0 if success else 1)
