
import json
import hashlib
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]

PROFILE_PATH = (
    ROOT_DIR / "docs" / "research"
    / "research_profile.json"
)

METADATA_PATH = (
    ROOT_DIR / "docs" / "research"
    / "paper_metadata.json"
)

CONFIG_PATH = (
    ROOT_DIR / "configs"
    / "research_config.json"
)

PAPER_PATH = (
    ROOT_DIR / "papers"
    / "original_paper.pdf"
)

OUTPUT_PATH = (
    ROOT_DIR / "results" / "metrics"
    / "research_profile_validation.json"
)

LOG_PATH = (
    ROOT_DIR / "logs"
    / "research_profile_validation.log"
)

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
    with open(path, "r", encoding="utf-8-sig") as file:
        return json.load(file)


def calculate_sha256(path):
    sha256 = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(
            lambda: file.read(65536), b""
        ):
            sha256.update(block)

    return sha256.hexdigest()


def validate_profile():

    log("=" * 65)
    log("DT160 - RESEARCH PROFILE VALIDATION")
    log("=" * 65)

    # ------------------------------------------------------
    # 1. CHECK INPUT FILES
    # ------------------------------------------------------

    log("\n[1] CHECK INPUT FILES")

    for path in [
        PROFILE_PATH,
        METADATA_PATH,
        CONFIG_PATH,
        PAPER_PATH
    ]:
        check(
            str(path.relative_to(ROOT_DIR)),
            path.is_file()
            and path.stat().st_size > 0
        )

    if not all(item["passed"] for item in results):
        return

    profile = load_json(PROFILE_PATH)
    metadata = load_json(METADATA_PATH)
    config = load_json(CONFIG_PATH)

    paper = profile["paper"]
    research = profile["research"]
    platforms = profile["platforms"]
    scope = profile["scope"]

    # ------------------------------------------------------
    # 2. CHECK PAPER INFORMATION
    # ------------------------------------------------------

    log("\n[2] CHECK PAPER INFORMATION")

    check(
        "Project ID",
        profile["project_id"] == "DT160"
    )

    check(
        "Paper DOI",
        paper["doi"] == "10.1093/cybsec/tyag016"
    )

    check(
        "DOI matches extracted metadata",
        paper["doi"] == metadata["doi"]
    )

    check(
        "DOI matches research configuration",
        paper["doi"] == config["paper_doi"]
    )

    check(
        "Publication year",
        paper["publication_year"] == 2026
    )

    check(
        "Paper page count",
        paper["pages"] == metadata["page_count"] == 22
    )

    check(
        "Author count",
        len(paper["authors"]) == 6
    )

    check(
        "Paper SHA256 integrity",
        calculate_sha256(PAPER_PATH)
        == metadata["sha256"]
    )

    # ------------------------------------------------------
    # 3. CHECK RESEARCH QUESTIONS
    # ------------------------------------------------------

    log("\n[3] CHECK RESEARCH QUESTIONS")

    check(
        "SCP framework",
        research["framework_abbreviation"] == "SCP"
    )

    check(
        "Main research objective",
        bool(research["main_objective"].strip())
    )

    check(
        "Original research question",
        bool(
            research[
                "original_research_question"
            ].strip()
        )
    )

    questions = research["replication_questions"]

    check(
        "Replication question count",
        len(questions) == 4
    )

    check(
        "Unique research question IDs",
        len({q["id"] for q in questions}) == 4
    )

    # ------------------------------------------------------
    # 4. CHECK PLATFORMS
    # ------------------------------------------------------

    log("\n[4] CHECK PLATFORMS")

    expected_platforms = {
        "Roblox",
        "Minecraft",
        "Fortnite",
        "PlayStation",
        "Xbox"
    }

    actual_platforms = {
        platform["name"]
        for platform in platforms
    }

    check(
        "Platform count",
        len(platforms) == 5
    )

    check(
        "Expected platform names",
        actual_platforms == expected_platforms
    )

    check(
        "Unique platform IDs",
        len({p["id"] for p in platforms}) == 5
    )

    game_count = sum(
        p["type"] == "game"
        for p in platforms
    )

    console_count = sum(
        p["type"] == "console"
        for p in platforms
    )

    check("Game count", game_count == 3)
    check("Console count", console_count == 2)

    for platform in platforms:
        log(
            f"    {platform['id']} | "
            f"{platform['name']} | "
            f"{platform['type']}"
        )

    # ------------------------------------------------------
    # 5. CHECK RESEARCH SCOPE
    # ------------------------------------------------------

    log("\n[5] CHECK RESEARCH SCOPE")

    check(
        "Theme count",
        scope["theme_count"] == 6
    )

    check(
        "Subcategory count",
        scope["subcategory_count"] == 15
    )

    check(
        "SCP technique count",
        scope["scp_technique_count"] == 25
    )

    check(
        "Reference tables",
        scope["reference_tables"]
        == [3, 4, 5, 6, 7, 8]
    )

    # ------------------------------------------------------
    # 6. CHECK REPLICATION DESIGN
    # ------------------------------------------------------

    log("\n[6] CHECK REPLICATION DESIGN")

    design = profile["replication_design"]

    check(
        "Python implementation",
        design["programming_language"] == "Python"
    )

    check(
        "No website required",
        design["build_website"] is False
    )

    check(
        "Historical replication enabled",
        design["historical_replication"] is True
    )

    check(
        "Current policy analysis enabled",
        design["current_policy_analysis"] is True
    )

    check(
        "Improved method enabled",
        design["improved_method"] is True
    )

    # ------------------------------------------------------
    # 7. CHECK ETHICAL CONSTRAINTS
    # ------------------------------------------------------

    log("\n[7] CHECK ETHICAL CONSTRAINTS")

    ethics = profile["ethical_constraints"]

    check(
        "Public documents only",
        ethics["public_documents_only"] is True
    )

    check(
        "No personal data collection",
        ethics["collect_personal_data"] is False
    )

    check(
        "No interaction with children",
        ethics["interact_with_children"] is False
    )

    check(
        "Preserve source evidence",
        ethics["preserve_source_evidence"] is True
    )


def save_results():

    total = len(results)

    passed = sum(
        item["passed"] for item in results
    )

    failed = total - passed

    success = total == 35 and failed == 0

    status = "SUCCESS" if success else "FAILED"

    summary = {
        "project_id": "DT160",
        "step": "2.2",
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

    log(f"TOTAL CHECKS: {total}")
    log(f"PASSED: {passed}")
    log(f"FAILED: {failed}")
    log(f"PROFILE STATUS: {status}")

    if success:
        log("READY FOR STEP 2.3")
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
        validate_profile()

    except Exception as error:
        check(
            f"Unexpected error: {error}",
            False
        )

    success = save_results()

    raise SystemExit(0 if success else 1)
