
import json
import re
import hashlib
from pathlib import Path

import pymupdf as fitz


# ==========================================================
# 1. PROJECT PATHS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

PDF_FILE = ROOT_DIR / "papers" / "original_paper.pdf"

OUTPUT_DIR = (
    ROOT_DIR / "docs" / "research" / "reference_tables"
)

METRICS_DIR = ROOT_DIR / "results" / "metrics"

LOG_DIR = ROOT_DIR / "logs"

for directory in [
    OUTPUT_DIR,
    METRICS_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 2. EXPECTED TABLES
# ==========================================================

EXPECTED_TABLES = {
    3: {
        "theme_id": "T01",
        "name": "Age restrictions and measures",
        "criteria": 3,
        "cells": 15
    },
    4: {
        "theme_id": "T02",
        "name": "Parental settings",
        "criteria": 7,
        "cells": 35
    },
    5: {
        "theme_id": "T03",
        "name": "User empowerment features",
        "criteria": 4,
        "cells": 20
    },
    6: {
        "theme_id": "T04",
        "name": "Moderation",
        "criteria": 2,
        "cells": 10
    },
    7: {
        "theme_id": "T05",
        "name": "Prohibition and zero tolerance",
        "criteria": 3,
        "cells": 15
    },
    8: {
        "theme_id": "T06",
        "name": "User information and support",
        "criteria": 2,
        "cells": 10
    }
}


# ==========================================================
# 3. UTILITIES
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


def sha256_file(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


# ==========================================================
# 4. LOCATE TABLE CAPTIONS
# ==========================================================

def locate_tables(document):

    found = {}

    for page_index, page in enumerate(document):

        text = page.get_text("text")

        normalized = re.sub(
            r"\s+", " ", text
        )

        for table_number in EXPECTED_TABLES:

            pattern = (
                rf"\bTable\s+{table_number}"
                rf"\s*\.?\s*Evaluation\b"
            )

            if re.search(
                pattern,
                normalized,
                flags=re.IGNORECASE
            ):

                found.setdefault(
                    table_number, []
                ).append(page_index)

    return found


# ==========================================================
# 5. EXPORT TABLE EVIDENCE
# ==========================================================

def export_table(document, number, page_index):

    page = document[page_index]

    image_path = (
        OUTPUT_DIR / f"table_{number:02d}_page.png"
    )

    text_path = (
        OUTPUT_DIR / f"table_{number:02d}_page.txt"
    )

    layout_path = (
        OUTPUT_DIR / f"table_{number:02d}_layout.json"
    )

    pixmap = page.get_pixmap(
        matrix=fitz.Matrix(3, 3),
        alpha=False
    )

    pixmap.save(str(image_path))

    text = page.get_text("text")

    text_path.write_text(
        text,
        encoding="utf-8"
    )

    words = page.get_text("words")

    layout = []

    for word in words:

        layout.append({
            "x0": word[0],
            "y0": word[1],
            "x1": word[2],
            "y1": word[3],
            "text": word[4],
            "block": word[5],
            "line": word[6],
            "word": word[7]
        })

    save_json(layout_path, layout)

    definition = EXPECTED_TABLES[number]

    return {
        "table_number": number,
        "theme_id": definition["theme_id"],
        "table_name": definition["name"],
        "pdf_page": page_index + 1,
        "expected_criteria": definition["criteria"],
        "expected_cells": definition["cells"],
        "image_file": image_path.relative_to(
            ROOT_DIR
        ).as_posix(),
        "text_file": text_path.relative_to(
            ROOT_DIR
        ).as_posix(),
        "layout_file": layout_path.relative_to(
            ROOT_DIR
        ).as_posix(),
        "image_sha256": sha256_file(image_path),
        "status": "AWAITING_VISUAL_VERIFICATION"
    }


# ==========================================================
# 6. MAIN PROGRAM
# ==========================================================

def main():

    logs = []

    def log(message):

        print(message)
        logs.append(str(message))

    log("=" * 65)
    log("DT160 - ORIGINAL REFERENCE TABLE EXTRACTION")
    log("=" * 65)

    if not PDF_FILE.is_file():

        log("[FAIL] Original paper not found.")

        return False

    log("[PASS] Original paper found")

    log(f"PDF SHA256: {sha256_file(PDF_FILE)}")

    records = []

    log("\n[1] LOCATE ORIGINAL TABLES")

    with fitz.open(PDF_FILE) as document:

        log(f"PDF PAGES: {len(document)}")

        found = locate_tables(document)

        for number in EXPECTED_TABLES:

            pages = found.get(number, [])

            if len(pages) != 1:

                log(
                    f"[FAIL] TABLE {number} | "
                    f"Candidate pages: "
                    f"{[p + 1 for p in pages]}"
                )

                continue

            page_index = pages[0]

            log(
                f"[PASS] TABLE {number} | "
                f"PDF PAGE: {page_index + 1}"
            )

            record = export_table(
                document,
                number,
                page_index
            )

            records.append(record)

    log("\n[2] EXPORTED EVIDENCE")

    for record in records:

        log(
            f"TABLE {record['table_number']} | "
            f"PAGE {record['pdf_page']} | "
            f"EXPECTED CELLS: "
            f"{record['expected_cells']}"
        )

        log(f"[SAVED] {record['image_file']}")

        log(f"[SAVED] {record['text_file']}")

        log(f"[SAVED] {record['layout_file']}")

    total_cells = sum(
        record["expected_cells"]
        for record in records
    )

    total_criteria = sum(
        record["expected_criteria"]
        for record in records
    )

    log("\n[3] VALIDATION")

    checks = {
        "Six tables located": len(records) == 6,

        "Expected table numbers": {
            record["table_number"]
            for record in records
        } == set(range(3, 9)),

        "Expected criteria count": (
            total_criteria == 21
        ),

        "Expected cell count": (
            total_cells == 105
        ),

        "All image files exist": all(
            (ROOT_DIR / row["image_file"]).is_file()
            for row in records
        ),

        "All text files exist": all(
            (ROOT_DIR / row["text_file"]).is_file()
            for row in records
        ),

        "All layout files exist": all(
            (ROOT_DIR / row["layout_file"]).is_file()
            for row in records
        ),

        "Image integrity": all(
            sha256_file(
                ROOT_DIR / row["image_file"]
            ) == row["image_sha256"]
            for row in records
        )
    }

    for name, passed in checks.items():

        log(
            f"[{'PASS' if passed else 'FAIL'}] "
            f"{name}"
        )

    total = len(checks)

    passed = sum(checks.values())

    failed = total - passed

    success = failed == 0

    save_json(
        OUTPUT_DIR / "reference_table_manifest.json",
        records
    )

    summary = {
        "project_id": "DT160",
        "step": "2.7.3",
        "paper_doi": "10.1093/cybsec/tyag016",
        "paper_sha256": sha256_file(PDF_FILE),
        "tables_located": len(records),
        "expected_criteria": total_criteria,
        "expected_cells": total_cells,
        "verified_scores": 0,
        "total_checks": total,
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "status": (
            "SUCCESS" if success else "FAILED"
        ),
        "visual_verification": "PENDING"
    }

    save_json(
        METRICS_DIR
        / "reference_table_extraction.json",
        summary
    )

    log("\n" + "=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"TABLES LOCATED: {len(records)}")

    log(f"EXPECTED CRITERIA: {total_criteria}")

    log(f"EXPECTED CELLS: {total_cells}")

    log("VERIFIED SCORES: 0")

    log(f"TOTAL CHECKS: {total}")

    log(f"PASSED: {passed}")

    log(f"FAILED: {failed}")

    log(
        "EXTRACTION STATUS: "
        + ("SUCCESS" if success else "FAILED")
    )

    log("VISUAL VERIFICATION: PENDING")

    if success:

        log("READY FOR STEP 2.7.4")

    else:

        log("PLEASE REVIEW TABLE LOCATIONS")

    (LOG_DIR / "reference_table_extraction.log").write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    return success


if __name__ == "__main__":

    raise SystemExit(0 if main() else 1)
