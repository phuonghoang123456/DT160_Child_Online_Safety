
import csv
import json
import hashlib

from pathlib import Path
from collections import Counter

import pandas as pd


# ==========================================================
# 1. PROJECT PATHS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

REFERENCE_DIR = ROOT_DIR / "data" / "reference"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CODED_DIR = ROOT_DIR / "data" / "coded"
MANIFEST_DIR = ROOT_DIR / "data" / "manifest"
METRICS_DIR = ROOT_DIR / "results" / "metrics"
LOG_DIR = ROOT_DIR / "logs"

for directory in [
    REFERENCE_DIR,
    PROCESSED_DIR,
    CODED_DIR,
    MANIFEST_DIR,
    METRICS_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)

CSV_FILE = (
    REFERENCE_DIR / "original_reference_results.csv"
)

JSON_FILE = (
    REFERENCE_DIR / "original_reference_results.json"
)

MATRIX_FILE = (
    REFERENCE_DIR / "original_reference_matrix.csv"
)

VALIDATION_FILE = (
    METRICS_DIR / "reference_results_validation.json"
)

PAPER_FILE = ROOT_DIR / "papers" / "original_paper.pdf"

PAPER_DOI = "10.1093/cybsec/tyag016"

PLATFORMS = {
    "RB": "Roblox",
    "MC": "Minecraft",
    "FN": "Fortnite",
    "PS": "PlayStation",
    "XB": "Xbox"
}

THEMES = {
    "T01": "Age restrictions and measures",
    "T02": "Parental settings",
    "T03": "User empowerment features",
    "T04": "Moderation",
    "T05": "Prohibition and zero tolerance policy",
    "T06": "User information and support"
}

THEME_CRITERIA_COUNTS = {
    "T01": 3,
    "T02": 7,
    "T03": 4,
    "T04": 2,
    "T05": 3,
    "T06": 2
}

SYMBOL_MAPPING = {
    "7": 0,
    "\u2713": 1,
    "\u2713\u2713": 2
}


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


def save_csv(path, dataframe):

    dataframe.to_csv(
        path,
        index=False,
        encoding="utf-8-sig"
    )


# ==========================================================
# 3. NORMALIZE REFERENCE DATA
# ==========================================================

def normalize_reference(dataframe):

    df = dataframe.copy()

    text_columns = [
        "reference_id",
        "platform_id",
        "platform_name",
        "theme_id",
        "criterion_id",
        "criterion_name",
        "original_symbol",
        "paper_doi",
        "evidence_file",
        "evidence_sha256"
    ]

    for column in text_columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    integer_columns = [
        "reference_table",
        "pdf_page",
        "reference_score"
    ]

    for column in integer_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        ).astype("Int64")

    df["theme_name"] = df["theme_id"].map(THEMES)

    df["maximum_score"] = 2

    df["measure_mentioned"] = (
        df["reference_score"] >= 1
    ).astype(int)

    df["specific_measure"] = (
        df["reference_score"] == 2
    ).astype(int)

    df["normalized_score_percent"] = (
        df["reference_score"] / 2 * 100
    )

    df["dataset_role"] = "PUBLISHED_REFERENCE"

    platform_order = {
        platform_id: index
        for index, platform_id in enumerate(PLATFORMS)
    }

    df["_platform_order"] = (
        df["platform_id"].map(platform_order)
    )

    df = df.sort_values([
        "criterion_id",
        "_platform_order"
    ])

    df = df.drop(
        columns=["_platform_order"]
    ).reset_index(drop=True)

    return df


# ==========================================================
# 4. CALCULATE METRICS
# ==========================================================

def calculate_metrics(scores):

    scores = [int(score) for score in scores]

    count = len(scores)

    if count == 0:

        raise ValueError("Empty score group")

    distribution = Counter(scores)

    total = sum(scores)

    return {
        "criterion_count": count,
        "score_0_count": distribution[0],
        "score_1_count": distribution[1],
        "score_2_count": distribution[2],
        "total_score": total,
        "maximum_score": count * 2,
        "mean_score": round(total / count, 6),
        "coverage_percent": round(
            (distribution[1] + distribution[2])
            / count * 100,
            4
        ),
        "specific_measure_percent": round(
            distribution[2] / count * 100,
            4
        ),
        "normalized_score_percent": round(
            total / (count * 2) * 100,
            4
        )
    }


# ==========================================================
# 5. PLATFORM METRICS
# ==========================================================

def build_platform_metrics(df):

    rows = []

    for platform_id, platform_name in PLATFORMS.items():

        subset = df[
            df["platform_id"] == platform_id
        ]

        metrics = calculate_metrics(
            subset["reference_score"].tolist()
        )

        rows.append({
            "platform_id": platform_id,
            "platform_name": platform_name,
            **metrics,
            "dataset_role": "PUBLISHED_REFERENCE"
        })

    return pd.DataFrame(rows)


# ==========================================================
# 6. THEME METRICS
# ==========================================================

def build_theme_metrics(df):

    rows = []

    for theme_id, theme_name in THEMES.items():

        subset = df[
            df["theme_id"] == theme_id
        ]

        metrics = calculate_metrics(
            subset["reference_score"].tolist()
        )

        rows.append({
            "theme_id": theme_id,
            "theme_name": theme_name,
            **metrics,
            "dataset_role": "PUBLISHED_REFERENCE"
        })

    return pd.DataFrame(rows)


# ==========================================================
# 7. PLATFORM-THEME METRICS
# ==========================================================

def build_platform_theme_metrics(df):

    rows = []

    for platform_id, platform_name in PLATFORMS.items():

        for theme_id, theme_name in THEMES.items():

            subset = df[
                (df["platform_id"] == platform_id)
                & (df["theme_id"] == theme_id)
            ]

            metrics = calculate_metrics(
                subset["reference_score"].tolist()
            )

            rows.append({
                "platform_id": platform_id,
                "platform_name": platform_name,
                "theme_id": theme_id,
                "theme_name": theme_name,
                **metrics,
                "dataset_role": "PUBLISHED_REFERENCE"
            })

    return pd.DataFrame(rows)


# ==========================================================
# 8. INDEPENDENT EVALUATION TEMPLATE
#
# IMPORTANT:
# Published scores must not be copied into this template.
# ==========================================================

def build_evaluation_template(df):

    rows = []

    metadata_columns = [
        "platform_id",
        "platform_name",
        "theme_id",
        "theme_name",
        "criterion_id",
        "criterion_name"
    ]

    metadata = df[metadata_columns]

    for period in ["historical", "current"]:

        for row in metadata.to_dict("records"):

            rows.append({
                "evaluation_id": (
                    f"{period.upper()}_"
                    f"{row['platform_id']}_"
                    f"{row['criterion_id']}"
                ),
                "period": period,
                **row,
                "assigned_score": None,
                "source_id": "",
                "evidence_file": "",
                "evidence_locator": "",
                "evidence_quote": "",
                "coding_reason": "",
                "coder_id": "",
                "review_status": "PENDING",
                "evaluation_status": "NOT_EVALUATED"
            })

    return pd.DataFrame(rows)


# ==========================================================
# 9. VALIDATION
# ==========================================================

def validate(
    df,
    original_json,
    original_matrix,
    previous_validation,
    platform_metrics,
    theme_metrics,
    platform_theme_metrics,
    template
):

    csv_scores = {
        str(row["reference_id"]):
        int(row["reference_score"])
        for row in df.to_dict("records")
    }

    json_scores = {
        str(row["reference_id"]):
        int(row["reference_score"])
        for row in original_json["results"]
    }

    matrix_scores = {}

    for row in original_matrix.to_dict("records"):

        for platform_id, platform_name in PLATFORMS.items():

            key = (
                f"{platform_id}_{row['criterion_id']}"
            )

            matrix_scores[key] = int(
                row[platform_name]
            )

    expected_pairs = {
        (platform_id, f"EC{i:02d}")
        for platform_id in PLATFORMS
        for i in range(1, 22)
    }

    actual_pairs = set(
        zip(df["platform_id"], df["criterion_id"])
    )

    actual_theme_counts = (
        df.groupby("theme_id")["criterion_id"]
        .nunique()
        .to_dict()
    )

    template_period_counts = (
        template["period"]
        .value_counts()
        .to_dict()
    )

    checks = {

        "Previous step completed": (
            previous_validation["status"] == "SUCCESS"
        ),

        "Paper DOI": (
            original_json["paper_doi"] == PAPER_DOI
        ),

        "Original paper integrity": (
            sha256_file(PAPER_FILE)
            == original_json["paper_sha256"]
        ),

        "Reference row count": (
            len(df) == 105
        ),

        "Unique reference IDs": (
            df["reference_id"].nunique() == 105
        ),

        "Platform count": (
            df["platform_id"].nunique() == 5
        ),

        "Criterion count": (
            df["criterion_id"].nunique() == 21
        ),

        "Theme count": (
            df["theme_id"].nunique() == 6
        ),

        "Complete platform-criterion pairs": (
            actual_pairs == expected_pairs
        ),

        "Valid score values": (
            df["reference_score"]
            .isin([0, 1, 2])
            .all()
        ),

        "No missing scores": (
            df["reference_score"].notna().all()
        ),

        "CSV and JSON score consistency": (
            csv_scores == json_scores
        ),

        "CSV and matrix score consistency": (
            csv_scores == matrix_scores
        ),

        "Symbol-score consistency": (
            df["original_symbol"]
            .map(SYMBOL_MAPPING)
            .eq(df["reference_score"])
            .fillna(False)
            .all()
        ),

        "Theme criterion distribution": (
            actual_theme_counts
            == THEME_CRITERIA_COUNTS
        ),

        "Evidence image integrity": all(
            (ROOT_DIR / row["evidence_file"]).is_file()
            and sha256_file(
                ROOT_DIR / row["evidence_file"]
            ) == row["evidence_sha256"]
            for row in df.to_dict("records")
        ),

        "Platform metrics count": (
            len(platform_metrics) == 5
        ),

        "Theme metrics count": (
            len(theme_metrics) == 6
        ),

        "Platform-theme metrics count": (
            len(platform_theme_metrics) == 30
        ),

        "Platform score reconciliation": (
            int(platform_metrics["total_score"].sum())
            == int(df["reference_score"].sum())
        ),

        "Theme score reconciliation": (
            int(theme_metrics["total_score"].sum())
            == int(df["reference_score"].sum())
        ),

        "Platform-theme score reconciliation": (
            int(
                platform_theme_metrics["total_score"].sum()
            ) == int(df["reference_score"].sum())
        ),

        "Valid normalized percentages": (
            df["normalized_score_percent"]
            .between(0, 100)
            .all()
        ),

        "Evaluation template row count": (
            len(template) == 210
        ),

        "Unique evaluation IDs": (
            template["evaluation_id"].nunique() == 210
        ),

        "Historical and current records": (
            template_period_counts == {
                "historical": 105,
                "current": 105
            }
        ),

        "Independent scores remain empty": (
            template["assigned_score"].isna().all()
        ),

        "Published scores excluded from template": (
            "reference_score" not in template.columns
            and "original_symbol" not in template.columns
            and "normalized_score_percent"
            not in template.columns
        ),

        "Initial evaluation status": (
            template["evaluation_status"]
            .eq("NOT_EVALUATED")
            .all()
        ),

        "Reference dataset role": (
            df["dataset_role"]
            .eq("PUBLISHED_REFERENCE")
            .all()
        )
    }

    return {
        name: bool(result)
        for name, result in checks.items()
    }


# ==========================================================
# 10. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    def log(message):

        print(message)
        logs.append(str(message))

    log("=" * 65)
    log("DT160 - REFERENCE DATA NORMALIZATION")
    log("=" * 65)

    log("\n[1] CHECK INPUT FILES")

    input_files = [
        CSV_FILE,
        JSON_FILE,
        MATRIX_FILE,
        VALIDATION_FILE,
        PAPER_FILE
    ]

    for path in input_files:

        if not path.is_file():

            log(f"[FAIL] Missing: {path}")

            return False

        log(f"[PASS] {path.relative_to(ROOT_DIR)}")

    original_df = pd.read_csv(
        CSV_FILE,
        encoding="utf-8-sig"
    )

    original_json = load_json(JSON_FILE)

    original_matrix = pd.read_csv(
        MATRIX_FILE,
        encoding="utf-8-sig"
    )

    previous_validation = load_json(
        VALIDATION_FILE
    )

    log("\n[2] NORMALIZE REFERENCE DATA")

    df = normalize_reference(original_df)

    log(f"REFERENCE ROWS: {len(df)}")

    log(
        f"REFERENCE SCORE TOTAL: "
        f"{int(df['reference_score'].sum())}"
    )

    log("\n[3] PLATFORM METRICS")

    platform_metrics = build_platform_metrics(df)

    for row in platform_metrics.to_dict("records"):

        log(
            f"{row['platform_name']} | "
            f"SCORE: {row['total_score']}/"
            f"{row['maximum_score']} | "
            f"COVERAGE: "
            f"{row['coverage_percent']:.2f}% | "
            f"SPECIFIC: "
            f"{row['specific_measure_percent']:.2f}% | "
            f"NORMALIZED: "
            f"{row['normalized_score_percent']:.2f}%"
        )

    log("\n[4] THEME METRICS")

    theme_metrics = build_theme_metrics(df)

    for row in theme_metrics.to_dict("records"):

        log(
            f"{row['theme_id']} | "
            f"SCORE: {row['total_score']}/"
            f"{row['maximum_score']} | "
            f"COVERAGE: "
            f"{row['coverage_percent']:.2f}%"
        )

    log("\n[5] PLATFORM-THEME METRICS")

    platform_theme_metrics = (
        build_platform_theme_metrics(df)
    )

    log(
        f"PLATFORM-THEME ROWS: "
        f"{len(platform_theme_metrics)}"
    )

    log("\n[6] INDEPENDENT EVALUATION TEMPLATE")

    template = build_evaluation_template(df)

    historical_count = int(
        (template["period"] == "historical").sum()
    )

    current_count = int(
        (template["period"] == "current").sum()
    )

    log(f"HISTORICAL ROWS: {historical_count}")

    log(f"CURRENT ROWS: {current_count}")

    log(f"TOTAL TEMPLATE ROWS: {len(template)}")

    log(
        f"ASSIGNED SCORES: "
        f"{template['assigned_score'].notna().sum()}"
    )

    log("\n[7] VALIDATION")

    checks = validate(
        df,
        original_json,
        original_matrix,
        previous_validation,
        platform_metrics,
        theme_metrics,
        platform_theme_metrics,
        template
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

    output_files = []

    if success:

        log("\n[8] SAVE OUTPUT FILES")

        outputs = {
            PROCESSED_DIR
            / "normalized_reference_results.csv": df,

            REFERENCE_DIR
            / "reference_platform_metrics.csv":
            platform_metrics,

            REFERENCE_DIR
            / "reference_theme_metrics.csv":
            theme_metrics,

            REFERENCE_DIR
            / "reference_platform_theme_metrics.csv":
            platform_theme_metrics,

            CODED_DIR
            / "independent_evaluation_template.csv":
            template
        }

        for path, dataframe in outputs.items():

            # Do not overwrite an evaluation file
            # after independent coding has started.
            if path == (
                CODED_DIR
                / "independent_evaluation_template.csv"
            ) and path.exists():

                existing = pd.read_csv(path)

                if not existing.fillna("").equals(
                    dataframe.fillna("")
                ):

                    log(
                        "[SKIP] Existing evaluation "
                        "template preserved"
                    )

                    continue

            save_csv(path, dataframe)

            output_files.append(path)

            log(
                f"[SAVED] {path.relative_to(ROOT_DIR)}"
            )

        log("\n[9] BUILD SHA256 MANIFEST")

        protected_files = [
            CSV_FILE,
            JSON_FILE,
            MATRIX_FILE
        ] + [
            path for path in output_files
            if path.parent != CODED_DIR
        ]

        manifest = []

        for path in protected_files:

            manifest.append({
                "file_path": path.relative_to(
                    ROOT_DIR
                ).as_posix(),
                "file_size": path.stat().st_size,
                "sha256": sha256_file(path),
                "dataset_role": "PUBLISHED_REFERENCE"
            })

        manifest_path = (
            MANIFEST_DIR
            / "reference_integrity_manifest.json"
        )

        save_json(
            manifest_path,
            {
                "project_id": "DT160",
                "paper_doi": PAPER_DOI,
                "file_count": len(manifest),
                "files": manifest
            }
        )

        log(
            f"[SAVED] "
            f"{manifest_path.relative_to(ROOT_DIR)}"
        )

        log(f"PROTECTED FILES: {len(manifest)}")

    summary = {
        "project_id": "DT160",
        "step": "2.8",
        "paper_doi": PAPER_DOI,
        "reference_rows": len(df),
        "platform_count": 5,
        "theme_count": 6,
        "criterion_count": 21,
        "platform_theme_rows": len(
            platform_theme_metrics
        ),
        "historical_template_rows": historical_count,
        "current_template_rows": current_count,
        "evaluation_template_rows": len(template),
        "assigned_scores_in_new_template": 0,
        "overall_metrics": calculate_metrics(
            df["reference_score"].tolist()
        ),
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "status": "SUCCESS" if success else "FAILED"
    }

    save_json(
        METRICS_DIR
        / "reference_normalization_validation.json",
        summary
    )

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"REFERENCE ROWS: {len(df)}")

    log("PLATFORM METRICS: 5")

    log("THEME METRICS: 6")

    log(
        f"PLATFORM-THEME METRICS: "
        f"{len(platform_theme_metrics)}"
    )

    log(f"HISTORICAL TEMPLATE ROWS: {historical_count}")

    log(f"CURRENT TEMPLATE ROWS: {current_count}")

    log(f"TOTAL EVALUATION ROWS: {len(template)}")

    log("ASSIGNED SCORES IN NEW TEMPLATE: 0")

    log(f"TOTAL CHECKS: {total}")

    log(f"PASSED: {passed}")

    log(f"FAILED: {failed}")

    log(
        "NORMALIZATION STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    if success:

        log("READY FOR STEP 2.9")

    else:

        log("PLEASE REVIEW VALIDATION ERRORS")

    (LOG_DIR / "reference_normalization.log").write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
