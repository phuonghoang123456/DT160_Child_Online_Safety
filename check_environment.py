import sys
import json
import importlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

LIBRARIES = {
    "pandas": "pandas",
    "numpy": "numpy",
    "scipy": "scipy",
    "scikit-learn": "sklearn",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "requests": "requests",
    "beautifulsoup4": "bs4",
    "lxml": "lxml",
    "pymupdf": "pymupdf",
    "pypdf": "pypdf",
    "openpyxl": "openpyxl",
    "pytest": "pytest",
    "jupyter": "jupyter",
    "ipykernel": "ipykernel"
}

PLATFORMS = [
    "roblox",
    "minecraft",
    "fortnite",
    "playstation",
    "xbox"
]

REQUIRED_DIRECTORIES = [
    "papers",
    "docs/research",
    "docs/rubric",
    "docs/threat_model",
    "data/processed",
    "data/coded",
    "data/reference",
    "data/manifest",
    "evidence/documents",
    "evidence/screenshots",
    "src/collection",
    "src/preprocessing",
    "src/coding",
    "src/baseline",
    "src/improved",
    "src/evaluation",
    "src/visualization",
    "configs",
    "experiments/round_01",
    "experiments/round_02",
    "experiments/round_03",
    "results/tables",
    "results/figures",
    "results/metrics",
    "notebooks",
    "tests",
    "logs",
    "report"
]

for period in ["historical", "current"]:
    for platform in PLATFORMS:
        REQUIRED_DIRECTORIES.append(
            f"data/raw/{period}/{platform}"
        )

REQUIRED_FILES = [
    ".gitignore",
    "README.md",
    "requirements.txt",
    "configs/research_config.json"
]


def print_section(title):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)


def check_libraries():
    print_section("[1] CHECK PYTHON LIBRARIES")

    passed = 0
    failed = 0

    for package, module in LIBRARIES.items():
        try:
            importlib.import_module(module)
            print(f"[PASS] {package}")
            passed += 1

        except Exception as error:
            print(f"[FAIL] {package}: {error}")
            failed += 1

    print(f"\nTOTAL LIBRARIES: {len(LIBRARIES)}")
    print(f"PASSED: {passed}")
    print(f"FAILED: {failed}")

    return failed


def check_directories():
    print_section("[2] CHECK PROJECT DIRECTORIES")

    passed = 0
    failed = 0

    for directory in REQUIRED_DIRECTORIES:
        path = BASE_DIR / directory

        if path.is_dir():
            print(f"[PASS] {directory}")
            passed += 1
        else:
            print(f"[FAIL] {directory}")
            failed += 1

    print(f"\nTOTAL DIRECTORIES: {len(REQUIRED_DIRECTORIES)}")
    print(f"PASSED: {passed}")
    print(f"FAILED: {failed}")

    return failed


def check_files():
    print_section("[3] CHECK REQUIRED FILES")

    passed = 0
    failed = 0

    for filename in REQUIRED_FILES:
        path = BASE_DIR / filename

        if path.is_file() and path.stat().st_size > 0:
            print(f"[PASS] {filename}")
            passed += 1
        else:
            print(f"[FAIL] {filename}: Missing or empty")
            failed += 1

    print(f"\nTOTAL FILES: {len(REQUIRED_FILES)}")
    print(f"PASSED: {passed}")
    print(f"FAILED: {failed}")

    return failed


def check_config():
    print_section("[4] CHECK RESEARCH CONFIGURATION")

    config_path = (
        BASE_DIR / "configs" / "research_config.json"
    )

    try:
        with config_path.open(
            "r", encoding="utf-8-sig"
        ) as file:
            config = json.load(file)

        expected_platforms = {
            "Roblox",
            "Minecraft",
            "Fortnite",
            "PlayStation",
            "Xbox"
        }

        actual_platforms = {
            platform["name"]
            for platform in config["platforms"]
        }

        if config["project_id"] != "DT160":
            raise ValueError("Incorrect project ID")

        if actual_platforms != expected_platforms:
            raise ValueError("Incorrect platform list")

        if config["baseline"]["theme_count"] != 6:
            raise ValueError("Incorrect theme count")

        if config["baseline"]["subcategory_count"] != 15:
            raise ValueError("Incorrect subcategory count")

        if config["baseline"]["scp_technique_count"] != 25:
            raise ValueError("Incorrect SCP technique count")

        print("PROJECT ID:", config["project_id"])
        print("PAPER DOI:", config["paper_doi"])
        print("PLATFORM COUNT:", len(actual_platforms))

        for platform in config["platforms"]:
            print(
                f"[PASS] {platform['name']} "
                f"({platform['type']})"
            )

        print("\nBASELINE CONFIGURATION")
        print(
            "Themes:",
            config["baseline"]["theme_count"]
        )
        print(
            "Subcategories:",
            config["baseline"]["subcategory_count"]
        )
        print(
            "SCP techniques:",
            config["baseline"]["scp_technique_count"]
        )
        print(
            "Score values:",
            config["baseline"]["score_values"]
        )

        print("\nCONFIG STATUS: SUCCESS")

        return 0

    except Exception as error:
        print(f"[FAIL] {error}")
        return 1


def check_research_documents():
    print_section("[5] CHECK RESEARCH DOCUMENTS")

    documents = [
        "papers/original_paper.pdf"
    ]

    missing = 0

    for document in documents:
        path = BASE_DIR / document

        if path.is_file() and path.stat().st_size > 0:
            print(f"[PASS] {document}")
        else:
            print(f"[WARNING] {document}: Missing or empty")
            missing += 1

    return missing


def main():
    print("=" * 65)
    print("DT160 - RESEARCH ENVIRONMENT CHECK")
    print("=" * 65)

    print("Python version:", sys.version.split()[0])
    print("Python executable:", sys.executable)
    print("Project directory:", BASE_DIR)

    total_failed = 0

    total_failed += check_libraries()
    total_failed += check_directories()
    total_failed += check_files()
    total_failed += check_config()

    missing_documents = check_research_documents()

    print_section("FINAL SUMMARY")

    print("TOTAL FAILED:", total_failed)
    print("MISSING DOCUMENTS:", missing_documents)

    if total_failed == 0:
        print("ENVIRONMENT STATUS: SUCCESS")

        if missing_documents == 0:
            print("RESEARCH DOCUMENTS: READY")
            print("READY FOR NEXT STAGE")
        else:
            print("RESEARCH DOCUMENTS: INCOMPLETE")
            print("PLEASE COMPLETE STEP 1.12")

        return 0

    print("ENVIRONMENT STATUS: FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())