import json
import re

CONDITION_SEMTYPES = {"dsyn", "patf", "sosy"}
MEDICATION_SEMTYPES = {"phsu", "clnd", "orch"}

NEGATION_PHRASES = [
    "no history of",
    "denies",
    "without",
    "negative for",
    "free of",
    "absence of"
]

def is_negated(entity, raw_text):
    """
    Returns True if a negation phrase appears earlier
    in the same sentence as the entity.
    """
    start = entity["start"]

    # Find sentence start (simple heuristic)
    sentence_start = raw_text.rfind(".", 0, start)
    sentence_start = 0 if sentence_start == -1 else sentence_start + 1

    sentence_text = raw_text[sentence_start:start].lower()

    for phrase in NEGATION_PHRASES:
        if phrase in sentence_text:
            return True

    return False

def parse_metamap_json(json_str, raw_text):
    entities = json.loads(json_str)

    conditions = []
    medications = []

    for entity in entities:
        for ev in entity.get("evlist", []):
            info = ev["conceptinfo"]
            sources = set(info.get("sources", []))
            semtypes = set(info.get("semantictypes", []))

            # ---------- CONDITIONS ----------
            if "SNOMEDCT_US" in sources and semtypes & CONDITION_SEMTYPES:

                assertion = "negative" if is_negated(entity, raw_text) else "positive"

                conditions.append({
                    "matched_text": entity["matchedtext"],
                    "preferred_name": info["preferredname"],
                    "cui": info["cui"],
                    "assertion": assertion
                })

            # ---------- MEDICATIONS ----------
            elif "RXNORM" in sources and semtypes & MEDICATION_SEMTYPES:

                medications.append({
                    "matched_text": entity["matchedtext"],
                    "preferred_name": info["preferredname"],
                    "cui": info["cui"]
                })

    return conditions, medications
