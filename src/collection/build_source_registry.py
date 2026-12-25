
import json
import csv
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse


ROOT_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = ROOT_DIR / "data" / "reference"
MANIFEST_DIR = ROOT_DIR / "data" / "manifest"
METRICS_DIR = ROOT_DIR / "results" / "metrics"
LOG_DIR = ROOT_DIR / "logs"

for directory in [
    OUTPUT_DIR,
    MANIFEST_DIR,
    METRICS_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 1. ORIGINAL PAPER INFORMATION
# ==========================================================

PAPER_DOI = "10.1093/cybsec/tyag016"

PLATFORMS = {
    "RB": {
        "name": "Roblox",
        "folder": "roblox",
        "type": "game",
        "table": 1,
        "table_access_date": "2024-06-09"
    },
    "MC": {
        "name": "Minecraft",
        "folder": "minecraft",
        "type": "game",
        "table": 1,
        "table_access_date": "2024-06-09"
    },
    "FN": {
        "name": "Fortnite",
        "folder": "fortnite",
        "type": "game",
        "table": 1,
        "table_access_date": "2024-06-10"
    },
    "PS": {
        "name": "PlayStation",
        "folder": "playstation",
        "type": "console",
        "table": 2,
        "table_access_date": "2025-07-15"
    },
    "XB": {
        "name": "Xbox",
        "folder": "xbox",
        "type": "console",
        "table": 2,
        "table_access_date": "2025-07-15"
    }
}


# ==========================================================
# 2. SOURCE DEFINITIONS
# ==========================================================

# Format:
# reference_number, platform_id, title, category, URL

SOURCE_DEFINITIONS = [
    (
        138, "RB",
        "Roblox Community Standards",
        "community_standards",
        "https://en.help.roblox.com/hc/en-us/articles/203313410-Roblox-Community-Standards"
    ),
    (
        139, "RB",
        "Roblox Parental Control Instructions",
        "parental_controls",
        "https://cdn.buttercms.com/PndQirxRSeG82Wc2kdnV"
    ),
    (
        140, "RB",
        "Safety and Civility at Roblox",
        "safety_guidelines",
        "https://en.help.roblox.com/hc/en-us/articles/4407444339348-Safety-Civility-at-Roblox"
    ),
    (
        141, "MC",
        "Minecraft End User License Agreement",
        "eula",
        "https://www.minecraft.net/en-us/eula"
    ),
    (
        142, "MC",
        "Minecraft Community Standards",
        "community_standards",
        "https://www.minecraft.net/en-us/community-standards"
    ),
    (
        143, "MC",
        "Minecraft Usage Guidelines",
        "usage_guidelines",
        "https://www.minecraft.net/en-us/usage-guidelines"
    ),
    (
        144, "MC",
        "Parental Controls in Minecraft",
        "parental_controls",
        "https://www.minecraft.net/en-us/article/parental-controls"
    ),
    (
        145, "FN",
        "Fortnite End User License Agreement",
        "eula",
        "https://www.fortnite.com/eula"
    ),
    (
        146, "FN",
        "The Fortnite Island Creator Rules",
        "creator_rules",
        "https://www.fortnite.com/news/fortnite-island-creator-rules"
    ),
    (
        147, "PS",
        "How to Set Parental Controls on PlayStation Consoles",
        "parental_controls",
        "https://www.playstation.com/en-gb/support/account/ps5-parental-controls-spending-limits/"
    ),
    (
        148, "PS",
        "PlayStation Safety",
        "safety_guidelines",
        "https://www.playstation.com/en-gb/support/safety/"
    ),
    (
        149, "PS",
        "How to Block or Unblock Players on PSN",
        "blocking",
        "https://www.playstation.com/en-gb/support/account/block-players-psn/"
    ),
    (
        150, "PS",
        "How to Make a Report on PSN",
        "reporting",
        "https://www.playstation.com/en-gb/support/account/ps5-report-behaviour/"
    ),
    (
        151, "PS",
        "PlayStation Network Rules",
        "network_rules",
        "https://www.playstation.com/en-gb/legal/psn-rules/"
    ),
    (
        152, "PS",
        "PlayStation Network Code of Conduct",
        "code_of_conduct",
        "https://www.playstation.com/en-us/support/account/community-code-of-conduct"
    ),
    (
        153, "XB",
        "Digital Safety at Xbox",
        "safety_guidelines",
        "https://www.xbox.com/en-GB/legal/digital-safety-at-xbox"
    ),
    (
        154, "XB",
        "Xbox Family Hub",
        "parental_controls",
        "https://www.xbox.com/en-GB/family-hub"
    ),
    (
        155, "XB",
        "Xbox Child Account",
        "child_account",
        "https://www.xbox.com/en-GB/family-hub/child-account"
    ),
    (
        156, "XB",
        "Xbox Community Standards",
        "community_standards",
        "https://www.xbox.com/en-GB/legal/community-standards"
    )
]


# ==========================================================
# 3. BUILD SOURCE REGISTRY
# ==========================================================

def build_registry():

    registry = []

    for index, definition in enumerate(
        SOURCE_DEFINITIONS, start=1
    ):

        reference, platform_id, title, category, url = (
            definition
        )

        platform = PLATFORMS[platform_id]

        source = {
            "source_id": f"SRC{index:03d}",
            "reference_number": reference,
            "paper_doi": PAPER_DOI,
            "paper_table": platform["table"],
            "platform_id": platform_id,
            "platform_name": platform["name"],
            "platform_type": platform["type"],
            "platform_folder": platform["folder"],
            "document_title": title,
            "document_category": category,
            "source_url": url,
            "table_access_date": platform[
                "table_access_date"
            ],
            "url_verification_status": "NOT_VERIFIED",
            "source_status": "REGISTERED",
            "notes": (
                "Candidate URL. Verify against the original "
                "reference and document content before use."
            )
        }

        registry.append(source)

    return registry


# ==========================================================
# 4. BUILD COLLECTION MANIFEST
# ==========================================================

def build_manifest(registry):

    manifest = []

    for source in registry:

        for period in ["historical", "current"]:

            source_id = source["source_id"]
            platform_folder = source["platform_folder"]

            suffix = (
                "HIST" if period == "historical"
                else "CURR"
            )

            target_folder = (
                f"data/raw/{period}/"
                f"{platform_folder}"
            )

            record = {
                "record_id": f"{source_id}_{suffix}",
                "source_id": source_id,
                "platform_id": source["platform_id"],
                "platform_name": source["platform_name"],
                "period": period,
                "target_period": (
                    "2024-2025"
                    if period == "historical"
                    else "2026"
                ),
                "document_title": source[
                    "document_title"
                ],
                "source_url": source["source_url"],
                "resolved_url": "",
                "archive_url": "",
                "document_version": "",
                "publication_date": "",
                "archive_capture_date": "",
                "actual_access_date": "",
                "target_folder": target_folder,
                "local_file": "",
                "file_format": "",
                "file_size_bytes": "",
                "sha256": "",
                "http_status": "",
                "collection_status": "PENDING",
                "historical_version_verified": False,
                "evidence_status": "NOT_EVALUATED",
                "notes": ""
            }

            manifest.append(record)

    return manifest


# ==========================================================
# 5. SAVE FILES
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
        raise ValueError("No rows to save.")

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
# 6. VALIDATE REGISTRY AND MANIFEST
# ==========================================================

def validate(registry, manifest):

    checks = {}

    source_ids = [
        row["source_id"] for row in registry
    ]

    references = [
        row["reference_number"] for row in registry
    ]

    platform_counts = Counter(
        row["platform_id"] for row in registry
    )

    period_counts = Counter(
        row["period"] for row in manifest
    )

    expected_counts = {
        "RB": 3,
        "MC": 4,
        "FN": 2,
        "PS": 6,
        "XB": 4
    }

    checks["Source count"] = len(registry) == 19

    checks["Unique source IDs"] = (
        len(set(source_ids)) == len(registry)
    )

    checks["Reference numbers 138-156"] = (
        sorted(references) == list(range(138, 157))
    )

    checks["Platform count"] = (
        len(platform_counts) == 5
    )

    checks["Expected source distribution"] = (
        dict(platform_counts) == expected_counts
    )

    checks["Table 1 source count"] = (
        sum(r["paper_table"] == 1 for r in registry)
        == 9
    )

    checks["Table 2 source count"] = (
        sum(r["paper_table"] == 2 for r in registry)
        == 10
    )

    checks["Valid URL structure"] = all(
        urlparse(row["source_url"]).scheme == "https"
        and bool(urlparse(row["source_url"]).netloc)
        for row in registry
    )

    checks["Manifest record count"] = (
        len(manifest) == 38
    )

    checks["Historical record count"] = (
        period_counts["historical"] == 19
    )

    checks["Current record count"] = (
        period_counts["current"] == 19
    )

    checks["Unique manifest record IDs"] = (
        len({
            row["record_id"] for row in manifest
        }) == len(manifest)
    )

    checks["Manifest source references"] = all(
        row["source_id"] in source_ids
        for row in manifest
    )

    checks["Target folders exist"] = all(
        (ROOT_DIR / row["target_folder"]).is_dir()
        for row in manifest
    )

    checks["Initial collection status"] = all(
        row["collection_status"] == "PENDING"
        for row in manifest
    )

    checks["Historical evidence not fabricated"] = all(
        not row["historical_version_verified"]
        for row in manifest
    )

    return checks


# ==========================================================
# 7. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    def log(message):
        print(message)
        logs.append(str(message))

    log("=" * 65)
    log("DT160 - ORIGINAL SOURCE REGISTRY")
    log("=" * 65)

    registry = build_registry()
    manifest = build_manifest(registry)

    log("\n[1] ORIGINAL SOURCES")

    for source in registry:

        log(
            f"{source['source_id']} | "
            f"REF {source['reference_number']} | "
            f"{source['platform_name']} | "
            f"{source['document_title']}"
        )

    log("\n[2] SOURCE DISTRIBUTION")

    platform_counts = Counter(
        row["platform_name"] for row in registry
    )

    for name, count in platform_counts.items():
        log(f"{name}: {count}")

    log(f"TOTAL SOURCES: {len(registry)}")

    log("\n[3] COLLECTION MANIFEST")

    period_counts = Counter(
        row["period"] for row in manifest
    )

    log(
        f"HISTORICAL RECORDS: "
        f"{period_counts['historical']}"
    )

    log(
        f"CURRENT RECORDS: "
        f"{period_counts['current']}"
    )

    log(f"TOTAL RECORDS: {len(manifest)}")

    log("\n[4] VALIDATION")

    checks = validate(registry, manifest)

    for name, passed in checks.items():

        status = "PASS" if passed else "FAIL"
        log(f"[{status}] {name}")

    total = len(checks)
    passed = sum(checks.values())
    failed = total - passed

    success = total == 16 and failed == 0

    # Do not overwrite a manifest containing
    # existing collection results.

    manifest_csv = (
        MANIFEST_DIR / "collection_manifest.csv"
    )

    manifest_json = (
        MANIFEST_DIR / "collection_manifest.json"
    )

    if manifest_csv.exists() or manifest_json.exists():

        log(
            "\n[WARNING] Existing manifest detected."
        )

        log(
            "Manifest files will not be overwritten."
        )

    elif success:

        save_csv(manifest_csv, manifest)
        save_json(manifest_json, manifest)

    if success:

        save_csv(
            OUTPUT_DIR / "source_registry.csv",
            registry
        )

        save_json(
            OUTPUT_DIR / "source_registry.json",
            registry
        )

    summary = {
        "project_id": "DT160",
        "step": "2.4",
        "total_sources": len(registry),
        "platform_distribution": dict(
            platform_counts
        ),
        "planned_historical_records": (
            period_counts["historical"]
        ),
        "planned_current_records": (
            period_counts["current"]
        ),
        "planned_total_records": len(manifest),
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "url_verification": "NOT_PERFORMED",
        "status": (
            "SUCCESS" if success else "FAILED"
        )
    }

    save_json(
        METRICS_DIR
        / "source_registry_validation.json",
        summary
    )

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"TOTAL SOURCES: {len(registry)}")
    log("HISTORICAL RECORDS: 19")
    log("CURRENT RECORDS: 19")
    log(f"TOTAL RECORDS: {len(manifest)}")
    log(f"TOTAL CHECKS: {total}")
    log(f"PASSED: {passed}")
    log(f"FAILED: {failed}")

    log(
        "REGISTRY STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    log("URL VERIFICATION: NOT_PERFORMED")

    if success:
        log("READY FOR STEP 2.5")
    else:
        log("PLEASE REVIEW VALIDATION ERRORS")

    (LOG_DIR / "source_registry.log").write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
