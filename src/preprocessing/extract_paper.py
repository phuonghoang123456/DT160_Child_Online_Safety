
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import pymupdf


# ==========================================================
# 1. PROJECT PATHS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

PAPER_PATH = ROOT_DIR / "papers" / "original_paper.pdf"

OUTPUT_DIR = ROOT_DIR / "docs" / "research"
PAGE_DIR = OUTPUT_DIR / "paper_pages"

TEXT_PATH = OUTPUT_DIR / "original_paper_text.txt"
JSON_PATH = OUTPUT_DIR / "original_paper_pages.json"
METADATA_PATH = OUTPUT_DIR / "paper_metadata.json"

LOG_PATH = ROOT_DIR / "logs" / "paper_extraction.log"


# ==========================================================
# 2. CREATE OUTPUT DIRECTORIES
# ==========================================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PAGE_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

logs = []


def log(message):
    print(message)
    logs.append(str(message))


# ==========================================================
# 3. SHA256 HASH
# ==========================================================

def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            sha256.update(block)

    return sha256.hexdigest()


# ==========================================================
# 4. EXTRACT PAPER
# ==========================================================

def extract_paper():

    log("=" * 65)
    log("DT160 - ORIGINAL PAPER EXTRACTION")
    log("=" * 65)

    if not PAPER_PATH.is_file():
        log("[FAIL] Original paper not found.")
        log(f"Expected path: {PAPER_PATH}")
        return False

    log(f"[PASS] PDF found: {PAPER_PATH.name}")

    file_size = PAPER_PATH.stat().st_size
    file_hash = calculate_sha256(PAPER_PATH)

    log(f"FILE SIZE: {file_size:,} bytes")
    log(f"SHA256: {file_hash}")

    pages_data = []
    full_text = []
    empty_pages = []
    total_characters = 0
    total_words = 0

    with pymupdf.open(PAPER_PATH) as document:

        if document.needs_pass:
            log("[FAIL] PDF requires a password.")
            return False

        page_count = len(document)
        pdf_metadata = document.metadata or {}

        log(f"TOTAL PAGES: {page_count}")
        log("")
        log("=" * 65)
        log("EXTRACTING PDF PAGES")
        log("=" * 65)

        for index, page in enumerate(document):

            page_number = index + 1

            # Extract the embedded text layer.
            text = page.get_text("text").strip()

            character_count = len(text)
            word_count = len(text.split())

            total_characters += character_count
            total_words += word_count

            if not text:
                empty_pages.append(page_number)
                status = "EMPTY"
            else:
                status = "SUCCESS"

            page_text_path = (
                PAGE_DIR / f"page_{page_number:03d}.txt"
            )

            page_text_path.write_text(
                text,
                encoding="utf-8"
            )

            # Save page images to verify tables and figures.
            image_path = (
                PAGE_DIR / f"page_{page_number:03d}.png"
            )

            pixmap = page.get_pixmap(
                matrix=pymupdf.Matrix(1.5, 1.5),
                alpha=False
            )

            pixmap.save(str(image_path))

            pages_data.append({
                "page_number": page_number,
                "character_count": character_count,
                "word_count": word_count,
                "status": status,
                "text_file": str(
                    page_text_path.relative_to(ROOT_DIR)
                ),
                "image_file": str(
                    image_path.relative_to(ROOT_DIR)
                ),
                "text": text
            })

            full_text.append(
                f"\n{'=' * 65}\n"
                f"PAGE {page_number}\n"
                f"{'=' * 65}\n\n"
                f"{text}\n"
            )

            log(
                f"[{status}] PAGE {page_number:02d} | "
                f"WORDS: {word_count:,} | "
                f"CHARACTERS: {character_count:,}"
            )

    # ======================================================
    # 5. SAVE EXTRACTED TEXT
    # ======================================================

    TEXT_PATH.write_text(
        "\n".join(full_text),
        encoding="utf-8"
    )

    with open(JSON_PATH, "w", encoding="utf-8") as file:
        json.dump(
            pages_data,
            file,
            ensure_ascii=False,
            indent=4
        )

    # ======================================================
    # 6. SAVE PAPER METADATA
    # ======================================================

    extraction_status = (
        "SUCCESS" if not empty_pages else "PARTIAL"
    )

    metadata = {
        "project_id": "DT160",
        "paper_title": (
            "Situational crime prevention and child online "
            "safety: a comparative analysis of "
            "metaverse-ready games"
        ),
        "doi": "10.1093/cybsec/tyag016",
        "publication_year": 2026,
        "journal": "Journal of Cybersecurity",
        "source_file": str(
            PAPER_PATH.relative_to(ROOT_DIR)
        ),
        "file_size_bytes": file_size,
        "sha256": file_hash,
        "page_count": page_count,
        "extracted_pages": page_count - len(empty_pages),
        "empty_pages": empty_pages,
        "total_characters": total_characters,
        "total_words": total_words,
        "extracted_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "extraction_method": "PyMuPDF embedded text",
        "extraction_status": extraction_status,
        "pdf_metadata": pdf_metadata
    }

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=4
        )

    # ======================================================
    # 7. FINAL SUMMARY
    # ======================================================

    log("")
    log("=" * 65)
    log("OUTPUT FILES")
    log("=" * 65)

    log(f"[SAVED] {TEXT_PATH.relative_to(ROOT_DIR)}")
    log(f"[SAVED] {JSON_PATH.relative_to(ROOT_DIR)}")
    log(f"[SAVED] {METADATA_PATH.relative_to(ROOT_DIR)}")
    log(f"[SAVED] {PAGE_DIR.relative_to(ROOT_DIR)}")

    log("")
    log("=" * 65)
    log("FINAL SUMMARY")
    log("=" * 65)

    log(f"TOTAL PAGES: {page_count}")
    log(f"EXTRACTED PAGES: {page_count - len(empty_pages)}")
    log(f"EMPTY PAGES: {len(empty_pages)}")
    log(f"TOTAL WORDS: {total_words:,}")
    log(f"TOTAL CHARACTERS: {total_characters:,}")
    log(f"EXTRACTION STATUS: {extraction_status}")

    if not empty_pages:
        log("READY FOR STEP 2.2")
    else:
        log(f"REVIEW REQUIRED FOR PAGES: {empty_pages}")

    return not empty_pages


# ==========================================================
# 8. MAIN
# ==========================================================

if __name__ == "__main__":

    success = False

    try:
        success = extract_paper()

    except Exception as error:
        log(f"[ERROR] {type(error).__name__}: {error}")

    finally:
        LOG_PATH.write_text(
            "\n".join(logs),
            encoding="utf-8"
        )

    raise SystemExit(0 if success else 1)
