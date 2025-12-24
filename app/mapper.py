import sys
from metamaplite_client import run_metamap_lite
from parser import parse_metamap_json


def deduplicate_by_cui(concepts):
    unique = {}
    for c in concepts:
        unique[c["cui"]] = c
    return list(unique.values())


def main():
    if len(sys.argv) != 2:
        print("Usage: python mapper.py <input_file>")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        text = f.read()

    json_output = run_metamap_lite(text)
    conditions, medications = parse_metamap_json(json_output, text)

    conditions = deduplicate_by_cui(conditions)
    medications = deduplicate_by_cui(medications)

    print("\nConditions (SNOMED CT):")
    for c in conditions:
        print(f"- {c['preferred_name']} (CUI: {c['cui']}) [{c['assertion']}]")

    print("\nMedications (RxNorm):")
    for m in medications:
        print(f"- {m['preferred_name']} (CUI: {m['cui']})")


if __name__ == "__main__":
    main()
